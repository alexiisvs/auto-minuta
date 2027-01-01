"""Las dos llamadas al modelo: tomar notas de un trozo y redactar el resumen."""

from src.llm.client import LLMClient
from src.summaries.constants import MAX_NOTES, NOTE_CHARS, NOTES_CHARS
from src.summaries.prompts import NOTES, SUMMARY, SYSTEM
from src.summaries.schemas import Notes, SummaryContent


async def take_notes(llm: LLMClient, chunks: list[str], index: int) -> list[str]:
    """Resume un trozo en notas. Mientras más trozos haya, menos notas caben de cada uno."""
    max_notes = max(1, min(MAX_NOTES, NOTES_CHARS // (NOTE_CHARS * len(chunks))))
    prompt = NOTES.format(
        part=index + 1, total=len(chunks), text=chunks[index], max_notes=max_notes
    )
    answer = await llm.generate(SYSTEM, prompt, Notes)
    return answer.notes[:max_notes]


async def summarize_text(llm: LLMClient, text: str) -> SummaryContent:
    return await _summarize(llm, f"Transcripción:\n{text}")


async def summarize_notes(llm: LLMClient, notes: list[list[str]]) -> SummaryContent:
    lines = "\n".join(f"- {note}" for chunk in notes for note in chunk)
    return await _summarize(llm, f"Notas de una transcripción, en orden:\n{lines}")


async def _summarize(llm: LLMClient, source: str) -> SummaryContent:
    return await llm.generate(SYSTEM, SUMMARY.format(source=source), SummaryContent)
