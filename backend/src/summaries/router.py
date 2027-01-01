from fastapi import APIRouter, status

from src.exceptions import ErrorResponse
from src.summaries.dependencies import SummaryServiceDep
from src.summaries.schemas import Summary, SummaryResponse
from src.transcriptions.dependencies import OwnedTranscription

# OwnedTranscription exige sesión y que la transcripción sea del usuario.
router = APIRouter(
    responses={
        status.HTTP_401_UNAUTHORIZED: {"model": ErrorResponse},
        status.HTTP_404_NOT_FOUND: {"model": ErrorResponse},
    }
)


@router.get(
    "/{transcription_id}/summary",
    response_model=SummaryResponse | None,
    summary="Resumen",
    description="El resumen más reciente y su avance, o null si no se ha pedido ninguno.",
)
async def get_summary(
    transcription: OwnedTranscription, service: SummaryServiceDep
) -> Summary | None:
    return await service.get(transcription)


@router.post(
    "/{transcription_id}/summary",
    response_model=SummaryResponse,
    status_code=status.HTTP_202_ACCEPTED,
    summary="Generar resumen",
    description="Empieza a generarlo en segundo plano. Si el último falló, sigue donde quedó.",
    responses={status.HTTP_409_CONFLICT: {"model": ErrorResponse}},
)
async def create_summary(transcription: OwnedTranscription, service: SummaryServiceDep) -> Summary:
    return await service.request(transcription)
