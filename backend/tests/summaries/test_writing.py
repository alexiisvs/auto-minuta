from uuid import uuid4

from src.summaries.constants import CHUNK_CHARS, MAX_NOTES, NOTE_CHARS, NOTES_CHARS
from src.summaries.schemas import Notes
from src.summaries.splitting import split_transcription
from src.summaries.writing import take_notes
from src.transcriptions.schemas import TranscriptionSegment
from tests.fakes import FakeLLM


def _segments(count: int, chars: int = 100) -> list[TranscriptionSegment]:
    return [
        TranscriptionSegment(
            id=uuid4(), start_seconds=i * 5, end_seconds=i * 5 + 5, text=f"{i} ".ljust(chars, "x")
        )
        for i in range(count)
    ]


def test_split_keeps_every_sentence_whole_and_in_order() -> None:
    segments = _segments(300)

    chunks = split_transcription(segments)

    assert len(chunks) == 3
    assert "\n".join(chunks).split("\n") == [segment.text for segment in segments]
    assert all(len(chunk.replace("\n", "")) <= CHUNK_CHARS for chunk in chunks)


def test_split_ignores_empty_text() -> None:
    assert split_transcription(_segments(0)) == []
    blank = TranscriptionSegment(id=uuid4(), start_seconds=0, end_seconds=1, text="  ")
    assert split_transcription([blank]) == []


async def test_notes_of_a_long_recording_fit_in_the_last_call(llm: FakeLLM) -> None:
    """Con muchos trozos se piden menos notas de cada uno, y las que sobren se descartan."""
    llm.answers[Notes] = Notes(notes=["x" * NOTE_CHARS] * MAX_NOTES)

    short = await take_notes(llm, ["texto"] * 2, 0)
    long = await take_notes(llm, ["texto"] * 20, 0)

    assert len(short) == MAX_NOTES
    assert 0 < len(long) * NOTE_CHARS * 20 <= NOTES_CHARS
    assert f"máximo de {len(long)} frases" in llm.calls[-1][1]
