from dataclasses import dataclass
from datetime import datetime, timezone
import hashlib

from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.api.dependencies import db_session
from app.repositories.database import AuthToken, UserAccount, WorkoutSession


_bearer_scheme = HTTPBearer(auto_error=False)


@dataclass(frozen=True)
class Principal:
    user_id: str
    token_hash: str
    is_demo: bool


def current_principal(
    credentials: HTTPAuthorizationCredentials | None = Depends(_bearer_scheme),
    db: Session = Depends(db_session),
) -> Principal:
    if credentials is None or credentials.scheme.lower() != "bearer":
        raise HTTPException(
            status_code=401,
            detail="Log in or start a demo session to continue.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    token_hash = hashlib.sha256(credentials.credentials.encode("utf-8")).hexdigest()
    now = datetime.now(timezone.utc).replace(tzinfo=None)
    token = (
        db.query(AuthToken)
        .filter(AuthToken.token_hash == token_hash, AuthToken.expires_at > now)
        .first()
    )
    if token is None:
        raise HTTPException(
            status_code=401,
            detail="Your session expired. Please log in or start a demo again.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    if not token.is_demo and not db.query(UserAccount).filter_by(id=token.user_id).first():
        raise HTTPException(
            status_code=401,
            detail="This account is no longer available. Please sign up again.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return Principal(token.user_id, token_hash, token.is_demo)


def get_owned_session(
    session_id: str,
    db: Session,
    principal: Principal,
) -> WorkoutSession:
    row = (
        db.query(WorkoutSession)
        .filter_by(id=session_id, user_id=principal.user_id)
        .first()
    )
    if row is None:
        raise HTTPException(status_code=404, detail="Session not found")
    return row
