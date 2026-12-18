from datetime import datetime
from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=2000)


class ChatMessageOut(BaseModel):
    role: str
    content: str
    provider: str
    model: str | None = None
    created_at: datetime


class ChatResponse(BaseModel):
    message: str
    provider: str
    observation_refs: list[str] = Field(default_factory=list)
