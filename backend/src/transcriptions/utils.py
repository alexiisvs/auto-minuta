import numpy as np

from src.audio.constants import SAMPLE_RATE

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
