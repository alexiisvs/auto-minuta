from datetime import datetime
from typing import Annotated
from uuid import UUID

from pydantic import BaseModel, Field

from src.models import CustomModel
from src.summaries.constants import MAX_NOTES, NOTE_CHARS, SummaryStatus

# El modelo responde con estas mismas estructuras. Los límites evitan que se repita sin parar.


class Notes(BaseModel):
    notes: list[Annotated[str, Field(max_length=NOTE_CHARS)]] = Field(max_length=MAX_NOTES)


class Topic(BaseModel):
    title: str = Field(max_length=80)
    detail: str = Field(max_length=350)


class ActionItem(BaseModel):
    task: str = Field(max_length=180)
    owner: str | None = Field(max_length=50)
    due: str | None = Field(max_length=50)


class SummaryContent(BaseModel):
    overview: str = Field(max_length=800)
    topics: list[Topic] = Field(max_length=6)
    decisions: list[str] = Field(max_length=8)
    action_items: list[ActionItem] = Field(max_length=8)


class SummaryResponse(CustomModel):
    id: UUID
    status: SummaryStatus
    model: str
    chunks_done: int
    chunks_total: int
    content: SummaryContent | None
    error: str | None
    created_at: datetime


class Summary(SummaryResponse):
    transcription_id: UUID
    notes: list[list[str]]  # una lista por trozo leído
