from src.exceptions import Conflict, NotFound


class TranscriptionNotFound(NotFound):
    code = "TRANSCRIPTION_NOT_FOUND"
    message = "La transcripción no existe."


class InvalidTranscriptionState(Conflict):
    code = "INVALID_TRANSCRIPTION_STATE"
    message = "La transcripción no está en un estado que permita esta acción."


class RecordingInProgress(Conflict):
    code = "RECORDING_IN_PROGRESS"
    message = "Ya hay una grabación en curso. Finalízala antes de empezar otra."
