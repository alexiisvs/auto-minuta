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

# Si Whisper se atrasa, el siguiente bloque junta todo lo acumulado hasta este máximo:
# transcribir 25 s de una vez es mucho más rápido que cinco bloques de 5 s.
MAX_CHUNK_SECONDS = 25.0
