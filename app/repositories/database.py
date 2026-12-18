import json
from datetime import datetime
from uuid import uuid4
from sqlalchemy import Boolean, Column, DateTime, String, Text, create_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from app.core.config import get_settings


class Base(DeclarativeBase):
    pass


class UserAccount(Base):
    __tablename__ = "user_accounts"
    id = Column(String, primary_key=True)
    email = Column(String, nullable=False, unique=True, index=True)
    password_hash = Column(String, nullable=False)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)


class AuthToken(Base):
    __tablename__ = "auth_tokens"
    token_hash = Column(String, primary_key=True)
    user_id = Column(String, nullable=False, index=True)
    is_demo = Column(Boolean, nullable=False, default=False)
    expires_at = Column(DateTime, nullable=False, index=True)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)


class WorkoutSession(Base):
    __tablename__ = "workout_sessions"
    id = Column(String, primary_key=True)
    user_id = Column(String, nullable=False, default="anonymous")
    mode = Column(String, nullable=False)
    exercise_type = Column(String, nullable=False)
    status = Column(String, nullable=False)
    video_storage_key = Column(String, nullable=True)
    started_at = Column(DateTime, nullable=True)
    completed_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)


class AnalysisResult(Base):
    __tablename__ = "analysis_results"
    id = Column(String, primary_key=True)
    session_id = Column(String, unique=True, nullable=False)
    rep_count = Column(String, nullable=False, default="0")
    tracking_quality = Column(Text, nullable=False, default="{}")
    observations_json = Column(Text, nullable=False, default="[]")
    metrics_json = Column(Text, nullable=False, default="{}")
    limitations_json = Column(Text, nullable=False, default="[]")
    analysis_version = Column(String, nullable=False, default="1.0")
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)


class ChatMessage(Base):
    __tablename__ = "chat_messages"
    id = Column(String, primary_key=True)
    session_id = Column(String, nullable=False)
    role = Column(String, nullable=False)
    content = Column(Text, nullable=False)
    provider = Column(String, nullable=False)
    model = Column(String, nullable=True)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)


class AvatarJob(Base):
    __tablename__ = "avatar_jobs"
    id = Column(String, primary_key=True)
    session_id = Column(String, nullable=False)
    provider = Column(String, nullable=False)
    status = Column(String, nullable=False)
    provider_job_id = Column(String, nullable=True)
    output_reference = Column(Text, nullable=True)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)


settings = get_settings()
engine = create_engine(settings.database_url, connect_args={"check_same_thread": False} if settings.database_url.startswith("sqlite") else {})
SessionLocal = sessionmaker(bind=engine, expire_on_commit=False)
Base.metadata.create_all(engine)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def new_id(prefix: str) -> str:
    return f"{prefix}_{uuid4().hex[:12]}"


def json_set(value):
    return json.dumps(value)


def json_get(value):
    return json.loads(value) if value else None
