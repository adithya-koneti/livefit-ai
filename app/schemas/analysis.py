from datetime import datetime
from typing import Any
from pydantic import BaseModel, Field


class Evidence(BaseModel):
    metric: str
    value: float | int | str | None = None
    unit: str | None = None


class Observation(BaseModel):
    id: str
    category: str
    label: str
    evidence: Evidence
    confidence: float = Field(ge=0, le=1)
    severity: str = "low"


class TrackingQuality(BaseModel):
    status: str
    notes: list[str] = Field(default_factory=list)


class AnalysisOut(BaseModel):
    session_id: str
    mode: str
    status: str
    exercise: str
    rep_count: int = 0
    tracking_quality: TrackingQuality
    observations: list[Observation] = Field(default_factory=list)
    metrics: dict[str, Any] = Field(default_factory=dict)
    limitations: list[str] = Field(default_factory=list)
    analysis_version: str = "1.0"
    created_at: datetime | None = None

