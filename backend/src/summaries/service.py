import asyncio
import logging

from src.exceptions import AppError
from src.llm.client import LLMClient
from src.summaries.constants import SummaryStatus
from src.summaries.exceptions import EmptyTranscription, SummaryInProgress
from src.summaries.schemas import Summary, SummaryContent
from src.summaries.splitting import split_transcription
from src.summaries.storage import SummaryStore
from src.summaries.writing import summarize_notes, summarize_text, take_notes
from src.transcriptions.constants import TranscriptionStatus
from src.transcriptions.exceptions import InvalidTranscriptionState
from src.transcriptions.schemas import Transcription

logger = logging.getLogger(__name__)


class SummaryService:
    """Genera los resúmenes en segundo plano, de a uno: el modelo ocupa todo el equipo."""

    def __init__(self, store: SummaryStore, llm: LLMClient) -> None:
        self._store = store
        self._llm = llm
        self._request_lock = asyncio.Lock()
        self._generation_lock = asyncio.Lock()
        self._tasks: set[asyncio.Task] = set()

    async def get(self, transcription: Transcription) -> Summary | None:
        return await self._store.get_latest(transcription.id)

    async def request(self, transcription: Transcription) -> Summary:
        """Deja el resumen pendiente y empieza a generarlo. Si el anterior falló, lo retoma."""
        if transcription.status != TranscriptionStatus.STOPPED:
            raise InvalidTranscriptionState()
        chunks = split_transcription(transcription.segments)
        if not chunks:
            raise EmptyTranscription()

        async with self._request_lock:  # dos clics seguidos no deben crear dos resúmenes
            summary = await self._store.get_latest(transcription.id)
            if summary is not None and summary.status == SummaryStatus.PENDING:
                raise SummaryInProgress()
            if summary is not None and self._can_resume(summary, chunks):
                await self._store.reopen(summary.id)
                summary.status, summary.error = SummaryStatus.PENDING, None
            else:
                summary = await self._store.create(
                    transcription.id, self._llm.model_name, len(chunks)
                )

        task = asyncio.create_task(self._generate(summary, chunks))
        self._tasks.add(task)
        task.add_done_callback(self._tasks.discard)
        return summary

    async def recover_interrupted(self) -> None:
        """Al arrancar, marca como fallidos los que quedaron a medias, para poder reintentarlos."""
        await self._store.fail_interrupted("El servidor se reinició mientras se generaba.")

    async def shutdown(self) -> None:
        tasks = list(self._tasks)
        for task in tasks:
            task.cancel()
        await asyncio.gather(*tasks, return_exceptions=True)

    def _can_resume(self, summary: Summary, chunks: list[str]) -> bool:
        return (
            summary.status == SummaryStatus.FAILED
            and summary.model == self._llm.model_name
            and summary.chunks_total == len(chunks)
        )

    async def _generate(self, summary: Summary, chunks: list[str]) -> None:
        try:
            async with self._generation_lock:
                content = await self._write(summary, chunks)
                await self._store.complete(summary.id, content)
            logger.info("Resumen generado: %s", summary.id)
        except AppError as exc:
            logger.error("Falló el resumen %s: %r", summary.id, exc)
            await self._store.fail(summary.id, exc.message)
        except Exception:
            logger.exception("Falló el resumen %s", summary.id)
            await self._store.fail(summary.id, "No se pudo generar el resumen.")

    async def _write(self, summary: Summary, chunks: list[str]) -> SummaryContent:
        if len(chunks) == 1:
            return await summarize_text(self._llm, chunks[0])
        notes = list(summary.notes)
        for index in range(len(notes), len(chunks)):
            notes.append(await take_notes(self._llm, chunks, index))
            await self._store.save_notes(summary.id, notes)
        return await summarize_notes(self._llm, notes)
