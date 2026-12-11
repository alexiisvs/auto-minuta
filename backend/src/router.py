from fastapi import APIRouter

from src.config import settings
from src.schemas import AppConfigResponse

router = APIRouter()


@router.get(
    "/config",
    response_model=AppConfigResponse,
    summary="Configuración pública",
    description="Devuelve lo que el frontend necesita saber (modo de captura, modelo, etc.).",
)
async def get_app_config() -> dict:
    return {"app_version": settings.APP_VERSION}
