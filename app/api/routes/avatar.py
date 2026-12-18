from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.api.dependencies import db_session
from app.core.security import Principal, current_principal, get_owned_session
from app.repositories.database import AvatarJob, WorkoutSession, new_id
from app.services.avatar_service import AvatarService

router = APIRouter(tags=["avatar"])


@router.post("/sessions/{session_id}/avatar")
def request_avatar(
    session_id: str,
    db: Session = Depends(db_session),
    principal: Principal = Depends(current_principal),
):
    get_owned_session(session_id, db, principal)
    result = AvatarService().create()
    job = AvatarJob(
        id=new_id("avatar"),
        session_id=session_id,
        provider="beyond_presence",
        status=result["status"],
        output_reference=result.get("embed_url"),
    )
    db.add(job)
    db.commit()
    return result


@router.get("/avatar/status")
def avatar_status():
    service = AvatarService()
    return {
        "enabled": service.enabled,
        "agent_configured": bool(service.provider.agent_id),
        "api_key": service.verify_api_key(),
    }
