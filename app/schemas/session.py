from datetime import datetime
from enum import Enum
from pydantic import BaseModel, Field


class SessionMode(str, Enum):
    live = "live"
    recorded = "recorded"


class ExerciseType(str, Enum):
    bodyweight_squat = "bodyweight_squat"
    bicep_curl = "bicep_curl"
    overhead_triceps_extension = "overhead_triceps_extension"
    shoulder_press = "shoulder_press"
    lateral_raise = "lateral_raise"


class SessionStatus(str, Enum):
    created = "created"
    ready = "ready"
    recording = "recording"
    queued = "queued"
    processing = "processing"
    completed = "completed"
    failed = "failed"
    cancelled = "cancelled"


class SessionCreate(BaseModel):
    mode: SessionMode
    exercise: ExerciseType = ExerciseType.bodyweight_squat


class SessionOut(BaseModel):
    id: str
    mode: SessionMode
    exercise: str = Field(validation_alias="exercise_type")
    status: SessionStatus
    started_at: datetime | None = None
    completed_at: datetime | None = None
    created_at: datetime

