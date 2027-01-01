# auto-minuta

Transcribe en tiempo real tus llamadas (Teams, Meet, Zoom, llamadas desde el PC): graba lo que
suena en el computador (y, si quieres, tu micrófono), lo transcribe localmente con Whisper y
guarda cada transcripción para descargarla en Markdown. Si quieres, genera un resumen con un modelo
de lenguaje local.

Todo corre en tu equipo: ni el audio ni el texto se envían a servicios externos.

> El plan, las decisiones de diseño y el roadmap están en [docs/PLAN.md](docs/PLAN.md).

## Stack

- **Backend:** Python 3.13 · FastAPI · faster-whisper · WhisperLiveKit (SimulStreaming) ·
  soundcard (loopback de Windows)
- **Resúmenes:** Ollama · Qwen 3.5
- **Base de datos:** PostgreSQL 18 (en Docker) · SQLAlchemy 2 async · Alembic
- **Frontend:** React 19 · TypeScript · Vite · Tailwind · TanStack Query

## Requisitos

- Docker Desktop.
- Chrome (Firefox aún no está soportado).
- GPU NVIDIA: opcional y, por ahora, solo sin Docker. Sin ella, Whisper corre en la CPU con el
  mecanismo `window` (ver [Transcripción en vivo](#transcripción-en-vivo)).

Para correr el backend y el frontend sin Docker, además: Windows 10/11, Python 3.12 o 3.13 y
Node.js 20.19 o superior.

## Con Docker (recomendado)

```powershell
copy backend\.env.example backend\.env

# Genera una clave y pégala en AUTH_JWT_SECRET, dentro de backend\.env
docker run --rm python:3.13-slim python -c "import secrets; print(secrets.token_urlsafe(48))"

docker compose up --build
```

Enciende PostgreSQL, Ollama, el backend (<http://127.0.0.1:8000>) y el frontend
(<http://127.0.0.1:5173>). La primera vez tarda bastante: construye las imágenes y descarga Ollama,
el modelo de Whisper y el de los resúmenes (~2,7 GB). Se puede grabar antes de que termine este último.

- El backend aplica las migraciones pendientes cada vez que arranca.
- En Docker el audio siempre lo graba Chrome (`AUDIO_CAPTURE_MODE=browser`, fijado en
  `docker-compose.yml`): el contenedor no tiene acceso al audio de Windows.
- Whisper corre siempre en la CPU con el mecanismo `window`, aunque `backend/.env` diga otra cosa.
- Las fechas usan la hora de `America/Santiago`. Para otra zona, define `TZ` antes de levantar
  (`$env:TZ="America/Lima"`).
- Los cambios en `frontend/src` se recargan solos. Los de `backend/src` se aplican con
  `docker compose restart backend`, porque reiniciar el backend finaliza la grabación en curso. Para
  que se recargue solo mientras desarrollas: `$env:BACKEND_RELOAD=1; docker compose up`.
- Si cambias dependencias (`requirements/`, `package.json`) o un `Dockerfile`, vuelve a correr
  `docker compose up --build`.
- `docker compose down` apaga todo y conserva los datos. Si estabas grabando, espera hasta 2 minutos
  a que se transcriba lo pendiente.

## Sin Docker (solo Windows)

Permite usar `AUDIO_CAPTURE_MODE=local`: el backend graba el audio del PC sin pasar por Chrome.

### Backend

PyTorch se instala primero, desde el índice que corresponde a tu equipo:

```powershell
cd backend
python -m venv .venv

# Sin GPU NVIDIA:
.venv\Scripts\python -m pip install torch==2.16.0 torchaudio==2.11.1 --index-url https://download.pytorch.org/whl/cpu
# Con GPU NVIDIA (CUDA 12.9):
.venv\Scripts\python -m pip install torch==2.16.0 torchaudio==2.11.1 --index-url https://download.pytorch.org/whl/cu129

.venv\Scripts\python -m pip install -r requirements\dev.txt
copy .env.example .env

# Genera una clave y pégala en AUTH_JWT_SECRET, dentro de .env
.venv\Scripts\python -c "import secrets; print(secrets.token_urlsafe(48))"
```

### Base de datos

Con Docker Desktop abierto:

```powershell
docker compose up -d db                    # desde la raíz: enciende solo PostgreSQL
cd backend
.venv\Scripts\alembic upgrade head         # crea o actualiza las tablas
```

Repite `alembic upgrade head` cada vez que bajes cambios con migraciones nuevas.

### Frontend

```powershell
cd frontend
npm install
copy .env.example .env.local
```

### Arranque

Con PostgreSQL encendido (`docker compose up -d db`), en dos terminales:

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

## Uso

Abre <http://127.0.0.1:5173> en Chrome, crea una cuenta y presiona **Grabar**. También
sirve <http://localhost:5173>, pero la sesión es aparte: hay que iniciarla en cada dirección.

- El backend tarda unos segundos en arrancar porque carga el modelo de Whisper. Al arrancar, el
  log indica el dispositivo (`cpu` o `cuda`) y el mecanismo de transcripción.
- La primera vez descarga el modelo (`base`, ~150 MB).
- El texto aparece en gris mientras se habla y se guarda al terminar cada frase. **Pausar**
  detiene la captura; **Finalizar** transcribe lo pendiente y habilita **Descargar .md**.
- Si recargas la página en medio de una grabación, la interfaz la retoma.
- Con `AUDIO_CAPTURE_MODE=browser`, al **Grabar** Chrome pregunta qué compartir: elige
  **Pantalla completa** y activa el audio del sistema para captar todo lo que suena en el equipo
  (incluida la app de escritorio de Zoom o Teams). Una pestaña capta solo esa pestaña. En pausa no
  se envía audio, aunque Chrome siga mostrando que compartes. Si recargas la página o dejas de
  compartir, la grabación se pausa y al **Reanudar** Chrome vuelve a preguntar.
- Cada usuario ve solo sus transcripciones. La sesión dura 7 días.
- Solo puede haber una grabación a la vez en todo el servidor. Si cierras sesión mientras grabas,
  **la grabación sigue**: vuelve a entrar para finalizarla.

- **Generar resumen** aparece al finalizar una grabación y en su detalle, dentro de **Grabaciones**
  (ver [Resúmenes](#resúmenes)).

La documentación interactiva de la API está en <http://127.0.0.1:8000/docs> (solo con
`ENVIRONMENT=local` o `staging`).

## Transcripción en vivo

Hay dos mecanismos. Se eligen con `TRANSCRIPTION_MECHANISM` en `backend/.env`:

| Mecanismo | Cómo funciona | Pensado para |
|---|---|---|
| `window` (por defecto) | Cada 2 s vuelve a transcribir la frase en curso, que crece hasta la próxima pausa; el texto en gris puede corregirse mientras crece. Usa faster-whisper | CPU |
| `alignatt` | SimulStreaming (AlignAtt): Whisper escribe cada palabra una sola vez, cuando su atención indica que ya escuchó lo suficiente. Usa faster-whisper para leer el audio y PyTorch para escribir | GPU |
| `auto` | `alignatt` si hay una GPU NVIDIA disponible; si no, `window` | — |

En ambos, los silencios no pasan por Whisper (detector de voz Silero).

### Mediciones

Con el modelo `base` en un Ryzen 5 3500U, sin GPU, transcribiendo dos audios de prueba en
español:

| Mecanismo | Error de palabras | Atraso |
|---|---|---|
| `window` | ~9-12 % | ~3 s |
| `alignatt` | ~14 % | Crece sin parar: hasta varios minutos |

En CPU, `alignatt` no alcanza el tiempo real y el atraso se acumula; por eso `window` es el
valor por defecto. Con GPU, `alignatt` todavía no está medido.

## Resúmenes

Solo se generan al presionar **Generar resumen**, a partir de la transcripción guardada. El modelo
corre en tu equipo, en segundo plano: puedes salir de la página. Se genera uno a la vez.

- **Hasta unos 13 minutos:** una sola llamada al modelo, con la transcripción completa.
- **Más larga:** se divide en trozos de unos 13 minutos, se toman notas de cada uno y una última
  llamada redacta el resumen a partir de ellas.

El resumen incluye los temas y, si las hubo, las decisiones y las tareas. Sirve para reuniones, clases,
videos o conversaciones.

Si falla, **Reintentar** sigue desde el último trozo leído. Un modelo chico se equivoca: revisa lo
importante contra la transcripción.

En CPU es lento y compite con Whisper: evita generar un resumen mientras grabas. Medido en un Ryzen 5
3500U con `qwen3.5:2b`: 30 segundos de audio tardan cerca de 1 minuto y una reunión de 4 minutos, unos 3.
`qwen3.5:4b` resume mejor, pero tarda más.

Para cambiar de modelo con Docker, define `LLM_MODEL` en un archivo `.env` junto a
`docker-compose.yml` (no en `backend/.env`) y corre `docker compose up -d`: se descarga solo. Sin Docker, instala
[Ollama](https://ollama.com), corre `ollama pull qwen3.5:2b` y usa `backend/.env`.

## Configuración (`backend/.env`)

| Variable | Por defecto | Para qué |
|---|---|---|
| `DATABASE_URL` | (obligatoria) | Conexión a PostgreSQL. El valor de `.env.example` coincide con `docker-compose.yml` |
| `AUTH_JWT_SECRET` | (obligatoria) | Firma las sesiones. Mínimo 32 caracteres. Si la cambias, todos deben volver a entrar |
| `AUTH_SESSION_DAYS` | `7` | Cuánto dura la sesión |
| `TRANSCRIPTION_MECHANISM` | `window` | `window`, `alignatt` o `auto` (ver [Transcripción en vivo](#transcripción-en-vivo)) |
| `TRANSCRIPTION_STEP_SECONDS` | (vacío) | Cada cuánto se procesa el audio nuevo. Vacío = 2 s en `window`, 1 s en `alignatt` |
| `TRANSCRIPTION_PAUSE_SECONDS` | `0.5` | Pausa que da por terminada una frase |
| `TRANSCRIPTION_MAX_WINDOW_SECONDS` | `15` | `window`: largo máximo de la frase que se vuelve a transcribir (5 a 28) |
| `TRANSCRIPTION_MAX_LINE_SECONDS` | `20` | `alignatt`: sin pausas, la línea se cierra en el próximo punto |
| `WHISPER_MODEL` | `base` | `tiny`, `base`, `small`, `medium`, `large-v3`, `turbo`. Más grande = más preciso y más lento. En CPU, `small` no alcanza el tiempo real |
| `WHISPER_DEVICE` | `auto` | `auto` usa la GPU NVIDIA si existe; si no, la CPU |
| `WHISPER_LANGUAGE` | `es` | Idioma de la llamada |
| `WHISPER_BEAM_SIZE` | `1` | `5` es algo más preciso, pero más lento |
| `WHISPER_COMPUTE_TYPE` | `auto` | `window`: precisión del modelo (`int8`, `float16`, ...) |
| `WHISPER_CPU_THREADS` | `0` | `window`: hilos de CPU para Whisper. `0` = todos |
| `WHISPER_FRAME_THRESHOLD` | `25` | `alignatt`: más alto = espera más antes de escribir cada palabra y se equivoca menos |
| `WHISPER_AUDIO_MAX_SECONDS` | `30` | `alignatt`: audio que Whisper conserva como contexto (5 a 30) |
| `LLM_BASE_URL` | `http://127.0.0.1:11434` | Servidor de Ollama. Con Docker se ignora |
| `LLM_MODEL` | `qwen3.5:2b` | Modelo de los resúmenes. Con Docker se define aparte (ver [Resúmenes](#resúmenes)) |
| `LLM_TIMEOUT_SECONDS` | `1800` | Espera máxima por cada llamada al modelo |
| `AUDIO_CAPTURE_MODE` | `local` | `local`: el backend graba el audio de este PC (solo Windows). `browser`: lo graba Chrome y lo envía al backend |
| `AUDIO_CAPTURE_MICROPHONE` | `false` | `true` mezcla también tu micrófono. Usa audífonos para evitar eco |
| `AUDIO_OUTPUT_DEVICE` | (vacío) | `local`: nombre o parte del nombre de la salida a capturar. Vacío = la predeterminada de Windows |
| `AUDIO_INPUT_DEVICE` | (vacío) | `local`: igual que `AUDIO_OUTPUT_DEVICE`, para el micrófono |

Si Teams usa unos audífonos distintos a la salida predeterminada de Windows, pon su nombre en
`AUDIO_OUTPUT_DEVICE` (por ejemplo `AUDIO_OUTPUT_DEVICE=Headset`).

### Usar una GPU NVIDIA

1. Sin Docker, instala PyTorch desde el índice `cu129` (ver [Backend](#backend)). En Docker la GPU aún
   no está soportada.
2. faster-whisper necesita además las librerías de CUDA 12 y cuDNN 9. Sigue la
   [guía de GPU de faster-whisper](https://github.com/SYSTRAN/faster-whisper#gpu) para
   instalarlas.
3. Pon `TRANSCRIPTION_MECHANISM=alignatt` (o `auto`).

Al arrancar, el log indica si se usa `cuda` o `cpu`. Con GPU puedes subir a `large-v3` o `turbo`.

## Dónde quedan los datos

- **Transcripciones:** en PostgreSQL, en el volumen `auto-minuta_db_data` de Docker.
  `docker compose down` lo conserva; `docker compose down -v` **borra todos los datos** (y los
  modelos descargados).
- **Resúmenes:** en PostgreSQL, junto a su transcripción.
- **Modelo de los resúmenes:** con Docker, en el volumen `auto-minuta_ollama_models`.
- **Modelos de Whisper:**
  - Con Docker: en el volumen `auto-minuta_whisper_models`.
  - Sin Docker, `window`: `%USERPROFILE%\.cache\huggingface\hub`. Para liberar espacio, borra la carpeta
    `models--Systran--faster-whisper-*` correspondiente.
  - `alignatt`: además usa el modelo original de OpenAI, en `%USERPROFILE%\.cache\whisper`.

## Herramientas de verificación

Desde `backend/`:

```powershell
# Graba 10 s con la configuración de audio actual a un .wav para comprobar la captura
.venv\Scripts\python -m scripts.record_sample 10 muestra.wav

# Transcribe un .wav con faster-whisper y muestra el tiempo que tomó
.venv\Scripts\python -m scripts.transcribe_file muestra.wav
```

## Desarrollo

Con Docker, los comandos del backend corren dentro del contenedor:

```powershell
docker compose exec backend pytest
docker compose exec backend ruff check src tests scripts alembic
docker compose exec backend alembic revision --autogenerate -m "add summary table"
```

Las migraciones generadas así aparecen en `backend/alembic/versions`, porque esa carpeta está montada.
Dentro del contenedor se omiten los tests de la captura local (solo corren en Windows).

Sin Docker:

```powershell
# Backend
cd backend
.venv\Scripts\python -m pytest
.venv\Scripts\ruff check src tests scripts alembic
.venv\Scripts\ruff format src tests scripts alembic

# Al cambiar un models.py: genera la migración, revísala y aplícala
.venv\Scripts\alembic revision --autogenerate -m "add summary table"
.venv\Scripts\alembic upgrade head

# Frontend
cd frontend
npm run lint
npm run build
```

Los tests necesitan PostgreSQL encendido. Usan su propia base (`auto_minuta_test`), que se crea
de nuevo en cada ejecución.

Commits con [Conventional Commits](https://www.conventionalcommits.org/): tipo en inglés,
descripción en español. Ver [docs/PLAN.md §12](docs/PLAN.md#12-convención-de-commits).

## Problemas frecuentes

| Síntoma | Solución |
|---|---|
| `429 Too Many Requests` al descargar el modelo | Hugging Face limita las descargas anónimas. Espera unos minutos y reintenta |
| El texto llega cada vez más atrasado | La CPU no alcanza con el modelo o el mecanismo elegido. Usa `TRANSCRIPTION_MECHANISM=window` y `WHISPER_MODEL=base` (o `tiny`) |
| No se transcribe lo que suena en el PC | La llamada suena por otro dispositivo: configura `AUDIO_OUTPUT_DEVICE` |
| El backend no arranca: `ConnectionRefusedError` | PostgreSQL está apagado. Abre Docker Desktop y ejecuta `docker compose up -d db` |
| El backend no arranca: `relation "..." does not exist` | Faltan migraciones: `.venv\Scripts\alembic upgrade head` |
| El backend no arranca: error en `JWT_SECRET` | Falta `AUTH_JWT_SECRET`, o es muy corta, en `backend/.env` (ver [Con Docker](#con-docker-recomendado)) |
| "No se pudo conectar con el servidor" | El backend no está corriendo o sigue cargando el modelo. Con Docker, revisa `docker compose logs backend` |
| El resumen falla: "aún no está descargado" | Revisa el avance con `docker compose logs ollama-pull` |
| Con Docker, una variable de `backend/.env` toma un valor raro | `docker compose` lee como valor el comentario de una variable vacía (`CLAVE=   # comentario`). Deja el comentario en su propia línea |

## Privacidad y consentimiento

Grabar llamadas puede requerir el consentimiento de los participantes según tu país.
La interfaz muestra siempre un indicador de "Grabando"; avisa a los demás antes de empezar.
