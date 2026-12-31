import logging
from typing import Protocol

import httpx
from pydantic import BaseModel, ValidationError

from src.llm.config import LLMConfig
from src.llm.exceptions import LLMError, LLMModelNotFound, LLMUnavailable

logger = logging.getLogger(__name__)

# Lo que entra más lo que sale en una llamada. Sin indicarlo, Ollama usa solo 4096.
CONTEXT_TOKENS = 8192
MAX_OUTPUT_TOKENS = 3072
# Con temperatura 0 un reintento daría la misma respuesta: el segundo intento la sube.
TEMPERATURES = (0.0, 0.5)


class LLMClient(Protocol):
    """Lo que el resto de la app necesita de un modelo de lenguaje, sea cual sea el proveedor."""

    model_name: str

    async def generate[T: BaseModel](self, system: str, prompt: str, schema: type[T]) -> T:
        """Responde con la estructura de `schema`."""
        ...


class OllamaClient:
    def __init__(
        self, config: LLMConfig, transport: httpx.AsyncBaseTransport | None = None
    ) -> None:
        self.model_name = config.MODEL
        self._http = httpx.AsyncClient(
            base_url=config.BASE_URL,
            timeout=httpx.Timeout(config.TIMEOUT_SECONDS, connect=5.0),
            transport=transport,
        )

    async def close(self) -> None:
        await self._http.aclose()

    async def generate[T: BaseModel](self, system: str, prompt: str, schema: type[T]) -> T:
        for temperature in TEMPERATURES:
            body = await self._chat(system, prompt, schema, temperature)
            try:
                return schema.model_validate_json(body["message"]["content"])
            except ValidationError as exc:
                # No se registra el contenido: es parte de la conversación del usuario.
                logger.warning(
                    "Respuesta inválida del modelo (%s, %d errores)",
                    body.get("done_reason"),
                    exc.error_count(),
                )
        raise LLMError("El modelo de lenguaje entregó una respuesta inválida.")

    async def _chat(
        self, system: str, prompt: str, schema: type[BaseModel], temperature: float
    ) -> dict:
        payload = {
            "model": self.model_name,
            "messages": [
                {"role": "system", "content": system},
                {"role": "user", "content": prompt},
            ],
            "format": schema.model_json_schema(),
            "think": False,
            "stream": False,
            "options": {
                "num_ctx": CONTEXT_TOKENS,
                "num_predict": MAX_OUTPUT_TOKENS,
                "temperature": temperature,
            },
        }
        try:
            response = await self._http.post("/api/chat", json=payload)
            response.raise_for_status()
        except (httpx.ConnectError, httpx.ConnectTimeout) as exc:
            raise LLMUnavailable() from exc
        except httpx.HTTPStatusError as exc:
            if exc.response.status_code == httpx.codes.NOT_FOUND:
                raise LLMModelNotFound() from exc
            logger.error("Ollama respondió %s: %s", exc.response.status_code, exc.response.text)
            raise LLMError() from exc
        except httpx.TimeoutException as exc:
            raise LLMError("El modelo de lenguaje tardó demasiado en responder.") from exc
        except httpx.HTTPError as exc:
            raise LLMError() from exc

        body = response.json()
        logger.info(
            "%s: %s tokens leídos, %s escritos, %.0f s",
            schema.__name__,
            body.get("prompt_eval_count"),
            body.get("eval_count"),
            body.get("total_duration", 0) / 1e9,
        )
        return body
