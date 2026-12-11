# auto-minuta

Transcribe en tiempo real tus llamadas (Teams, Meet, llamadas telefónicas desde el PC):
graba el audio del sistema y tu micrófono, lo transcribe localmente con Whisper y guarda
cada transcripción para descargarla en Markdown.

> 🚧 En construcción. El plan completo está en [docs/PLAN.md](docs/PLAN.md).

## Stack

- **Backend:** Python 3.13 · FastAPI · faster-whisper
- **Frontend:** React · TypeScript · Vite · Tailwind · TanStack Query

## Privacidad

Todo corre en tu computador: el audio y las transcripciones no se envían a ningún servicio externo.
Grabar llamadas puede requerir el consentimiento de los participantes según tu país.
