from src.audio.constants import AudioCaptureMode
from src.models import CustomModel


class AppConfigResponse(CustomModel):
    """Configuración pública que el frontend necesita para saber cómo comportarse."""

    app_version: str
    audio_capture_mode: AudioCaptureMode
    whisper_model: str
    whisper_device: str
