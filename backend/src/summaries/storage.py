from uuid import UUID

from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from src.summaries import models
from src.summaries.constants import SummaryStatus
from src.summaries.schemas import Fact, Summary, SummaryContent


class SummaryStore:
    """Guarda los resúmenes. Abre una sesión por operación: se generan fuera de la petición."""

    def __init__(self, session_factory: async_sessionmaker[AsyncSession]) -> None:
        self._session_factory = session_factory

    async def create(self, transcription_id: UUID, model: str, chunks_total: int) -> Summary:
        row = models.Summary(
            transcription_id=transcription_id,
            status=SummaryStatus.PENDING,
            model=model,
            chunks_total=chunks_total,
            facts=[],
        )
        async with self._session_factory.begin() as db:
            db.add(row)
            await db.flush()
            await db.refresh(row)
        return _to_schema(row)

    async def get_latest(self, transcription_id: UUID) -> Summary | None:
        query = (
            select(models.Summary)
            .where(models.Summary.transcription_id == transcription_id)
            .order_by(models.Summary.created_at.desc())
            .limit(1)
        )
        async with self._session_factory() as db:
            row = await db.scalar(query)
            return row and _to_schema(row)

    async def reopen(self, summary_id: UUID) -> None:
        await self._update(summary_id, status=SummaryStatus.PENDING, error=None)

    async def save_facts(self, summary_id: UUID, facts: list[list[Fact]]) -> None:
        rows = [[fact.model_dump() for fact in chunk] for chunk in facts]
        await self._update(summary_id, facts=rows)

    async def complete(self, summary_id: UUID, content: SummaryContent) -> None:
        await self._update(summary_id, status=SummaryStatus.COMPLETED, content=content.model_dump())

    async def fail(self, summary_id: UUID, error: str) -> None:
        await self._update(summary_id, status=SummaryStatus.FAILED, error=error)

    async def fail_interrupted(self, error: str) -> None:
        async with self._session_factory.begin() as db:
            await db.execute(
                update(models.Summary)
                .where(models.Summary.status == SummaryStatus.PENDING)
                .values(status=SummaryStatus.FAILED, error=error)
            )

    async def _update(self, summary_id: UUID, **values) -> None:
        async with self._session_factory.begin() as db:
            await db.execute(
                update(models.Summary).where(models.Summary.id == summary_id).values(**values)
            )


def _to_schema(row: models.Summary) -> Summary:
    return Summary(
        id=row.id,
        transcription_id=row.transcription_id,
        status=row.status,
        model=row.model,
        chunks_done=len(row.facts),
        chunks_total=row.chunks_total,
        facts=row.facts,
        content=row.content,
        error=row.error,
        created_at=row.created_at,
    )
