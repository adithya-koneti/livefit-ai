import base64
import hashlib
import hmac
import secrets
from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.api.dependencies import db_session
from app.core.security import Principal, current_principal
from app.repositories.database import AuthToken, UserAccount, new_id
from app.schemas.auth import AuthCredentials, AuthResponse

router = APIRouter(prefix="/auth", tags=["auth"])

_PASSWORD_ITERATIONS = 310_000
_DUMMY_PASSWORD_HASH: str


def _utc_now() -> datetime:
    return datetime.now(timezone.utc).replace(tzinfo=None)


def _hash_password(password: str) -> str:
    salt = secrets.token_bytes(16)
    digest = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt,
        _PASSWORD_ITERATIONS,
        dklen=32,
    )
    return "$".join(
        (
            "pbkdf2_sha256",
            str(_PASSWORD_ITERATIONS),
            base64.urlsafe_b64encode(salt).decode("ascii"),
            base64.urlsafe_b64encode(digest).decode("ascii"),
        )
    )


def _verify_password(password: str, stored_hash: str) -> bool:
    try:
        algorithm, iteration_text, salt_text, digest_text = stored_hash.split("$")
        iterations = int(iteration_text)
        salt = base64.b64decode(salt_text, altchars=b"-_", validate=True)
        expected = base64.b64decode(digest_text, altchars=b"-_", validate=True)
    except (ValueError, TypeError):
        return False
    if algorithm != "pbkdf2_sha256" or not 100_000 <= iterations <= 1_000_000:
        return False
    actual = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt,
        iterations,
        dklen=len(expected),
    )
    return hmac.compare_digest(actual, expected)


_DUMMY_PASSWORD_HASH = _hash_password("livefit-invalid-login-padding")


def _issue_token(
    db: Session,
    user_id: str,
    email: str | None,
    is_demo: bool,
) -> AuthResponse:
    token = secrets.token_urlsafe(32)
    now = _utc_now()
    db.query(AuthToken).filter(AuthToken.expires_at <= now).delete()
    db.add(
        AuthToken(
            token_hash=hashlib.sha256(token.encode("utf-8")).hexdigest(),
            user_id=user_id,
            is_demo=is_demo,
            expires_at=now + (timedelta(hours=8) if is_demo else timedelta(days=30)),
            created_at=now,
        )
    )
    return AuthResponse(
        access_token=token,
        user_id=user_id,
        email=email,
        is_demo=is_demo,
    )


@router.post("/signup", response_model=AuthResponse, status_code=status.HTTP_201_CREATED)
def signup(payload: AuthCredentials, db: Session = Depends(db_session)) -> AuthResponse:
    user = UserAccount(
        id=new_id("user"),
        email=payload.email,
        password_hash=_hash_password(payload.password),
        created_at=_utc_now(),
    )
    db.add(user)
    try:
        db.flush()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(status_code=409, detail="An account with this email already exists.") from exc

    response = _issue_token(db, user.id, user.email, is_demo=False)
    db.commit()
    return response


@router.post("/login", response_model=AuthResponse)
def login(payload: AuthCredentials, db: Session = Depends(db_session)) -> AuthResponse:
    user = db.query(UserAccount).filter_by(email=payload.email).first()
    password_hash = user.password_hash if user else _DUMMY_PASSWORD_HASH
    if not _verify_password(payload.password, password_hash) or user is None:
        raise HTTPException(
            status_code=401,
            detail=(
                "We couldn't sign you in. Check your email and password, "
                "or create an account if you're new."
            ),
        )

    response = _issue_token(db, user.id, user.email, is_demo=False)
    db.commit()
    return response


@router.post("/demo", response_model=AuthResponse, status_code=status.HTTP_201_CREATED)
def start_demo(db: Session = Depends(db_session)) -> AuthResponse:
    response = _issue_token(db, new_id("demo"), None, is_demo=True)
    db.commit()
    return response


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
def logout(
    principal: Principal = Depends(current_principal),
    db: Session = Depends(db_session),
) -> Response:
    db.query(AuthToken).filter_by(token_hash=principal.token_hash).delete()
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
