import logging
from types import SimpleNamespace

import numpy as np
import pytest

from src.whisper import faster


def _transcribe_with(
    no_speech_prob: float = 0.0, avg_logprob: float = -0.3, temperature: float = 0.0
) -> list:
    segment = SimpleNamespace(
        start=0.0,
        end=2.0,
        text=" Hola",
        no_speech_prob=no_speech_prob,
        avg_logprob=avg_logprob,
        temperature=temperature,
    )
    whisper = faster.FasterWhisperClient.__new__(faster.FasterWhisperClient)  # sin modelo real
    whisper.language, whisper.beam_size, whisper.no_speech_threshold = "es", 1, 0.6
    whisper._model = SimpleNamespace(transcribe=lambda *args, **kwargs: ([segment], None))
    return whisper.transcribe(np.zeros(16_000, dtype=np.float32))


def test_good_text_over_music_is_kept() -> None:
    assert len(_transcribe_with(no_speech_prob=0.66, avg_logprob=-0.31)) == 1


def test_low_confidence_text_without_speech_is_dropped() -> None:
    assert _transcribe_with(no_speech_prob=0.9, avg_logprob=-1.4) == []


def test_only_retries_are_logged(caplog: pytest.LogCaptureFixture) -> None:
    with caplog.at_level(logging.INFO, logger=faster.__name__):
        _transcribe_with(temperature=0.0)
        assert caplog.messages == []
        _transcribe_with(temperature=0.4)
        assert len(caplog.messages) == 1
