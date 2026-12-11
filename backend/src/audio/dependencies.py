from src.audio.config import audio_settings
from src.audio.constants import AudioCaptureMode
from src.audio.sources.base import AudioSource


async def get_audio_source() -> AudioSource:
    """Crea la fuente de audio según AUDIO_CAPTURE_MODE. Una instancia por grabación."""
    if audio_settings.CAPTURE_MODE == AudioCaptureMode.LOCAL:
        from src.audio.sources.local import LocalAudioSource

        return LocalAudioSource(audio_settings)
    raise NotImplementedError("El modo de captura 'browser' aún no está implementado.")
