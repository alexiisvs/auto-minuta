import numpy as np

from src.audio.utils import mix, resample, to_mono


def test_to_mono_averages_channels() -> None:
    stereo = np.array([[1.0, 0.0], [0.5, 0.5]], dtype=np.float32)

    assert np.allclose(to_mono(stereo), [0.5, 0.5])


def test_resample_changes_length() -> None:
    audio = np.zeros(48_000, dtype=np.float32)

    assert len(resample(audio, 48_000, 16_000)) == 16_000


def test_resample_same_rate_is_noop() -> None:
    audio = np.ones(10, dtype=np.float32)

    assert np.array_equal(resample(audio, 16_000, 16_000), audio)


def test_mix_sums_pads_and_clips() -> None:
    a = np.array([0.4, 0.8, 0.2], dtype=np.float32)
    b = np.array([0.4, 0.8], dtype=np.float32)

    assert np.allclose(mix(a, b), [0.8, 1.0, 0.2])
