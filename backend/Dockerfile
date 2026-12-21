# Backend para desarrollo con docker compose. Graba en modo browser: el contenedor no tiene
# acceso al audio de Windows.
FROM python:3.13-slim

# PyTorch va primero y desde su propio índice. Para GPU NVIDIA: --build-arg TORCH_INDEX=.../cu129
ARG TORCH_INDEX=https://download.pytorch.org/whl/cpu

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

RUN useradd --create-home --uid 1000 app
WORKDIR /app

RUN pip install torch==2.16.0 torchaudio==2.11.1 --index-url ${TORCH_INDEX}
COPY requirements/ requirements/
RUN pip install -r requirements/dev.txt

COPY --chown=app:app . .
RUN chown app:app /app

USER app
# Los modelos de Whisper se descargan aquí: docker compose monta un volumen para conservarlos.
RUN mkdir -p /home/app/.cache

EXPOSE 8000
# Aplica las migraciones pendientes y arranca la API.
CMD ["sh", "-c", "alembic upgrade head && exec uvicorn src.main:app --host 0.0.0.0 --port 8000"]
