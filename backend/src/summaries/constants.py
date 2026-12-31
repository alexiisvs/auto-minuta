from enum import StrEnum


class SummaryStatus(StrEnum):
    PENDING = "pending"
    COMPLETED = "completed"
    FAILED = "failed"


# Los tamaños van en caracteres para no depender del tokenizador del modelo. En español, un token
# son unos 3 a 4 caracteres. Están calculados para que cada llamada quepa en CONTEXT_TOKENS.
CHUNK_CHARS = 12_000  # transcripción por trozo: unos 13 minutos de conversación
BLOCK_CHARS = 300  # frases que se juntan en una misma línea numerada
OVERLAP_CHARS = 600  # final del trozo anterior, para entender de qué se venía hablando
SELECTED_FACTS_CHARS = 9_000  # hechos que se usan para redactar

SCORE_BATCH = 60  # hechos que se puntúan por llamada
MIN_IMPORTANCE = 6  # de 1 a 10
