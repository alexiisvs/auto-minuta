from abc import ABC, abstractmethod

import numpy as np


class AudioSource(ABC):
    """Fuente de audio intercambiable: entrega bloques PCM float32 mono a 16 kHz.

    El pipeline de transcripción solo conoce esta interfaz, así que la captura local, la del
    navegador o la de Electron se pueden cambiar sin tocar el resto del backend.
    """

    @abstractmethod
    def start(self) -> None:
        """Empieza a capturar. Lanza AudioDeviceNotFound si no hay dispositivo."""

    @abstractmethod
    def read(self, timeout: float) -> np.ndarray | None:
        """Devuelve el siguiente bloque, o None si no llegó nada dentro de `timeout` segundos.

        Con timeout=0 no espera: sirve para vaciar lo que quedó en cola después de stop().
        """

    @abstractmethod
    def stop(self) -> None:
        """Detiene la captura y libera los dispositivos, sin descartar lo ya grabado.

        Se puede volver a llamar a start() para reanudar.
        """
