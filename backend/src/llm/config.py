from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class LLMConfig(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="LLM_", env_file=".env", extra="ignore")

    BASE_URL: str = "http://127.0.0.1:11434"  # servidor de Ollama
    MODEL: str = "qwen3.5:2b"
    # Máximo por llamada. En CPU, leer un trozo y responder puede tomar varios minutos.
    TIMEOUT_SECONDS: float = Field(default=1800.0, gt=0)


llm_settings = LLMConfig()
