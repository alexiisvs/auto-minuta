from uuid import uuid4

from src.summaries.constants import CHUNK_CHARS, SCORE_BATCH, SELECTED_FACTS_CHARS
from src.summaries.extraction import (
    ExtractedFact,
    ExtractedFacts,
    Verdict,
    Verdicts,
    extract_facts,
    split_transcription,
)
from src.summaries.planning import FactScore, FactScores, select_facts
from src.summaries.prompts import describe_facts
from src.summaries.schemas import Fact
from src.transcriptions.schemas import TranscriptionSegment
from tests.fakes import FakeLLM


def _segments(count: int, chars: int = 100) -> list[TranscriptionSegment]:
    return [
        TranscriptionSegment(
            id=uuid4(), start_seconds=i * 5, end_seconds=i * 5 + 5, text=f"{i} ".ljust(chars, "x")
        )
        for i in range(count)
    ]


def _facts(*texts: str) -> list[Fact]:
    return [Fact(start_seconds=i, text=text, context="") for i, text in enumerate(texts)]


def test_split_keeps_every_sentence_whole_and_in_order() -> None:
    segments = _segments(300)

    chunks = split_transcription(segments)

    assert len(chunks) == 3
    lines = [block.text for chunk in chunks for block in chunk.blocks]
    assert " ".join(lines) == " ".join(segment.text for segment in segments)
    assert all(sum(len(b.text) for b in chunk.blocks) <= CHUNK_CHARS for chunk in chunks)
    assert chunks[0].previous == ""
    assert chunks[0].blocks[-1].text.endswith(chunks[1].previous[-50:])


def test_split_ignores_empty_text() -> None:
    assert split_transcription(_segments(0)) == []
    blank = TranscriptionSegment(id=uuid4(), start_seconds=0, end_seconds=1, text="  ")
    assert split_transcription([blank]) == []


async def test_extract_drops_facts_without_support(llm: FakeLLM) -> None:
    [chunk] = split_transcription(_segments(6))
    llm.answers[ExtractedFacts] = ExtractedFacts(
        facts=[
            ExtractedFact(line=2, text="cierto", context=""),
            ExtractedFact(line=99, text="cita una línea que no existe", context=""),
            ExtractedFact(line=1, text="inventado", context=""),
        ]
    )
    llm.answers[Verdicts] = Verdicts(
        verdicts=[Verdict(id=1, supported=True), Verdict(id=2, supported=False)]
    )

    facts = await extract_facts(llm, chunk)

    assert [fact.text for fact in facts] == ["cierto"]
    assert facts[0].start_seconds == chunk.blocks[1].start_seconds


async def test_extract_and_verify_share_the_start_of_the_prompt(llm: FakeLLM) -> None:
    """Ollama solo reutiliza lo ya leído si el comienzo es idéntico."""
    [chunk] = split_transcription(_segments(6))

    await extract_facts(llm, chunk)

    (_, extract), (_, verify) = llm.calls
    fragment = extract[: extract.index("Extrae los hechos")]
    assert chunk.blocks[-1].text in fragment
    assert verify.startswith(fragment)


async def test_select_keeps_important_facts_in_order(llm: FakeLLM) -> None:
    llm.answers[FactScores] = FactScores(
        scores=[
            FactScore(id=1, importance=6),
            FactScore(id=2, importance=2),
            FactScore(id=4, importance=10),  # al 3 no lo puntuó: se conserva
            FactScore(id=50, importance=10),
        ]
    )

    selected = await select_facts(llm, _facts("a", "b", "c", "d"))

    assert [fact.text for fact in selected] == ["a", "c", "d"]


async def test_select_uses_every_fact_if_none_is_important(llm: FakeLLM) -> None:
    llm.answers[FactScores] = FactScores(scores=[FactScore(id=1, importance=1)])

    assert len(await select_facts(llm, _facts("a"))) == 1


async def test_select_removes_only_identical_facts(llm: FakeLLM) -> None:
    facts = _facts("Se aprobó el plan.", "No se aprobó el plan.", "se aprobó el plan")

    selected = await select_facts(llm, facts)

    assert [fact.text for fact in selected] == ["No se aprobó el plan.", "se aprobó el plan"]


async def test_select_scores_in_batches_and_respects_the_limit(llm: FakeLLM) -> None:
    facts = _facts(*(f"{i} ".ljust(180, "x") for i in range(SCORE_BATCH * 2 + 1)))

    selected = await select_facts(llm, facts)

    assert llm.steps == ["FactScores"] * 3
    assert 0 < len(selected) < len(facts)
    assert len(describe_facts(selected)) <= SELECTED_FACTS_CHARS + len(selected) * 3
