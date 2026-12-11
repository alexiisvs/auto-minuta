from enum import StrEnum


class TranscriptionStatus(StrEnum):
    RECORDING = "recording"
    PAUSED = "paused"
    STOPPED = "stopped"


class StreamMessageType(StrEnum):
    SEGMENT = "segment"
    STATUS = "status"
    ERROR = "error"


# Cuánto texto anterior se le pasa a Whisper como contexto para el siguiente bloque.
PROMPT_CONTEXT_CHARS = 200
