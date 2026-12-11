from pydantic_settings import BaseSettings, SettingsConfigDict


class WhisperConfig(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="WHISPER_", env_file=".env", extra="ignore")

    MODEL: str = "small"
    DEVICE: str = "auto"  # auto | cpu | cuda
    COMPUTE_TYPE: str = "auto"  # auto | int8 | float16 | ...
    LANGUAGE: str = "es"
    BEAM_SIZE: int = 1  # 1 = búsqueda greedy, más rápida para tiempo real en CPU
    # Se descartan segmentos con alta probabilidad de "no hay voz" (alucinaciones en silencio).
    NO_SPEECH_THRESHOLD: float = 0.6


whisper_settings = WhisperConfig()
