import numpy as np

from src.whisper.client import WhisperSegment


class FakeTranscriber:
    """Transcriptor falso: devuelve un segmento por bloque con un texto predecible."""

    model_name = "fake"
    device = "cpu"

    def __init__(self) -> None:
        self.calls = 0

    def transcribe(
        self, audio: np.ndarray, initial_prompt: str | None = None
    ) -> list[WhisperSegment]:
        self.calls += 1
        duration = len(audio) / 16_000
        return [WhisperSegment(0.0, duration, f"bloque {self.calls}")]
