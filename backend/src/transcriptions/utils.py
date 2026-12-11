from typing import TYPE_CHECKING

import numpy as np

from src.audio.constants import SAMPLE_RATE

if TYPE_CHECKING:
    from src.transcriptions.schemas import Transcription

CUT_SEARCH_SECONDS = 1.5  # dónde buscar el corte: al final del bloque
CUT_WINDOW_SECONDS = 0.1


def find_quiet_cut(audio: np.ndarray) -> int:
    """Índice donde cortar el bloque: la ventana más silenciosa de su tramo final.

    Cortar en una pausa (y no justo a los N segundos) evita partir palabras por la mitad.
    Lo que queda después del corte pasa al bloque siguiente.
    """
    window = int(CUT_WINDOW_SECONDS * SAMPLE_RATE)
    search_start = max(len(audio) // 2, len(audio) - int(CUT_SEARCH_SECONDS * SAMPLE_RATE))
    region = audio[search_start:]
    windows = len(region) // window
    if windows < 2:
        return len(audio)
    energy = np.sqrt(np.mean(region[: windows * window].reshape(windows, window) ** 2, axis=1))
    quietest = int(np.argmin(energy))
    return search_start + quietest * window + window // 2


def format_timestamp(seconds: float) -> str:
    """12.3 → '00:12'; 3725 → '1:02:05'."""
    hours, remainder = divmod(int(seconds), 3600)
    minutes, secs = divmod(remainder, 60)
    return f"{hours}:{minutes:02d}:{secs:02d}" if hours else f"{minutes:02d}:{secs:02d}"


def format_duration(seconds: float) -> str:
    if seconds < 60:
        return f"{int(seconds)} s"
    hours, minutes = divmod(round(seconds / 60), 60)
    return f"{hours} h {minutes} min" if hours else f"{minutes} min"


def to_markdown(transcription: "Transcription") -> str:
    started = transcription.started_at.astimezone()
    lines = [
        f"# {transcription.title}",
        "",
        f"- **Inicio:** {started:%d-%m-%Y %H:%M}",
        f"- **Duración:** {format_duration(transcription.duration_seconds)}",
        f"- **Modelo:** {transcription.model} ({transcription.language})",
        "",
        "---",
        "",
    ]
    for segment in transcription.segments:
        lines += [f"**[{format_timestamp(segment.start_seconds)}]** {segment.text}", ""]
    if not transcription.segments:
        lines += ["_Sin contenido transcrito._", ""]
    return "\n".join(lines)


def export_filename(transcription: "Transcription") -> str:
    return f"minuta-{transcription.started_at.astimezone():%Y-%m-%d-%H%M}.md"
