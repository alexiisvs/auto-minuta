"""Segunda parte: elegir los hechos importantes y agruparlos por tema."""

import re

from pydantic import BaseModel, Field

from src.llm.client import LLMClient
from src.summaries.constants import MIN_IMPORTANCE, SCORE_BATCH, SELECTED_FACTS_CHARS
from src.summaries.prompts import SYSTEM, describe_facts
from src.summaries.schemas import Fact

SCORE = """\
Puntúa qué tan importante es cada hecho para alguien que no asistió a la reunión.

- 9 a 10: decisiones, acuerdos y tareas asignadas.
- 7 a 8: problemas, conclusiones, plazos y cifras relevantes.
- 4 a 6: información de apoyo.
- 1 a 3: detalles menores o comentarios al pasar.

"id" es el número del hecho. Puntúa todos los hechos."""

OUTLINE = """\
Arma el esquema de la minuta agrupando los hechos por tema.

- "title": el tema, corto y específico.
- "facts": los números de los hechos de ese tema, en orden.
- Junta en un mismo tema los hechos relacionados, aunque se hayan dicho en momentos distintos.
- Cada hecho va en un solo tema."""


class FactScore(BaseModel):
    id: int
    importance: int = Field(ge=1, le=10)


class FactScores(BaseModel):
    scores: list[FactScore]


class Section(BaseModel):
    title: str = Field(max_length=80)
    facts: list[int]


class Outline(BaseModel):
    sections: list[Section] = Field(max_length=6)


async def select_facts(llm: LLMClient, facts: list[Fact]) -> list[Fact]:
    """Los hechos importantes que caben en una llamada, en el orden de la reunión."""
    facts = _remove_repeated(facts)
    scores = await _score(llm, facts)
    important = [i for i, score in enumerate(scores) if score >= MIN_IMPORTANCE]
    selected: list[int] = []
    size = 0
    for i in sorted(important or range(len(facts)), key=lambda i: -scores[i]):
        size += len(describe_facts([facts[i]]))
        if size > SELECTED_FACTS_CHARS:
            break
        selected.append(i)
    return [facts[i] for i in sorted(selected)]


async def build_outline(llm: LLMClient, facts: list[Fact]) -> Outline:
    return await llm.generate(SYSTEM, f"{describe_facts(facts)}\n\n{OUTLINE}", Outline)


async def _score(llm: LLMClient, facts: list[Fact]) -> list[int]:
    # Si el modelo se salta un hecho, se conserva: es peor omitir algo que incluirlo de más.
    scores = [MIN_IMPORTANCE] * len(facts)
    for start in range(0, len(facts), SCORE_BATCH):
        batch = facts[start : start + SCORE_BATCH]
        result = await llm.generate(SYSTEM, f"{describe_facts(batch)}\n\n{SCORE}", FactScores)
        for score in result.scores:
            if 1 <= score.id <= len(batch):
                scores[start + score.id - 1] = score.importance
    return scores


def _remove_repeated(facts: list[Fact]) -> list[Fact]:
    """Quita los hechos idénticos y deja el último. Los parecidos se conservan: "se aprobó" y
    "no se aprobó" también se parecen."""
    unique = {" ".join(re.findall(r"\w+", fact.text.lower())): fact for fact in facts}
    return sorted(unique.values(), key=lambda fact: fact.start_seconds)
