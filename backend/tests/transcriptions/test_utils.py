from datetime import UTC, datetime
from uuid import uuid4

import numpy as np

from src.audio.constants import SAMPLE_RATE
from src.transcriptions.constants import TranscriptionStatus
from src.transcriptions.schemas import Transcription, TranscriptionSegment
from src.transcriptions.utils import (
    find_quiet_cut,
    format_duration,
    format_timestamp,
    to_markdown,
)


def test_cut_lands_on_the_pause() -> None:
    audio = np.full(5 * SAMPLE_RATE, 0.5, dtype=np.float32)
    pause_start, pause_end = int(4.2 * SAMPLE_RATE), int(4.5 * SAMPLE_RATE)
    audio[pause_start:pause_end] = 0.0

    cut = find_quiet_cut(audio)

    assert pause_start <= cut <= pause_end


def test_cut_stays_in_the_final_part() -> None:
    audio = np.full(5 * SAMPLE_RATE, 0.5, dtype=np.float32)
    audio[:SAMPLE_RATE] = 0.0  # silencio al principio: no debe cortar ahí

    assert find_quiet_cut(audio) >= 3 * SAMPLE_RATE


def test_short_audio_is_not_cut() -> None:
    audio = np.zeros(800, dtype=np.float32)

    assert find_quiet_cut(audio) == len(audio)


def _transcription(segments: list[tuple[float, str]], duration: float) -> Transcription:
    return Transcription(
        id=uuid4(),
        user_id="local",
        title="Reunión 11-12-2026 10:30",
        status=TranscriptionStatus.STOPPED,
        language="es",
        model="small",
        started_at=datetime(2026, 12, 11, 13, 30, tzinfo=UTC),
        duration_seconds=duration,
        segments=[
            TranscriptionSegment(id=uuid4(), start_seconds=start, end_seconds=start + 1, text=text)
            for start, text in segments
        ],
    )


def test_format_timestamp() -> None:
    assert format_timestamp(4.9) == "00:04"
    assert format_timestamp(125) == "02:05"
    assert format_timestamp(3725) == "1:02:05"


def test_format_duration() -> None:
    assert format_duration(42) == "42 s"
    assert format_duration(35 * 60 + 12) == "35 min"
    assert format_duration(95 * 60) == "1 h 35 min"


def test_to_markdown() -> None:
    markdown = to_markdown(
        _transcription([(0.0, "Hola, ¿me escuchan?"), (4.2, "Sí, partamos.")], duration=2100)
    )

    assert markdown.startswith("# Reunión 11-12-2026 10:30\n")
    assert "- **Duración:** 35 min" in markdown
    assert "- **Modelo:** small (es)" in markdown
    assert "**[00:00]** Hola, ¿me escuchan?" in markdown
    assert "**[00:04]** Sí, partamos." in markdown


def test_to_markdown_without_segments() -> None:
    assert "_Sin contenido transcrito._" in to_markdown(_transcription([], duration=0))
