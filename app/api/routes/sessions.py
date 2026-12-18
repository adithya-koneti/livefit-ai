from datetime import datetime
from pathlib import Path
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.api.dependencies import db_session
from app.core.security import Principal, current_principal, get_owned_session
from app.repositories.database import AnalysisResult, ChatMessage, AvatarJob, WorkoutSession, new_id, json_set
from app.schemas.session import SessionCreate, SessionOut

router = APIRouter(tags=["sessions"])


@router.post("/sessions", response_model=SessionOut, status_code=201)
def create_session(
    payload: SessionCreate,
    db: Session = Depends(db_session),
    principal: Principal = Depends(current_principal),
):
    row = WorkoutSession(
        id=new_id("sess"),
        user_id=principal.user_id,
        mode=payload.mode.value,
        exercise_type=payload.exercise.value,
        status="ready" if payload.mode.value == "recorded" else "created",
        created_at=datetime.utcnow(),
    )
    db.add(row)
    db.commit()
    db.refresh(row)
    return SessionOut.model_validate(row, from_attributes=True)


@router.get("/sessions/{session_id}")
def get_session(
    session_id: str,
    db: Session = Depends(db_session),
    principal: Principal = Depends(current_principal),
):
    row = get_owned_session(session_id, db, principal)
    return SessionOut.model_validate(row, from_attributes=True)


@router.get("/sessions")
def list_sessions(
    db: Session = Depends(db_session),
    principal: Principal = Depends(current_principal),
):
    rows = (
        db.query(WorkoutSession)
        .filter_by(user_id=principal.user_id)
        .order_by(WorkoutSession.created_at.desc())
        .all()
    )
    return [SessionOut.model_validate(r, from_attributes=True) for r in rows]


@router.delete("/sessions/{session_id}", status_code=204)
def delete_session(
    session_id: str,
    db: Session = Depends(db_session),
    principal: Principal = Depends(current_principal),
):
    row = get_owned_session(session_id, db, principal)
    for model in (AnalysisResult, ChatMessage, AvatarJob):
        db.query(model).filter_by(session_id=session_id).delete()
    if row.video_storage_key:
        video_path = Path(row.video_storage_key).resolve()
        video_root = Path("data/videos").resolve()
        if video_path.parent == video_root and video_path.is_file():
            video_path.unlink()
    db.delete(row)
    db.commit()
