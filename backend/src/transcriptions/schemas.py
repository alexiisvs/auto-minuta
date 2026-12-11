from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import Field

from src.models import CustomModel
from src.transcriptions.constants import StreamMessageType, TranscriptionStatus


class TranscriptionSegment(CustomModel):
    id: UUID
    start_seconds: float = Field(ge=0)
    end_seconds: float = Field(ge=0)
    text: str


class TranscriptionSummary(CustomModel):
    id: UUID
    user_id: str
    title: str
    status: TranscriptionStatus
    language: str
    model: str
    started_at: datetime
    ended_at: datetime | None = None
    duration_seconds: float = 0.0


class Transcription(TranscriptionSummary):
    segments: list[TranscriptionSegment] = []


# --- Mensajes del WebSocket (servidor → cliente) ---


class StatusData(CustomModel):
    status: TranscriptionStatus


class ErrorData(CustomModel):
    code: str
    message: str


class SegmentMessage(CustomModel):
    type: Literal[StreamMessageType.SEGMENT] = StreamMessageType.SEGMENT
    data: TranscriptionSegment


class StatusMessage(CustomModel):
    type: Literal[StreamMessageType.STATUS] = StreamMessageType.STATUS
    data: StatusData


class ErrorMessage(CustomModel):
    type: Literal[StreamMessageType.ERROR] = StreamMessageType.ERROR
    data: ErrorData
