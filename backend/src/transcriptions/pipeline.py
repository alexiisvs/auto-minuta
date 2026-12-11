import logging
import threading
from collections.abc import Callable

import numpy as np

from src.audio.constants import SAMPLE_RATE
from src.audio.sources.base import AudioSource
from src.transcriptions.constants import MAX_CHUNK_SECONDS, PROMPT_CONTEXT_CHARS
from src.transcriptions.utils import find_quiet_cut
from src.whisper.client import Transcriber, WhisperSegment

logger = logging.getLogger(__name__)

# Callbacks que se llaman desde el hilo del pipeline (no desde el event loop).
OnSegments = Callable[[list[WhisperSegment], float], None]
OnError = Callable[[Exception], None]

READ_TIMEOUT_SECONDS = 0.2
PAUSE_POLL_SECONDS = 0.1


class TranscriptionPipeline:
    """Motor en vivo: lee audio de una fuente, lo acumula y lo transcribe por bloques.

    Corre en un hilo dedicado para no bloquear el event loop de FastAPI. Whisper (CTranslate2)
    trabaja en C++ y libera el GIL, así que el servidor sigue respondiendo mientras transcribe.
    Los tiempos de cada segmento se entregan relativos al inicio de la grabación, sin contar pausas.
    """

    def __init__(
        self,
        source: AudioSource,
        transcriber: Transcriber,
        chunk_seconds: float,
        on_segments: OnSegments,
        on_error: OnError,
    ) -> None:
        self._source = source
        self._transcriber = transcriber
        self._chunk_frames = int(chunk_seconds * SAMPLE_RATE)
        self._max_chunk_frames = int(max(chunk_seconds, MAX_CHUNK_SECONDS) * SAMPLE_RATE)
        self._on_segments = on_segments
        self._on_error = on_error

        self._buffer: list[np.ndarray] = []
        self._buffered_frames = 0
        self._offset_seconds = 0.0
        self._previous_text = ""

        self._paused = threading.Event()
        self._stop_requested = threading.Event()
        self._thread: threading.Thread | None = None

    def start(self) -> None:
        self._source.start()
        self._thread = threading.Thread(target=self._run, name="transcription", daemon=True)
        self._thread.start()

    def pause(self) -> None:
        self._paused.set()
        self._source.stop()  # libera el micrófono mientras está en pausa

    def resume(self) -> None:
        self._source.start()
        self._paused.clear()

    def stop(self) -> None:
        """Detiene la captura y espera a que se transcriba lo que quedaba en el buffer."""
        self._stop_requested.set()
        self._source.stop()
        if self._thread is not None:
            self._thread.join()

    def _run(self) -> None:
        try:
            while not self._stop_requested.is_set():
                if self._paused.is_set():
                    # Lo grabado antes de pausar se transcribe de inmediato.
                    self._drain_source()
                    self._flush()
                    self._stop_requested.wait(PAUSE_POLL_SECONDS)
                    continue

                block = self._source.read(timeout=READ_TIMEOUT_SECONDS)
                if block is None:
                    continue
                self._append(block)
                if self._buffered_frames >= self._chunk_frames:
                    # Si Whisper se atrasó, se procesa todo lo acumulado de una vez.
                    self._drain_source()
                    self._flush(cut_at_pause=True)
            # Al finalizar se transcribe todo lo que quedó en cola, sin perder el final.
            self._drain_source()
            self._flush()
        except Exception as exc:
            logger.exception("Falló el pipeline de transcripción")
            self._on_error(exc)

    def _append(self, block: np.ndarray) -> None:
        self._buffer.append(block)
        self._buffered_frames += len(block)

    def _drain_source(self) -> None:
        while (block := self._source.read(timeout=0)) is not None:
            self._append(block)

    def _flush(self, cut_at_pause: bool = False) -> None:
        if not self._buffer:
            return
        audio = np.concatenate(self._buffer)
        self._buffer, self._buffered_frames = [], 0
        if cut_at_pause:
            cut = find_quiet_cut(audio[: self._max_chunk_frames])
            if cut < len(audio):
                self._append(audio[cut:])  # el resto se transcribe con el bloque siguiente
            audio = audio[:cut]

        prompt = self._previous_text[-PROMPT_CONTEXT_CHARS:] or None
        segments = self._transcriber.transcribe(audio, initial_prompt=prompt)

        offset = self._offset_seconds
        self._offset_seconds += len(audio) / SAMPLE_RATE
        shifted = [
            WhisperSegment(s.start_seconds + offset, s.end_seconds + offset, s.text)
            for s in segments
        ]
        if shifted:
            self._previous_text = " ".join(s.text for s in shifted)
        self._on_segments(shifted, self._offset_seconds)
