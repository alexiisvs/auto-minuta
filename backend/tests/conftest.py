from collections.abc import AsyncIterator, Iterator

import pytest
from httpx import ASGITransport, AsyncClient

from src.main import app
from src.whisper.dependencies import get_transcriber
from tests.fakes import FakeTranscriber


@pytest.fixture
def transcriber() -> FakeTranscriber:
    return FakeTranscriber()


@pytest.fixture(autouse=True)
def _override_dependencies(transcriber: FakeTranscriber) -> Iterator[None]:
    # En los tests nunca se carga el modelo real: se inyecta el fake.
    app.dependency_overrides[get_transcriber] = lambda: transcriber
    yield
    app.dependency_overrides.clear()


@pytest.fixture
async def client() -> AsyncIterator[AsyncClient]:
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac
