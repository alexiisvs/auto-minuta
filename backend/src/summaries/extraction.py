"""Primera parte: de la transcripción a una lista de hechos con respaldo."""

from dataclasses import dataclass

from pydantic import BaseModel, Field

from src.llm.client import LLMClient
from src.summaries.constants import BLOCK_CHARS, CHUNK_CHARS, OVERLAP_CHARS
from src.summaries.prompts import SYSTEM, describe_facts
from src.summaries.schemas import Fact
from src.transcriptions.schemas import TranscriptionSegment

EXTRACT = """\
Extrae los hechos concretos del fragmento: decisiones, tareas, datos, fechas, problemas, \
propuestas y conclusiones.

- "line": el número de la línea donde se dice.
- "text": una sola idea, en una frase completa que se entienda sin leer el resto.
- "context": en pocas palabras, el tema o motivo por el que se dijo.
- Conserva nombres, cifras y fechas tal como aparecen.
- Si algo se propuso pero no se decidió, dilo así.
- Incluye todas las tareas, aunque no se diga quién las hará.
- Ignora saludos, muletillas, pruebas de audio y frases que no se entienden.
- No repitas hechos. Si no hay ninguno, devuelve la lista vacía."""

VERIFY = """\
Revisa si cada uno de estos hechos está respaldado por el fragmento.

{facts}

- "id": el número del hecho.
- "supported": true si el fragmento lo dice; false si agrega, exagera o cambia algo, por ejemplo \
una cifra, un responsable, o una propuesta contada como decisión.
- Responde por todos los hechos."""


class ExtractedFact(BaseModel):
    line: int
    text: str = Field(max_length=200)
    context: str = Field(max_length=150)


class ExtractedFacts(BaseModel):
    facts: list[ExtractedFact] = Field(max_length=25)


class Verdict(BaseModel):
    id: int
    supported: bool


class Verdicts(BaseModel):
    verdicts: list[Verdict]


@dataclass(frozen=True, slots=True)
class Block:
    """Frases seguidas que se le muestran al modelo como una sola línea."""

    start_seconds: float
    text: str


@dataclass(frozen=True, slots=True)
class Chunk:
    blocks: list[Block]
    previous: str  # final del trozo anterior


def split_transcription(segments: list[TranscriptionSegment]) -> list[Chunk]:
    """Divide la transcripción en trozos que caben en el contexto, sin cortar frases."""
    chunks: list[Chunk] = []
    blocks: list[Block] = []
    size = 0
    for block in _group_segments(segments):
        if blocks and size + len(block.text) > CHUNK_CHARS:
            chunks.append(Chunk(blocks, _tail(chunks)))
            blocks, size = [], 0
        blocks.append(block)
        size += len(block.text)
    if blocks:
        chunks.append(Chunk(blocks, _tail(chunks)))
    return chunks


async def extract_facts(llm: LLMClient, chunk: Chunk) -> list[Fact]:
    """Extrae los hechos de un trozo y descarta los que no tienen respaldo en él."""
    fragment = _describe_chunk(chunk)
    extracted = await llm.generate(SYSTEM, f"{fragment}\n\n{EXTRACT}", ExtractedFacts)
    facts = [
        Fact(
            start_seconds=chunk.blocks[fact.line - 1].start_seconds,
            text=fact.text.strip(),
            context=fact.context.strip(),
        )
        for fact in extracted.facts
        # Un hecho que cita una línea inexistente no sale de la transcripción.
        if 1 <= fact.line <= len(chunk.blocks) and fact.text.strip()
    ]
    if not facts:
        return []

    instructions = VERIFY.format(facts=describe_facts(facts))
    result = await llm.generate(SYSTEM, f"{fragment}\n\n{instructions}", Verdicts)
    unsupported = {verdict.id for verdict in result.verdicts if not verdict.supported}
    return [fact for number, fact in enumerate(facts, start=1) if number not in unsupported]


def _group_segments(segments: list[TranscriptionSegment]) -> list[Block]:
    blocks: list[Block] = []
    for segment in segments:
        text = segment.text.strip()
        if not text:
            continue
        if blocks and len(blocks[-1].text) + len(text) < BLOCK_CHARS:
            blocks[-1] = Block(blocks[-1].start_seconds, f"{blocks[-1].text} {text}")
        else:
            blocks.append(Block(segment.start_seconds, text))
    return blocks


def _tail(chunks: list[Chunk]) -> str:
    if not chunks:
        return ""
    return " ".join(block.text for block in chunks[-1].blocks)[-OVERLAP_CHARS:]


def _describe_chunk(chunk: Chunk) -> str:
    lines = "\n".join(f"[{n}] {block.text}" for n, block in enumerate(chunk.blocks, start=1))
    fragment = f"Fragmento de la reunión:\n{lines}"
    if not chunk.previous:
        return fragment
    return (
        "Lo que se decía justo antes (solo para entender; no es parte del fragmento):\n"
        f"{chunk.previous}\n\n{fragment}"
    )
