"""Motor de la ventana (texto gris): faster-whisper transcribe cada bloque completo."""

import logging
import os
import time

import numpy as np
from faster_whisper import WhisperModel

from src.whisper.client import SAMPLE_RATE, WhisperSegment, clean_text, resolve_device
from src.whisper.config import WhisperConfig

logger = logging.getLogger(__name__)

LOW_CONFIDENCE_LOGPROB = -1.0  # el mismo umbral que usa Whisper

# Si el texto sale repetido o dudoso, Whisper lo rehace con otra temperatura. Por defecto lo
# intenta hasta 5 veces más, con 5 candidatos cada una, y el texto en vivo se atrasa: aquí, una.
TEMPERATURES = (0.0, 0.4)
RETRY_CANDIDATES = 1


class FasterWhisperClient:
    def __init__(self, config: WhisperConfig) -> None:
        self.model_name = config.MODEL
        self.language = config.LANGUAGE
        self.beam_size = config.BEAM_SIZE
        self.no_speech_threshold = config.NO_SPEECH_THRESHOLD
        self.device, self.compute_type = resolve_device(config.DEVICE, config.COMPUTE_TYPE)
        self.cpu_threads = config.CPU_THREADS or os.cpu_count() or 4

        logger.info(
            "Cargando Whisper '%s' en %s (%s, %d hilos)...",
            self.model_name,
            self.device,
            self.compute_type,
            self.cpu_threads,
        )
        self._model = self._load_model()
        logger.info("Whisper listo.")

    def _load_model(self) -> WhisperModel:
        options = {
            "device": self.device,
            "compute_type": self.compute_type,
            "cpu_threads": self.cpu_threads,
        }
        # Primero se intenta la copia local, para no consultar Hugging Face en cada arranque.
        try:
            return WhisperModel(self.model_name, local_files_only=True, **options)
        except Exception:
            logger.info("Modelo no encontrado en caché: descargando '%s'...", self.model_name)
            return WhisperModel(self.model_name, **options)

    def transcribe(self, audio: np.ndarray) -> list[WhisperSegment]:
        """Transcribe audio PCM float32 mono a 16 kHz. Los tiempos son relativos al bloque."""
        started_at = time.perf_counter()
        segments, _ = self._model.transcribe(
            audio.astype(np.float32, copy=False),
            language=self.language,
            beam_size=self.beam_size,
            vad_filter=True,
            condition_on_previous_text=False,
            temperature=TEMPERATURES,
            best_of=RETRY_CANDIDATES,
        )
        result: list[WhisperSegment] = []
        retried = False
        for segment in segments:  # es un generador: la transcripción ocurre al iterar
            retried = retried or segment.temperature > 0
            text = clean_text(segment.text)
            # Con música de fondo no_speech_prob sube aunque el texto sea correcto: solo se
            # descarta si además Whisper desconfía de lo que escribió.
            is_noise = (
                segment.no_speech_prob > self.no_speech_threshold
                and segment.avg_logprob < LOW_CONFIDENCE_LOGPROB
            )
            if not text or is_noise:
                continue
            result.append(WhisperSegment(segment.start, segment.end, text))
        if retried:
            logger.info(
                "Whisper rehízo un texto dudoso: %.1f s de audio en %.1f s",
                len(audio) / SAMPLE_RATE,
                time.perf_counter() - started_at,
            )
        return result
