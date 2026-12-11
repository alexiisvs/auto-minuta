import os
from pathlib import Path
from uuid import UUID

from pydantic import ValidationError

from src.transcriptions.schemas import Transcription


class JsonTranscriptionStore:
    """Guarda cada transcripción como un archivo JSON. Operaciones síncronas (de disco).

    Es la única pieza que sabe dónde viven los datos: al migrar a una base de datos se
    reemplaza este módulo y el servicio deja de usarlo, sin tocar routers ni el frontend.
    """

    def __init__(self, data_dir: Path) -> None:
        self._dir = data_dir

    def save(self, transcription_id: UUID, payload: str) -> None:
        self._dir.mkdir(parents=True, exist_ok=True)
        path = self._path(transcription_id)
        tmp = path.with_suffix(".json.tmp")
        tmp.write_text(payload, encoding="utf-8")
        os.replace(tmp, path)  # escritura atómica: nunca queda un JSON a medio escribir

    def get(self, transcription_id: UUID) -> Transcription | None:
        path = self._path(transcription_id)
        if not path.is_file():
            return None
        return Transcription.model_validate_json(path.read_text(encoding="utf-8"))

    def list_all(self) -> list[Transcription]:
        if not self._dir.is_dir():
            return []
        transcriptions = []
        for path in self._dir.glob("*.json"):
            try:
                transcriptions.append(
                    Transcription.model_validate_json(path.read_text(encoding="utf-8"))
                )
            except ValidationError:
                continue  # un archivo dañado no debe romper el historial completo
        return transcriptions

    def _path(self, transcription_id: UUID) -> Path:
        # El id es un UUID validado: no puede contener "../" ni rutas arbitrarias.
        return self._dir / f"{transcription_id}.json"
