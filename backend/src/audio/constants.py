from enum import StrEnum

SAMPLE_RATE = 16_000  # lo que espera Whisper


class AudioCaptureMode(StrEnum):
    LOCAL = "local"  # el backend graba el audio del sistema y el micrófono de este PC
    BROWSER = "browser"  # el navegador captura y envía el audio (aún no implementado)
