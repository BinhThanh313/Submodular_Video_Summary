# syntax=docker/dockerfile:1.7
# Một Dockerfile multi-stage, bốn target: `api` (nhẹ), `worker` (ffmpeg, opencv, torch CPU: docs/adr/0003),
# `worker-gpu` (như worker nhưng torch CUDA 12.8: docs/adr/0005) và `test` (thêm dev, baselines).

FROM python:3.12-slim AS uv-builder
COPY --from=ghcr.io/astral-sh/uv:0.5 /uv /bin/uv
ENV UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy \
    UV_PROJECT_ENVIRONMENT=/opt/venv
WORKDIR /app
COPY pyproject.toml uv.lock README.md ./

# ---------- Builder: API ----------
FROM uv-builder AS api-builder
RUN --mount=type=cache,target=/root/.cache/uv \
    uv sync --frozen --no-dev --no-install-project --extra server
COPY src ./src
RUN --mount=type=cache,target=/root/.cache/uv \
    uv sync --frozen --no-dev --no-editable --extra server

# ---------- Builder: Worker ----------
FROM uv-builder AS worker-builder
RUN --mount=type=cache,target=/root/.cache/uv \
    uv sync --frozen --no-dev --no-install-project --extra server --extra pipeline --extra cpu
COPY src ./src
RUN --mount=type=cache,target=/root/.cache/uv \
    uv sync --frozen --no-dev --no-editable --extra server --extra pipeline --extra cpu

# ---------- Builder: Worker GPU ----------
FROM uv-builder AS worker-gpu-builder
RUN --mount=type=cache,target=/root/.cache/uv \
    uv sync --frozen --no-dev --no-install-project --extra server --extra pipeline --extra cuda
COPY src ./src
RUN --mount=type=cache,target=/root/.cache/uv \
    uv sync --frozen --no-dev --no-editable --extra server --extra pipeline --extra cuda

# ---------- Builder: Test ----------
FROM worker-builder AS test-builder
RUN --mount=type=cache,target=/root/.cache/uv \
    uv sync --frozen --no-editable --group dev --extra server --extra pipeline --extra cpu --extra baselines

# ---------- Runtime chung ----------
FROM python:3.12-slim AS runtime-base
ENV PATH="/opt/venv/bin:$PATH" \
    PYTHONUNBUFFERED=1
WORKDIR /app
RUN useradd --create-home --uid 1000 app

# ---------- API ----------
FROM runtime-base AS api
COPY --from=api-builder /opt/venv /opt/venv
COPY alembic.ini ./
COPY migrations ./migrations
USER app
EXPOSE 8000
CMD ["uvicorn", "vidsum.api.main:create_app", "--factory", "--host", "0.0.0.0", "--port", "8000"]

# ---------- Runtime Worker / Test (có ffmpeg) ----------
FROM runtime-base AS worker-base
RUN apt-get update \
    && apt-get install -y --no-install-recommends ffmpeg \
    && rm -rf /var/lib/apt/lists/*
# Thư mục ghi được cho app: cache đặc trưng và trọng số HuggingFace (compose gắn volume lên đây).
ENV VIDSUM_CACHE_DIR=/var/cache/vidsum/features \
    HF_HOME=/var/cache/huggingface
RUN mkdir -p "$VIDSUM_CACHE_DIR" "$HF_HOME" \
    && chown -R app:app /var/cache/vidsum /var/cache/huggingface

# ---------- Worker ----------
FROM worker-base AS worker
COPY --from=worker-builder /opt/venv /opt/venv
USER app
CMD ["arq", "vidsum.worker.main.WorkerSettings"]

# ---------- Worker GPU (cần NVIDIA Container Toolkit, xem docker-compose.gpu.yml) ----------
FROM worker-base AS worker-gpu
COPY --from=worker-gpu-builder /opt/venv /opt/venv
USER app
CMD ["arq", "vidsum.worker.main.WorkerSettings"]

# ---------- Test ----------
FROM worker-base AS test
COPY --from=test-builder /opt/venv /opt/venv
COPY pyproject.toml ./
RUN chown app:app /app
USER app
CMD ["pytest"]
