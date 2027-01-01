from enum import StrEnum


class SummaryStatus(StrEnum):
    PENDING = "pending"
    COMPLETED = "completed"
    FAILED = "failed"


# Los tamaños van en caracteres para no depender del tokenizador del modelo. En español, un token
# son unos 3 a 4 caracteres. Están calculados para que cada llamada quepa en CONTEXT_TOKENS.
CHUNK_CHARS = 12_000  # transcripción por trozo: unos 13 minutos de conversación

# Solo si hay más de un trozo: notas que se toman de cada uno para redactar el resumen.
MAX_NOTES = 15
NOTE_CHARS = 200  # largo máximo de una nota
NOTES_CHARS = 15_000  # notas de todos los trozos juntas
