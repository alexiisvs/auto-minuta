from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

from src.audio.constants import AudioCaptureMode


class AudioConfig(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="AUDIO_", env_file=".env", extra="ignore")

    CAPTURE_MODE: AudioCaptureMode = AudioCaptureMode.LOCAL
    # Nombre (o parte del nombre) del dispositivo. None = el predeterminado de Windows.
    OUTPUT_DEVICE: str | None = None
    INPUT_DEVICE: str | None = None
    BLOCK_SECONDS: float = 0.5

    @field_validator("OUTPUT_DEVICE", "INPUT_DEVICE", mode="before")
    @classmethod
    def _empty_as_none(cls, value: str | None) -> str | None:
        return value or None


audio_settings = AudioConfig()
