from datetime import datetime
import json
import logging
from pathlib import Path
import time
from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, UploadFile, File
from sqlalchemy.orm import Session

from app.api.dependencies import db_session
from app.core.config import get_settings
from app.core.security import Principal, current_principal, get_owned_session
from app.repositories.database import AnalysisResult, SessionLocal, WorkoutSession, json_set
from app.services.analysis_service import AnalysisService
from app.services.video_service import VideoService

router = APIRouter(tags=["analysis"])
logger = logging.getLogger(__name__)


def process_recorded(session_id: str, path: str):
    db = SessionLocal()
    row = None
    started_at = time.monotonic()
    try:
        row = db.query(WorkoutSession).filter_by(id=session_id).first()
        if not row:
            logger.warning("Recorded analysis session %s no longer exists", session_id)
            return
        row.status = "processing"
        db.commit()
        logger.info(
            "Starting recorded analysis session=%s exercise=%s",
            session_id,
            row.exercise_type,
        )
        result = AnalysisService().analyze_video(Path(path), row.exercise_type)
        existing = db.query(AnalysisResult).filter_by(session_id=session_id).first()
        if existing:
            db.delete(existing)
        analysis = AnalysisResult(
            session_id=session_id,
            rep_count=str(result["rep_count"]),
            tracking_quality=json_set(result["tracking_quality"]),
            observations_json=json_set(result["observations"]),
            metrics_json=json_set(result["metrics"]),
            limitations_json=json_set(result["limitations"]),
            created_at=datetime.utcnow(),
        )
        db.add(analysis)
        row.status = "completed"
        row.completed_at = datetime.utcnow()
        db.commit()
        logger.info(
            "Recorded analysis completed session=%s reps=%s sampled_frames=%s duration_seconds=%.2f",
            session_id,
            result["rep_count"],
            result["metrics"]["sampled_frames"],
            time.monotonic() - started_at,
        )
    except Exception:
        logger.exception(
            "Recorded analysis failed session=%s duration_seconds=%.2f",
            session_id,
            time.monotonic() - started_at,
        )
        if row:
            row.status = "failed"
            db.commit()
    finally:
        db.close()


def recover_interrupted_analyses() -> int:
    db = SessionLocal()
    try:
        interrupted = (
            db.query(WorkoutSession)
            .filter_by(mode="recorded", status="processing")
            .all()
        )
        for row in interrupted:
            row.status = "failed"
        db.commit()
    except Exception:
        db.rollback()
        logger.exception("Could not recover interrupted recorded analyses")
        raise
    finally:
        db.close()

    if interrupted:
        logger.warning(
            "Marked %s interrupted recorded analysis session(s) as failed",
            len(interrupted),
        )
    return len(interrupted)


@router.post("/sessions/{session_id}/video")
async def upload_video(
    session_id: str,
    file: UploadFile = File(...),
    db: Session = Depends(db_session),
    principal: Principal = Depends(current_principal),
):
    row = get_owned_session(session_id, db, principal)
    if row.mode != "recorded":
        raise HTTPException(404, "Recorded session not found")
    content = await file.read()
    settings = get_settings()
    if len(content) > settings.max_upload_mb * 1024 * 1024:
        raise HTTPException(413, f"Video exceeds {settings.max_upload_mb} MB")
    video = VideoService()
    path = video.save(session_id, file.filename or "upload.mp4", content)
    errors = video.validate(path, settings.max_upload_mb, settings.max_clip_seconds)
    if errors:
        raise HTTPException(422, {"errors": errors})
    row.video_storage_key = str(path)
    row.status = "queued"
    db.commit()
    logger.info(
        "Recorded video uploaded session=%s size_bytes=%s",
        session_id,
        len(content),
    )
    return {"session_id": session_id, "status": "queued", "video": file.filename}


@router.post("/sessions/{session_id}/analyze")
def start_analysis(
    session_id: str,
    background: BackgroundTasks,
    db: Session = Depends(db_session),
    principal: Principal = Depends(current_principal),
):
    row = get_owned_session(session_id, db, principal)
    if not row.video_storage_key:
        raise HTTPException(404, "Uploaded video not found")
    row.status = "queued"
    db.commit()
    background.add_task(process_recorded, session_id, row.video_storage_key)
    logger.info(
        "Queued recorded analysis session=%s exercise=%s",
        session_id,
        row.exercise_type,
    )
    return {"session_id": session_id, "status": "queued"}


@router.get("/sessions/{session_id}/analysis")
def get_analysis(
    session_id: str,
    db: Session = Depends(db_session),
    principal: Principal = Depends(current_principal),
):
    row = get_owned_session(session_id, db, principal)
    if row.status == "failed":
        return {
            "session_id": session_id,
            "status": "failed",
            "message": (
                "Analysis failed or was interrupted. Retry the analysis, and check "
                "the API terminal logs if it fails again."
            ),
        }
    result = db.query(AnalysisResult).filter_by(session_id=session_id).first()
    if not result:
        return {"session_id": session_id, "status": row.status, "message": "Analysis is not complete"}
    return {
        "session_id": session_id,
        "mode": row.mode,
        "status": row.status,
        "exercise": row.exercise_type,
        "rep_count": int(result.rep_count),
        "tracking_quality": json.loads(result.tracking_quality),
        "observations": json.loads(result.observations_json),
        "metrics": json.loads(result.metrics_json),
        "limitations": json.loads(result.limitations_json),
        "analysis_version": result.analysis_version,
        "created_at": result.created_at,
    }
