from fastapi import status

from src.exceptions import AppError


class LLMError(AppError):
    status_code = status.HTTP_502_BAD_GATEWAY
    code = "LLM_ERROR"
    message = "El modelo de lenguaje no pudo responder."


class LLMUnavailable(LLMError):
    status_code = status.HTTP_503_SERVICE_UNAVAILABLE
    code = "LLM_UNAVAILABLE"
    message = "No se pudo conectar con el modelo de lenguaje. ¿Está encendido Ollama?"


class LLMModelNotFound(LLMError):
    status_code = status.HTTP_503_SERVICE_UNAVAILABLE
    code = "LLM_MODEL_NOT_FOUND"
    message = "El modelo de lenguaje aún no está descargado. Inténtalo en unos minutos."
