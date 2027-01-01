from src.summaries.constants import CHUNK_CHARS
from src.transcriptions.schemas import TranscriptionSegment


def split_transcription(segments: list[TranscriptionSegment]) -> list[str]:
    """Divide la transcripción en trozos que caben en el contexto, sin cortar frases."""
    chunks: list[str] = []
    lines: list[str] = []
    size = 0
    for segment in segments:
        text = segment.text.strip()
        if not text:
            continue
        if lines and size + len(text) > CHUNK_CHARS:
            chunks.append("\n".join(lines))
            lines, size = [], 0
        lines.append(text)
        size += len(text)
    if lines:
        chunks.append("\n".join(lines))
    return chunks
