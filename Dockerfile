# Một Dockerfile, hai target: `api` (nhẹ) và `worker` (thêm ffmpeg + opencv; torch thêm ở ngày 2).
FROM python:3.12-slim AS base

COPY --from=ghcr.io/astral-sh/uv:0.5 /uv /uvx /bin/
ENV UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy \
    UV_PROJECT_ENVIRONMENT=/opt/venv \
    PATH="/opt/venv/bin:$PATH" \
    PYTHONUNBUFFERED=1

WORKDIR /app

# Cài dependency trước (cache layer), rồi mới copy mã nguồn.
COPY pyproject.toml uv.lock README.md ./
RUN uv sync --frozen --no-dev --no-install-project --extra server

COPY src ./src
COPY alembic.ini ./
COPY migrations ./migrations
RUN uv sync --frozen --no-dev --extra server

RUN useradd --create-home --uid 1000 app
USER app

# ---------- API ----------
FROM base AS api
EXPOSE 8000
CMD ["uvicorn", "vidsum.api.main:create_app", "--factory", "--host", "0.0.0.0", "--port", "8000"]

# ---------- Worker ----------
FROM base AS worker
USER root
RUN apt-get update \
    && apt-get install -y --no-install-recommends ffmpeg \
    && rm -rf /var/lib/apt/lists/*
# TODO (ngày 2): thêm `--extra features` (torch). Quyết định CPU/GPU ghi vào ADR trước khi thêm.
RUN uv sync --frozen --no-dev --extra server --extra video
USER app
CMD ["arq", "vidsum.worker.main.WorkerSettings"]
