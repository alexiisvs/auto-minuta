import time

import numpy as np

from src.whisper.client import WhisperSegment


class FakeTranscriber:
    """Transcriptor falso: devuelve un segmento por bloque con un texto predecible."""

    model_name = "fake"
    device = "cpu"
    language = "es"

    def __init__(self) -> None:
        self.calls = 0

    def transcribe(
        self, audio: np.ndarray, initial_prompt: str | None = None
    ) -> list[WhisperSegment]:
        self.calls += 1
        duration = len(audio) / 16_000
        return [WhisperSegment(0.0, duration, f"bloque {self.calls}")]


class FakeAudioSource:
    """Fuente de audio falsa: entrega bloques de 0,5 s de silencio sin tocar dispositivos."""

    def __init__(self, block_seconds: float = 0.5) -> None:
        self._block = np.zeros(int(16_000 * block_seconds), dtype=np.float32)
        self.running = False
        self.starts = 0

    def start(self) -> None:
        self.running = True
        self.starts += 1

    def read(self, timeout: float) -> np.ndarray | None:
        if not self.running:
            if timeout > 0:
                time.sleep(min(timeout, 0.01))
            return None
        time.sleep(0.005)
        return self._block

    def stop(self) -> None:
        self.running = False
