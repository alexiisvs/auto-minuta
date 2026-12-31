from src.exceptions import Conflict


class SummaryInProgress(Conflict):
    code = "SUMMARY_IN_PROGRESS"
    message = "Ya se está generando un resumen de esta grabación."


class EmptyTranscription(Conflict):
    code = "EMPTY_TRANSCRIPTION"
    message = "Esta grabación no tiene texto para resumir."
