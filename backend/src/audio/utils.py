import numpy as np


def to_mono(audio: np.ndarray) -> np.ndarray:
    """Convierte un arreglo (frames, canales) o (frames,) a mono float32."""
    if audio.ndim == 2:
        audio = audio.mean(axis=1)
    return audio.astype(np.float32, copy=False)


def resample(audio: np.ndarray, source_rate: int, target_rate: int) -> np.ndarray:
    """Remuestreo lineal, suficiente para voz (la captura local ya graba a 16 kHz)."""
    if source_rate == target_rate or len(audio) == 0:
        return audio.astype(np.float32, copy=False)
    target_length = round(len(audio) * target_rate / source_rate)
    positions = np.linspace(0, len(audio) - 1, target_length)
    return np.interp(positions, np.arange(len(audio)), audio).astype(np.float32)


def mix(*tracks: np.ndarray) -> np.ndarray:
    """Suma pistas mono (rellenando con ceros las más cortas) y recorta a [-1, 1]."""
    length = max(len(track) for track in tracks)
    mixed = np.zeros(length, dtype=np.float32)
    for track in tracks:
        mixed[: len(track)] += track
    return np.clip(mixed, -1.0, 1.0)
