import threading

import numpy as np

from src.transcriptions.pipeline import TranscriptionPipeline
from src.whisper.client import WhisperSegment
from tests.fakes import FakeTranscriber

BLOCK = np.zeros(8_000, dtype=np.float32)  # 0,5 s


class QueuedAudioSource:
    """Tiene N bloques ya grabados y los entrega aunque se haya llamado a stop()."""

    def __init__(self, blocks: int) -> None:
        self.remaining = blocks

    def start(self) -> None: ...

    def stop(self) -> None: ...

    def read(self, timeout: float) -> np.ndarray | None:
        if self.remaining == 0:
            return None
        self.remaining -= 1
        return BLOCK


def test_stop_transcribes_everything_still_queued() -> None:
    results: list[tuple[list[WhisperSegment], float]] = []
    done = threading.Event()
    pipeline = TranscriptionPipeline(
        source=QueuedAudioSource(blocks=7),
        transcriber=FakeTranscriber(),
        chunk_seconds=100,  # nunca llega a un bloque completo: todo sale en el flush final
        on_segments=lambda segments, processed: (results.append((segments, processed)), done.set()),
        on_error=lambda exc: None,
    )

    pipeline._stop_requested.set()  # finalizar antes de leer nada
    pipeline._run()

    assert done.is_set()
    _, processed_seconds = results[-1]
    assert processed_seconds == 3.5  # 7 bloques de 0,5 s, ninguno perdido


def test_segment_times_are_offset_across_chunks() -> None:
    results: list[list[WhisperSegment]] = []
    pipeline = TranscriptionPipeline(
        source=QueuedAudioSource(blocks=4),
        transcriber=FakeTranscriber(),
        chunk_seconds=1.0,
        on_segments=lambda segments, processed: results.append(segments),
        on_error=lambda exc: None,
    )

    for _ in range(4):
        pipeline._append(pipeline._source.read(timeout=0))
        if pipeline._buffered_frames >= pipeline._chunk_frames:
            pipeline._flush(cut_at_pause=True)

    pipeline._flush()

    starts = [segments[0].start_seconds for segments in results]
    assert starts[0] == 0.0
    assert all(later > earlier for earlier, later in zip(starts, starts[1:], strict=False))
    assert pipeline._offset_seconds == 2.0  # 4 bloques de 0,5 s, sin perder audio en los cortes


def test_backlog_is_transcribed_in_one_larger_chunk() -> None:
    # Whisper se atrasó: hay 12 s acumulados. Se deben procesar juntos, no de a 5 s.
    transcriber = FakeTranscriber()
    pipeline = TranscriptionPipeline(
        source=QueuedAudioSource(blocks=24),
        transcriber=transcriber,
        chunk_seconds=5.0,
        on_segments=lambda segments, processed: None,
        on_error=lambda exc: None,
    )

    pipeline._append(pipeline._source.read(timeout=0))
    pipeline._drain_source()
    pipeline._flush(cut_at_pause=True)

    assert transcriber.calls == 1
    assert pipeline._offset_seconds + pipeline._buffered_frames / 16_000 == 12.0
    assert pipeline._offset_seconds > 5.0
