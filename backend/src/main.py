import asyncio
import logging
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from src.api import api_router
from src.audio.config import audio_settings
from src.audio.constants import AudioCaptureMode
from src.config import settings
from src.constants import Environment
from src.exceptions import register_exception_handlers
from src.whisper.client import WhisperClient
from src.whisper.config import whisper_settings

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")


def validate_settings() -> None:
    """Combinaciones de configuración que no tienen sentido y deben impedir el arranque."""
    if (
        settings.ENVIRONMENT == Environment.PRODUCTION
        and audio_settings.CAPTURE_MODE == AudioCaptureMode.LOCAL
    ):
        raise RuntimeError(
            "AUDIO_CAPTURE_MODE=local no está permitido en producción: un servidor no debe "
            "grabar su propio audio. Usa AUDIO_CAPTURE_MODE=browser."
        )


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    validate_settings()
    # Cargar el modelo es lento y bloqueante: se hace en un hilo para no congelar el arranque.
    app.state.transcriber = await asyncio.to_thread(WhisperClient, whisper_settings)
    yield


app_configs: dict = {"title": settings.APP_NAME, "version": settings.APP_VERSION}
if not settings.ENVIRONMENT.shows_docs:
    app_configs["openapi_url"] = None  # desactiva /docs y /redoc

app = FastAPI(lifespan=lifespan, **app_configs)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)
register_exception_handlers(app)
app.include_router(api_router)
