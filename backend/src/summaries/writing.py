"""Tercera parte: redactar la minuta a partir del esquema y revisarla contra los hechos."""

from src.llm.client import LLMClient
from src.summaries.planning import Outline
from src.summaries.prompts import SYSTEM, describe_facts
from src.summaries.schemas import Fact, SummaryContent

RULES = """\
- "overview": de 2 a 4 frases con lo esencial de la reunión.
- "topics": un elemento por tema del esquema, que cuente lo que se habló, sin repetir.
- "decisions": solo lo que se decidió o acordó, no lo que se propuso. Lista vacía si no hubo.
- "action_items": solo tareas que alguien debe hacer. "owner" es el responsable y "due" el plazo, \
únicamente si los hechos lo dicen; si no, null. Lista vacía si no hubo.
- Si un hecho posterior cambia o contradice a uno anterior, vale el posterior.
- No unas hechos con causas o consecuencias ("debido a", "por eso") que los hechos no digan.
- No menciones los números de los hechos.
- Escribe en español, claro y directo."""

WRITE = """\
Redacta la minuta usando solo estos hechos y siguiendo este esquema:
{outline}

{rules}"""

REVIEW = """\
Este es el borrador de la minuta:
{draft}

Compáralo con los hechos y devuelve la versión final corregida:
- Quita o corrige todo lo que los hechos no digan.
- Agrega las decisiones y tareas de los hechos que falten.
- Quita lo repetido. Lo que ya está bien, déjalo igual.

Reglas de la minuta:
{rules}"""


async def write_summary(llm: LLMClient, facts: list[Fact], outline: Outline) -> SummaryContent:
    sections = "\n".join(
        f"- {section.title}: hechos {', '.join(map(str, section.facts))}"
        for section in outline.sections
    )
    instructions = WRITE.format(outline=sections, rules=RULES)
    return await llm.generate(SYSTEM, f"{describe_facts(facts)}\n\n{instructions}", SummaryContent)


async def review_summary(
    llm: LLMClient, facts: list[Fact], draft: SummaryContent
) -> SummaryContent:
    instructions = REVIEW.format(draft=draft.model_dump_json(), rules=RULES)
    return await llm.generate(SYSTEM, f"{describe_facts(facts)}\n\n{instructions}", SummaryContent)
