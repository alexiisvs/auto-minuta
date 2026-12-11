# auto-minuta

Transcribe en tiempo real tus llamadas (Teams, Meet, Zoom, llamadas desde el PC): graba lo que
suena en el computador **y** tu micrófono, lo transcribe localmente con Whisper y guarda cada
transcripción para descargarla en Markdown.

Todo corre en tu equipo: ni el audio ni el texto se envían a servicios externos.

> El plan, las decisiones de diseño y el roadmap están en [docs/PLAN.md](docs/PLAN.md).

## Stack

- **Backend:** Python 3.13 · FastAPI · faster-whisper · soundcard (loopback de Windows)
- **Frontend:** React 19 · TypeScript · Vite · Tailwind · TanStack Query

## Requisitos

- Windows 10/11 (la captura local usa el loopback de WASAPI).
- Python 3.12 o 3.13.
- Node.js 20 o superior.
- Chrome (Firefox aún no está soportado).
- GPU NVIDIA: opcional. Sin ella, Whisper corre en la CPU.

## Instalación

### Backend

```powershell
cd backend
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements\dev.txt
copy .env.example .env
```

### Frontend

```powershell
cd frontend
npm install
copy .env.example .env.local
```

## Uso

En dos terminales:

```powershell
# Terminal 1: backend (http://127.0.0.1:8000)
cd backend
.venv\Scripts\python -m uvicorn src.main:app --host 127.0.0.1 --port 8000
```

```powershell
# Terminal 2: frontend (http://127.0.0.1:5173)
cd frontend
npm run dev
```

Abre <http://127.0.0.1:5173> en Chrome y presiona **Grabar**.

- El backend tarda unos segundos en arrancar porque carga el modelo de Whisper.
- La primera vez descarga el modelo (`base`, ~150 MB).
- El texto aparece cada ~5 segundos, con unos 4 s de atraso respecto de lo que se dice. **Pausar** libera el micrófono; **Finalizar** transcribe lo
  pendiente y habilita **Descargar .md**.
- Si recargas la página en medio de una grabación, la interfaz la retoma.

La documentación interactiva de la API está en <http://127.0.0.1:8000/docs> (solo con
`ENVIRONMENT=local` o `staging`).

## Configuración (`backend/.env`)

| Variable | Por defecto | Para qué |
|---|---|---|
| `WHISPER_MODEL` | `base` | `tiny`, `base`, `small`, `medium`, `large-v3`, `turbo`. Más grande = más preciso y más lento. En CPU, `small` no alcanza el tiempo real |
| `WHISPER_CPU_THREADS` | `0` | Hilos de CPU para Whisper. `0` = todos |
| `WHISPER_DEVICE` | `auto` | `auto` usa la GPU NVIDIA si existe; si no, la CPU |
| `WHISPER_BEAM_SIZE` | `1` | `5` es algo más preciso, pero más lento |
| `WHISPER_LANGUAGE` | `es` | Idioma de la llamada |
| `AUDIO_OUTPUT_DEVICE` | (vacío) | Nombre o parte del nombre de la salida a capturar. Vacío = la predeterminada de Windows |
| `AUDIO_INPUT_DEVICE` | (vacío) | Igual, para el micrófono |
| `TRANSCRIPTION_CHUNK_SECONDS` | `5` | Cada cuánto se transcribe. Súbelo si la CPU no da abasto |
| `TRANSCRIPTION_DATA_DIR` | `data/transcriptions` | Dónde se guardan las transcripciones |

Si Teams usa unos audífonos distintos a la salida predeterminada de Windows, pon su nombre en
`AUDIO_OUTPUT_DEVICE` (por ejemplo `AUDIO_OUTPUT_DEVICE=Headset`).

### Usar una GPU NVIDIA

Con `WHISPER_DEVICE=auto` se detecta sola, pero faster-whisper necesita además las librerías
de CUDA 12 y cuDNN 9. Sigue la
[guía de GPU de faster-whisper](https://github.com/SYSTRAN/faster-whisper#gpu) para instalarlas.

Al arrancar, el log indica si se usa `cuda` o `cpu`. Con GPU puedes subir a `large-v3` o `turbo`.

## Dónde quedan los datos

- **Transcripciones:** `backend/data/transcriptions/<id>.json` (fuera de git).
- **Modelos de Whisper:** `%USERPROFILE%\.cache\huggingface\hub`. Para liberar espacio, borra
  la carpeta `models--Systran--faster-whisper-*` correspondiente.

## Herramientas de verificación

Desde `backend/`:

```powershell
# Graba 10 s (sistema + micrófono) a un .wav para comprobar la captura
.venv\Scripts\python -m scripts.record_sample 10 muestra.wav

# Transcribe un .wav con la configuración actual y muestra el tiempo que tomó
.venv\Scripts\python -m scripts.transcribe_file muestra.wav
```

## Desarrollo

```powershell
# Backend
cd backend
.venv\Scripts\python -m pytest
.venv\Scripts\ruff check src tests scripts
.venv\Scripts\ruff format src tests scripts

# Frontend
cd frontend
npm run lint
npm run build
```

Commits con [Conventional Commits](https://www.conventionalcommits.org/): tipo en inglés,
descripción en español. Ver [docs/PLAN.md §12](docs/PLAN.md#12-convención-de-commits).

## Problemas frecuentes

| Síntoma | Solución |
|---|---|
| `429 Too Many Requests` al descargar el modelo | Hugging Face limita las descargas anónimas. Espera unos minutos y reintenta |
| El texto llega en bloques grandes y atrasado | La CPU no alcanza con el modelo elegido: la app se pone al día procesando más audio de una vez. Usa `WHISPER_MODEL=base` (o `tiny`) |
| Solo se transcribe tu voz | La llamada suena por otro dispositivo: configura `AUDIO_OUTPUT_DEVICE` |
| "No se pudo conectar con el servidor" | El backend no está corriendo o sigue cargando el modelo |

## Privacidad y consentimiento

Grabar llamadas puede requerir el consentimiento de los participantes según tu país.
La interfaz muestra siempre un indicador de "Grabando"; avisa a los demás antes de empezar.
