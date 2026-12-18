from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.api.dependencies import db_session
from app.core.config import get_settings
from app.core.security import Principal, current_principal, get_owned_session
from app.repositories.database import AnalysisResult, ChatMessage, WorkoutSession, json_get
from app.schemas.chat import ChatRequest
from app.services.analysis_service import summarize_observations
from app.services.coach_service import CoachService

router = APIRouter(tags=["chat"])


def analysis_context(db: Session, session_id: str):
    row = db.query(AnalysisResult).filter_by(session_id=session_id).first()
    if not row:
        return {"status": "unavailable", "message": "No completed analysis is available"}
    return {
        "rep_count": int(row.rep_count),
        "tracking_quality": json_get(row.tracking_quality),
        "observations": json_get(row.observations_json),
        "metrics": json_get(row.metrics_json),
        "limitations": json_get(row.limitations_json),
        "analysis_version": row.analysis_version,
    }


@router.post("/sessions/{session_id}/chat")
def chat(
    session_id: str,
    payload: ChatRequest,
    db: Session = Depends(db_session),
    principal: Principal = Depends(current_principal),
):
    session = get_owned_session(session_id, db, principal)
    history_rows = db.query(ChatMessage).filter_by(session_id=session_id).order_by(ChatMessage.created_at.asc()).all()
    history = [{"role": r.role, "content": r.content} for r in history_rows]
    context = analysis_context(db, session_id)
    context["exercise"] = session.exercise_type
    context["session_status"] = session.status
    if session.status == "recording":
        from app.api.routes.live import live_state

        state = live_state.get(session_id)
        if state:
            context = {
                "status": "in_progress",
                "exercise": session.exercise_type,
                "session_status": session.status,
                "rep_count": state["counter"].rep_count,
                "tracking_quality": state.get("last_tracking", {"status": "unavailable"}),
                "observations": summarize_observations(
                    session.exercise_type,
                    state["counter"].rep_observations,
                    state.get("form_issue_frames", {}),
                ),
                "metrics": state.get("last_features", {}),
                "limitations": [
                    "Live squat feedback is an approximate side-view estimate, not a medical assessment."
                ],
            }
    response = CoachService().chat(payload.message, context, history)

    db.add(ChatMessage(id=f"msg_{datetime.utcnow().timestamp()}", session_id=session_id, role="user", content=payload.message, provider="user"))
    db.add(
        ChatMessage(
            id=f"msg_{datetime.utcnow().timestamp()}_a",
            session_id=session_id,
            role="assistant",
            content=response["message"],
            provider=response["provider"],
            model=(
                get_settings().groq_model
                if response["provider"] == "groq"
                else None
            ),
        )
    )
    db.commit()
    return {"message": response["message"], "provider": response["provider"], "observation_refs": []}


@router.get("/sessions/{session_id}/chat")
def get_chat(
    session_id: str,
    db: Session = Depends(db_session),
    principal: Principal = Depends(current_principal),
):
    get_owned_session(session_id, db, principal)
    rows = db.query(ChatMessage).filter_by(session_id=session_id).order_by(ChatMessage.created_at.asc()).all()
    return [
        {
            "role": r.role,
            "content": r.content,
            "provider": r.provider,
            "model": r.model,
            "created_at": r.created_at,
        }
        for r in rows
    ]
