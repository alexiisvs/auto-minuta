from pathlib import Path

from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

BACKEND_DIR = Path(__file__).resolve().parents[2]


class TranscriptionConfig(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="TRANSCRIPTION_", env_file=".env", extra="ignore")

    CHUNK_SECONDS: float = 5.0
    DATA_DIR: Path = Path("data/transcriptions")

    @field_validator("DATA_DIR", mode="after")
    @classmethod
    def _relative_to_backend(cls, value: Path) -> Path:
        # Las rutas relativas se resuelven desde backend/, no desde donde se lance el servidor.
        return value if value.is_absolute() else BACKEND_DIR / value


transcription_settings = TranscriptionConfig()
