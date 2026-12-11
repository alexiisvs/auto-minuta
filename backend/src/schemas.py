from src.models import CustomModel


class AppConfigResponse(CustomModel):
    """Configuración pública que el frontend necesita para saber cómo comportarse."""

    app_version: str
    whisper_model: str
    whisper_device: str
