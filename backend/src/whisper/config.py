from pydantic_settings import BaseSettings, SettingsConfigDict


class WhisperConfig(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="WHISPER_", env_file=".env", extra="ignore")

    # En CPU, "small" no alcanza a transcribir en tiempo real; "base" sí (y con buena precisión).
    MODEL: str = "base"
    DEVICE: str = "auto"  # auto | cpu | cuda
    COMPUTE_TYPE: str = "auto"  # auto | int8 | float16 | ...
    CPU_THREADS: int = 0  # 0 = usar todos los núcleos lógicos del equipo
    LANGUAGE: str = "es"
    BEAM_SIZE: int = 1  # 1 = búsqueda greedy, más rápida para tiempo real en CPU
    # Se descartan segmentos con alta probabilidad de "no hay voz" (alucinaciones en silencio).
    NO_SPEECH_THRESHOLD: float = 0.6


whisper_settings = WhisperConfig()
