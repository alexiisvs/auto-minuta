import asyncio
from uuid import UUID, uuid4

import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from src.llm.exceptions import LLMUnavailable
from src.summaries.extraction import ExtractedFacts
from src.summaries.planning import Outline
from src.summaries.schemas import SummaryContent
from src.summaries.service import SummaryService
from src.transcriptions import models
from src.transcriptions.constants import TranscriptionStatus
from src.transcriptions.storage import TranscriptionStore
from tests.conftest import CREDENTIALS
from tests.fakes import FakeLLM
from tests.summaries.test_steps import _segments
from tests.transcriptions.test_storage import _transcription

BASE = "/api/v1/transcriptions"
ALL_STEPS = [
    "ExtractedFacts",
    "Verdicts",
    "FactScores",
    "Outline",
    "SummaryContent",
    "SummaryContent",
]


async def _create(
    client: AsyncClient,
    session_factory: async_sessionmaker[AsyncSession],
    segments: int = 10,
    status: TranscriptionStatus = TranscriptionStatus.STOPPED,
) -> str:
    """Guarda una grabación del usuario con la sesión iniciada y devuelve la ruta de su resumen."""
    user_id = UUID((await client.get("/api/v1/auth/me")).json()["id"])
    transcription = _transcription(user_id)
    transcription.status = status
    store = TranscriptionStore(session_factory)
    await store.create(transcription)
    transcription.segments = _segments(segments)
    await store.save(transcription)
    return f"{BASE}/{transcription.id}/summary"


async def _wait(client: AsyncClient, url: str) -> dict:
    for _ in range(500):
        body = (await client.get(url)).json()
        if body["status"] != "pending":
            return body
        await asyncio.sleep(0.01)
    raise AssertionError("el resumen no terminó")


async def test_generates_only_when_asked(
    client: AsyncClient, session_factory: async_sessionmaker[AsyncSession], llm: FakeLLM
) -> None:
    url = await _create(client, session_factory)
    before = await client.get(url)
    assert before.status_code == 200
    assert before.json() is None
    assert llm.calls == []

    response = await client.post(url)

    assert response.status_code == 202
    assert response.json()["status"] == "pending"
    assert response.json()["chunks_total"] == 1
    body = await _wait(client, url)
    assert body["status"] == "completed"
    assert body["model"] == "fake-llm"
    assert body["content"]["overview"] == "Resumen de prueba."
    assert body["content"]["decisions"] == ["Se aprobó"]
    assert "facts" not in body
    assert llm.steps == ALL_STEPS


async def test_retry_continues_where_it_failed(
    client: AsyncClient, session_factory: async_sessionmaker[AsyncSession], llm: FakeLLM
) -> None:
    url = await _create(client, session_factory, segments=300)
    llm.answers[Outline] = LLMUnavailable()
    await client.post(url)
    failed = await _wait(client, url)
    assert failed["status"] == "failed"
    assert failed["error"] == LLMUnavailable.message
    assert failed["chunks_done"] == failed["chunks_total"] == 3

    llm.calls.clear()
    retried = await client.post(url)

    assert retried.json()["id"] == failed["id"]
    body = await _wait(client, url)
    assert body["status"] == "completed"
    assert body["error"] is None
    assert llm.steps == ["FactScores", "Outline", "SummaryContent", "SummaryContent"]


async def test_unexpected_error_is_not_exposed(
    client: AsyncClient, session_factory: async_sessionmaker[AsyncSession], llm: FakeLLM
) -> None:
    url = await _create(client, session_factory)
    llm.answers[ExtractedFacts] = RuntimeError("detalle interno")

    await client.post(url)

    assert (await _wait(client, url))["error"] == "No se pudo generar el resumen."


async def test_without_facts_it_does_not_write(
    client: AsyncClient, session_factory: async_sessionmaker[AsyncSession], llm: FakeLLM
) -> None:
    url = await _create(client, session_factory)
    llm.answers[ExtractedFacts] = ExtractedFacts(facts=[])

    await client.post(url)

    body = await _wait(client, url)
    assert body["status"] == "completed"
    assert body["content"]["topics"] == []
    assert llm.steps == ["ExtractedFacts"]


async def test_second_request_while_pending_is_rejected(
    client: AsyncClient, session_factory: async_sessionmaker[AsyncSession], llm: FakeLLM
) -> None:
    url = await _create(client, session_factory)
    llm.released.clear()

    responses = await asyncio.gather(client.post(url), client.post(url))

    assert sorted(r.status_code for r in responses) == [202, 409]
    llm.released.set()
    assert (await _wait(client, url))["status"] == "completed"


async def test_interrupted_summary_can_be_retried(
    client: AsyncClient,
    session_factory: async_sessionmaker[AsyncSession],
    llm: FakeLLM,
    summary_service: SummaryService,
) -> None:
    url = await _create(client, session_factory)
    llm.released.clear()
    await client.post(url)

    await summary_service.shutdown()
    assert (await client.get(url)).json()["status"] == "pending"
    await summary_service.recover_interrupted()

    assert (await client.get(url)).json()["status"] == "failed"
    llm.released.set()
    assert (await client.post(url)).status_code == 202
    assert (await _wait(client, url))["status"] == "completed"


async def test_rejects_recordings_in_progress_or_without_text(
    client: AsyncClient, session_factory: async_sessionmaker[AsyncSession]
) -> None:
    recording = await _create(client, session_factory, status=TranscriptionStatus.PAUSED)
    empty = await _create(client, session_factory, segments=0)

    assert (await client.post(recording)).json()["code"] == "INVALID_TRANSCRIPTION_STATE"
    response = await client.post(empty)
    assert response.status_code == 409
    assert response.json()["code"] == "EMPTY_TRANSCRIPTION"


@pytest.mark.parametrize("method", ["GET", "POST"])
async def test_requires_session(anonymous_client: AsyncClient, method: str) -> None:
    response = await anonymous_client.request(method, f"{BASE}/{uuid4()}/summary")

    assert response.status_code == 401


async def test_users_cannot_access_each_others_summaries(
    client: AsyncClient,
    anonymous_client: AsyncClient,
    session_factory: async_sessionmaker[AsyncSession],
) -> None:
    url = await _create(client, session_factory)
    await anonymous_client.post("/api/v1/auth/register", json=CREDENTIALS | {"username": "beto"})

    assert (await anonymous_client.get(url)).status_code == 404
    assert (await anonymous_client.post(url)).status_code == 404


async def test_deleting_the_transcription_deletes_its_summaries(
    client: AsyncClient, session_factory: async_sessionmaker[AsyncSession]
) -> None:
    url = await _create(client, session_factory)
    await client.post(url)
    await _wait(client, url)

    async with session_factory.begin() as db:
        await db.delete(await db.get(models.Transcription, UUID(url.split("/")[-2])))

    assert (await client.get(url)).status_code == 404


def test_summary_content_accepts_unknown_owner() -> None:
    content = SummaryContent.model_validate_json(
        '{"overview": "", "topics": [], "decisions": [],'
        ' "action_items": [{"task": "Enviar acta", "owner": null, "due": null}]}'
    )

    assert content.action_items[0].owner is None
