"""FastAPI app. Chạy: `uvicorn vidsum.api.main:create_app --factory`.

TODO (ngày 8):
- POST /v1/videos            : upload -> BlobStore + VideoRepository
- POST /v1/summarize         : tạo Job, đẩy vào hàng đợi arq, trả job_id
- GET  /v1/jobs/{id}         : trạng thái + kết quả
- GET  /v1/jobs/{id}/events  : SSE tiến độ (Observer)
"""

from __future__ import annotations

from fastapi import FastAPI
from sqlalchemy import text

from vidsum import __version__
from vidsum.settings import Settings, get_settings
from vidsum.storage.db import make_engine


def create_app(settings: Settings | None = None) -> FastAPI:
    settings = settings or get_settings()
    engine = make_engine(settings.database_url)
    app = FastAPI(title="vidsum", version=__version__)

    @app.get("/health")
    def health() -> dict[str, str]:
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        return {"status": "ok", "version": __version__}

    return app
