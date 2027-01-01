import asyncio
import re
import time

import numpy as np
from pydantic import BaseModel

from src.summaries.extraction import ExtractedFact, ExtractedFacts, Verdict, Verdicts
from src.summaries.planning import FactScore, FactScores, Outline, Section
from src.summaries.schemas import SummaryContent, Topic
from src.whisper.client import WhisperSegment, WhisperWord


def detect_loud_audio(audio: np.ndarray, min_pause_seconds: float) -> list[tuple[int, int]]:
    """Detector de voz falso: es voz todo lo que no sea cero."""
    loud = np.flatnonzero(audio)
    if len(loud) == 0:
        return []
    gaps = np.flatnonzero(np.diff(loud) > min_pause_seconds * 16_000)
    starts = [loud[0], *loud[gaps + 1]]
    ends = [*(loud[gaps] + 1), loud[-1] + 1]
    return [(int(start), int(end)) for start, end in zip(starts, ends, strict=True)]


class FakeTranscriber:
    """Motor falso de la ventana: devuelve un segmento por bloque con un texto predecible."""

    model_name = "fake"
    device = "cpu"
    language = "es"

    def __init__(self) -> None:
        self.calls = 0
        self.durations: list[float] = []

    def transcribe(self, audio: np.ndarray) -> list[WhisperSegment]:
        self.calls += 1
        duration = len(audio) / 16_000
        self.durations.append(duration)
        return [WhisperSegment(0.0, duration, f"bloque {self.calls}")]


class FakeSession:
    """Sesión falsa de AlignAtt: por cada pasada con audio nuevo escribe una palabra."""

    def __init__(self, transcriber: "FakeStreamingTranscriber") -> None:
        self._transcriber = transcriber
        self._inserted = 0.0
        self._written = 0.0

    def insert_audio(self, audio: np.ndarray) -> None:
        self._inserted += len(audio) / 16_000
        self._transcriber.inserted.append(len(audio) / 16_000)

    def process(self, final: bool = False) -> list[WhisperWord]:
        self._transcriber.calls += 1
        if self._inserted <= self._written:
            return []
        start, self._written = self._written, self._inserted
        return [WhisperWord(start, self._inserted, f" bloque {self._transcriber.calls}.")]


class FakeStreamingTranscriber:
    """Motor falso de AlignAtt, sin modelo: crea sesiones falsas."""

    model_name = "fake"
    device = "cpu"
    language = "es"

    def __init__(self) -> None:
        self.calls = 0
        self.sessions = 0
        self.inserted: list[float] = []  # duración de cada trozo de audio entregado

    def new_session(self) -> FakeSession:
        self.sessions += 1
        return FakeSession(self)


class FakeAudioSource:
    """Fuente de audio falsa, sin dispositivos: produce bloques de 0,5 s de "voz" a un ritmo
    fijo (uno cada 5 ms de reloj), igual que una fuente real pero acelerada."""

    INTERVAL_SECONDS = 0.005

    def __init__(self, block_seconds: float = 0.5) -> None:
        self._block = np.full(int(16_000 * block_seconds), 0.5, dtype=np.float32)
        self._next_at = 0.0
        self.running = False
        self.starts = 0

    def start(self) -> None:
        self.running = True
        self.starts += 1
        self._next_at = time.monotonic() + self.INTERVAL_SECONDS

    def read(self, timeout: float) -> np.ndarray | None:
        if not self.running:
            if timeout > 0:
                time.sleep(min(timeout, 0.01))
            return None
        wait = self._next_at - time.monotonic()
        if wait > timeout:
            if timeout > 0:
                time.sleep(timeout)
            return None
        if wait > 0:
            time.sleep(wait)
        self._next_at += self.INTERVAL_SECONDS
        return self._block

    def stop(self) -> None:
        self.running = False


class FakeLLM:
    """Modelo de lenguaje falso: responde a cada paso del resumen con algo predecible.

    `answers` reemplaza la respuesta de un paso; si es una excepción, la lanza una vez.
    `released` permite dejarlo esperando para observar un resumen a medias.
    """

    model_name = "fake-llm"

    def __init__(self) -> None:
        self.calls: list[tuple[str, str]] = []  # (paso, texto recibido)
        self.answers: dict[type[BaseModel], BaseModel | Exception] = {}
        self.released = asyncio.Event()
        self.released.set()

    @property
    def steps(self) -> list[str]:
        return [step for step, _ in self.calls]

    async def generate(self, system: str, prompt: str, schema: type[BaseModel]) -> BaseModel:
        self.calls.append((schema.__name__, prompt))
        await self.released.wait()
        answer = self.answers.get(schema)
        if isinstance(answer, Exception):
            del self.answers[schema]
            raise answer
        return answer or self._default(schema, prompt)

    def _default(self, schema: type[BaseModel], prompt: str) -> BaseModel:
        if schema is ExtractedFacts:
            number = self.steps.count("ExtractedFacts")
            return ExtractedFacts(
                facts=[ExtractedFact(line=1, text=f"hecho {number}", context="tema")]
            )
        ids = [int(number) for number in re.findall(r"^\[(\d+)\] \(", prompt, re.MULTILINE)]
        if schema is Verdicts:
            return Verdicts(verdicts=[Verdict(id=i, supported=True) for i in ids])
        if schema is FactScores:
            return FactScores(scores=[FactScore(id=i, importance=8) for i in ids])
        if schema is Outline:
            return Outline(sections=[Section(title="Tema", facts=ids)])
        return SummaryContent(
            overview="Resumen de prueba.",
            topics=[Topic(title="Tema", detail="Detalle")],
            decisions=["Se aprobó"],
            action_items=[],
        )
