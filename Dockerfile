# Một Dockerfile, hai target: `api` (nhẹ) và `worker` (thêm ffmpeg, opencv, torch bản CPU: docs/adr/0003).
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
RUN uv sync --frozen --no-dev --extra server --extra video --extra features
# Thư mục ghi được cho app: cache đặc trưng và trọng số HuggingFace (compose gắn volume lên đây).
ENV VIDSUM_CACHE_DIR=/var/cache/vidsum/features \
    HF_HOME=/var/cache/huggingface
RUN mkdir -p "$VIDSUM_CACHE_DIR" "$HF_HOME" \
    && chown -R app:app /var/cache/vidsum /var/cache/huggingface
USER app
CMD ["arq", "vidsum.worker.main.WorkerSettings"]
