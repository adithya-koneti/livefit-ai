from datetime import datetime, timezone
from threading import Lock

from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from sqlalchemy.orm import Session
from starlette.concurrency import run_in_threadpool

from app.api.dependencies import db_session
from app.core.security import Principal, current_principal, get_owned_session
from app.exercises.squat.config import SQUAT_CONFIG
from app.repositories.database import AnalysisResult, WorkoutSession, json_set, new_id
from app.services.camera_service import CameraService
from app.services.pose_service import PoseService
from app.services.movement_service import MovementService
from app.services.rep_counter import RepCounter
from app.services.feedback_service import FeedbackService
from app.services.analysis_service import summarize_observations

router = APIRouter(tags=["live"])

live_state = {}


def create_live_state(exercise: str) -> dict:
    return {
        "counter": RepCounter(exercise),
        "pose": PoseService(),
        "movement": MovementService(),
        "feedback": FeedbackService(),
        "sampled_frames": 0,
        "usable_frames": 0,
        "form_issue_frames": {},
        "lock": Lock(),
    }


def get_live_state(session_id: str, exercise: str) -> dict:
    state = live_state.get(session_id)
    if state is None:
        state = create_live_state(exercise)
        live_state[session_id] = state
    return state


@router.post("/sessions/{session_id}/start")
def start_live(
    session_id: str,
    db: Session = Depends(db_session),
    principal: Principal = Depends(current_principal),
):
    row = get_owned_session(session_id, db, principal)
    if row.mode != "live":
        raise HTTPException(404, "Live session not found")
    if row.status == "recording" and session_id in live_state:
        return {"status": "recording", "exercise": row.exercise_type}
    if row.status not in {"created", "recording"}:
        raise HTTPException(409, "Live workout is no longer available")
    row.status = "recording"
    row.started_at = row.started_at or datetime.now(timezone.utc).replace(tzinfo=None)
    db.commit()
    live_state[session_id] = create_live_state(row.exercise_type)
    return {"status": "recording", "exercise": row.exercise_type}


@router.post("/sessions/{session_id}/events")
def submit_event(
    session_id: str,
    event: dict,
    db: Session = Depends(db_session),
    principal: Principal = Depends(current_principal),
):
    get_owned_session(session_id, db, principal)
    return {"session_id": session_id, "accepted": True, "event": event}


@router.post("/sessions/{session_id}/finish")
def finish_live(
    session_id: str,
    summary: dict | None = None,
    db: Session = Depends(db_session),
    principal: Principal = Depends(current_principal),
):
    row = get_owned_session(session_id, db, principal)
    if row.mode != "live":
        raise HTTPException(404, "Session not found")
    state = live_state.get(session_id)
    lock = state["lock"] if state else None
    if lock:
        lock.acquire()
    try:
        existing = db.query(AnalysisResult).filter_by(session_id=session_id).first()
        rep_count = int(existing.rep_count) if existing else 0
        if state:
            rep_count = state["counter"].rep_count
            sampled_frames = state["sampled_frames"]
            usable_frames = state["usable_frames"]
            tracking_status = (
                "usable"
                if usable_frames and usable_frames >= max(1, sampled_frames // 2)
                else "uncertain" if sampled_frames else "lost"
            )
            tracking_notes = (
                ["Your full body was visible in enough frames."]
                if tracking_status == "usable"
                else ["The camera view did not capture enough clear movement."]
            )
            observations = []
            squat_observations = state["counter"].rep_observations
            if row.exercise_type == "bodyweight_squat" and squat_observations:
                shallow_reps = sum(
                    observation["minimum_knee_angle"] > SQUAT_CONFIG["depth_threshold"]
                    for observation in squat_observations
                )
                if shallow_reps:
                    observations.append(
                        {
                            "label": "Try lowering a little further, only as far as feels comfortable.",
                            "count": shallow_reps,
                        }
                    )
            elif row.exercise_type != "bodyweight_squat":
                observations = summarize_observations(
                    row.exercise_type,
                    state["counter"].rep_observations,
                    state.get("form_issue_frames", {}),
                )
            if not existing:
                db.add(
                    AnalysisResult(
                        id=new_id("analysis"),
                        session_id=session_id,
                        rep_count=str(rep_count),
                        tracking_quality=json_set(
                            {"status": tracking_status, "notes": tracking_notes}
                        ),
                        observations_json=json_set(observations),
                        metrics_json=json_set(
                            {
                                "sampled_frames": sampled_frames,
                                "usable_frames": usable_frames,
                                "latest_features": state.get("last_features", {}),
                            }
                        ),
                        limitations_json=json_set(
                            [
                                "Live form cues are approximate side-view estimates, not medical advice."
                            ]
                        ),
                        analysis_version="live-1.0",
                    )
                )
        row.status = "completed"
        row.completed_at = row.completed_at or datetime.now(timezone.utc).replace(tzinfo=None)
        db.commit()
        if state:
            live_state.pop(session_id, None)
            state["pose"].close()
    finally:
        if lock:
            lock.release()
    return {
        "session_id": session_id,
        "status": "completed",
        "rep_count": rep_count,
        "summary": summary or {},
    }


@router.post("/sessions/{session_id}/frame")
async def process_live_frame(
    session_id: str,
    file: UploadFile = File(...),
    db: Session = Depends(db_session),
    principal: Principal = Depends(current_principal),
):
    row = get_owned_session(session_id, db, principal)
    if row.mode != "live" or row.status != "recording":
        raise HTTPException(404, "Live session not found")
    state = get_live_state(session_id, row.exercise_type)
    frame_bytes = await file.read()
    await run_in_threadpool(state["lock"].acquire)
    try:
        db.refresh(row)
        if row.status != "recording":
            raise HTTPException(409, "Live workout has already ended")
        frame = await run_in_threadpool(CameraService().decode_image, frame_bytes)
        if frame is None:
            raise HTTPException(422, "Frame could not be decoded")
        landmarks, tracking = await run_in_threadpool(
            state["pose"].process_frame,
            frame,
            None,
            row.exercise_type,
        )
        state["sampled_frames"] += 1
        if tracking["status"] == "usable":
            state["usable_frames"] += 1
        features = (
            state["movement"].features(row.exercise_type, landmarks)
            if landmarks and tracking["status"] == "usable"
            else {}
        )
        rep = state["counter"].update(features)
        form_issue = rep.get("form_issue")
        if form_issue:
            issue_frames = state.setdefault("form_issue_frames", {})
            issue_frames[form_issue] = issue_frames.get(form_issue, 0) + 1
        cue = state["feedback"].live_exercise_cue(
            row.exercise_type,
            tracking["status"],
            rep,
        )
        state["last_features"] = features
        state["last_tracking"] = tracking
    finally:
        state["lock"].release()
    return {
        "session_id": session_id,
        "tracking": tracking,
        "features": features,
        "landmarks": landmarks if tracking["status"] == "usable" else [],
        "phase": rep["phase"],
        "rep_count": rep["rep_count"],
        "cue": cue,
    }
