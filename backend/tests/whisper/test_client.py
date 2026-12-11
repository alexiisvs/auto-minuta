import pytest

from src.whisper import client


@pytest.mark.parametrize(
    ("cuda_devices", "device", "compute_type", "expected"),
    [
        (0, "auto", "auto", ("cpu", "int8")),
        (1, "auto", "auto", ("cuda", "float16")),
        (1, "cpu", "auto", ("cpu", "int8")),
        (0, "auto", "float32", ("cpu", "float32")),
    ],
)
def test_resolve_device(monkeypatch, cuda_devices, device, compute_type, expected) -> None:
    monkeypatch.setattr(client.ctranslate2, "get_cuda_device_count", lambda: cuda_devices)

    assert client.resolve_device(device, compute_type) == expected
