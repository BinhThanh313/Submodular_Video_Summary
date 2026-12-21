"""FastAPI app (US-12, US-13). Chạy: `uvicorn vidsum.api.main:create_app --factory`.

TODO (ngày 8):
- GET /v1/jobs/{id}/events   : SSE tiến độ (US-15, Observer)
- GET /v1/jobs/{id}/download : tải kết quả zip/json (US-16)
"""

from __future__ import annotations

import hashlib
import tempfile
import uuid
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Annotated, Any

from fastapi import FastAPI, File, Response, UploadFile
from fastapi.responses import JSONResponse
from sqlalchemy import text
from sqlalchemy.orm import Session, sessionmaker

from vidsum import __version__
from vidsum.api.errors import ApiError, register_error_handlers
from vidsum.api.schemas import (
    JobDetailResponse,
    SummarizeRequest,
    SummarizeResponse,
    SummaryFrameResponse,
    VideoDetailResponse,
    VideoUploadResponse,
)
from vidsum.settings import Settings, get_settings
from vidsum.storage.blob import BlobStore, video_blob_key
from vidsum.storage.db import make_engine, make_session_factory
from vidsum.storage.models import Job, JobStatus
from vidsum.storage.repositories import JobRepository, JobSpec, VideoRepository
from vidsum.worker.main import build_blob_store
from vidsum.worker.queue import ArqJobQueue, JobQueue

_ALLOWED_EXTENSIONS = frozenset({".mp4", ".mkv", ".avi", ".mov"})
_UPLOAD_CHUNK_BYTES = 1024 * 1024  # 1 MiB mỗi lần đọc để tránh nạp cả video vào RAM
_BYTES_PER_MB = 1024 * 1024


def _validate_upload_format(file: UploadFile) -> tuple[str, str]:
    raw_name = (file.filename or "").replace("\\", "/")
    safe_name = Path(raw_name).name
    suffix = Path(safe_name).suffix.lower()
    if not safe_name or suffix not in _ALLOWED_EXTENSIONS:
        allowed = ", ".join(sorted(_ALLOWED_EXTENSIONS))
        raise ApiError(
            415,
            "unsupported_media_type",
            f"Định dạng file không được hỗ trợ ({suffix or 'không có đuôi'}); "
            f"chỉ hỗ trợ: {allowed}",
        )
    content_type = (file.content_type or "").lower().strip()
    is_allowed_mime = (
        not content_type
        or content_type == "application/octet-stream"
        or content_type.startswith("video/")
    )
    if not is_allowed_mime:
        raise ApiError(
            415,
            "unsupported_media_type",
            f"Loại nội dung {file.content_type!r} không phải video hợp lệ",
        )
    return safe_name, suffix


async def _stream_to_temp_file(file: UploadFile, *, max_upload_mb: int) -> tuple[Path, str]:
    max_bytes = max_upload_mb * _BYTES_PER_MB
    hasher = hashlib.sha256()
    total_bytes = 0
    temp_path: Path | None = None
    try:
        with tempfile.NamedTemporaryFile(mode="wb", prefix="vidsum_upload_", delete=False) as tmp:
            temp_path = Path(tmp.name)
            while chunk := await file.read(_UPLOAD_CHUNK_BYTES):
                total_bytes += len(chunk)
                if total_bytes > max_bytes:
                    raise ApiError(
                        413,
                        "video_too_large",
                        f"File vượt quá giới hạn dung lượng tối đa {max_upload_mb} MB",
                    )
                hasher.update(chunk)
                tmp.write(chunk)
        if total_bytes == 0:
            raise ApiError(
                422,
                "empty_video",
                "File video tải lên rỗng; hãy chọn file có nội dung hợp lệ",
            )
        return temp_path, hasher.hexdigest()
    except BaseException:
        if temp_path is not None:
            temp_path.unlink(missing_ok=True)
        raise


def _build_job_response(job: Job) -> dict[str, Any]:
    detail = JobDetailResponse(
        job_id=job.id,
        video_id=job.video_id,
        status=job.status.value,
        progress=job.progress,
        k=job.k,
        query=job.query,
        lam=job.lam,
        method=job.method,
        created_at=job.created_at,
        started_at=job.started_at,
        finished_at=job.finished_at,
        error=job.error if job.status is JobStatus.FAILED else None,
        objective_value=(
            job.summary.objective_value
            if job.status is JobStatus.DONE and job.summary is not None
            else None
        ),
        runtime_ms=(
            job.summary.runtime_ms
            if job.status is JobStatus.DONE and job.summary is not None
            else None
        ),
        frames=(
            [
                SummaryFrameResponse(
                    rank=frame.rank,
                    frame_index=frame.frame_index,
                    timestamp_s=frame.timestamp_s,
                    gain=frame.gain,
                )
                for frame in job.summary.frames
            ]
            if job.status is JobStatus.DONE and job.summary is not None
            else None
        ),
    )
    return detail.model_dump(mode="json", exclude_none=True)


def _register_video_routes(
    app: FastAPI,
    *,
    session_factory: sessionmaker[Session],
    blob_store: BlobStore,
    settings: Settings,
) -> None:
    @app.post(
        "/v1/videos",
        response_model=VideoUploadResponse,
        responses={200: {"model": VideoUploadResponse}, 201: {"model": VideoUploadResponse}},
    )
    async def upload_video(file: Annotated[UploadFile, File()]) -> Response:
        safe_name, suffix = _validate_upload_format(file)
        temp_path, sha256 = await _stream_to_temp_file(file, max_upload_mb=settings.max_upload_mb)
        try:
            with session_factory() as session:
                videos = VideoRepository(session)
                existing = videos.find_by_sha256(sha256)
                if existing is not None:
                    return JSONResponse(status_code=200, content={"video_id": str(existing.id)})
                key = video_blob_key(sha256, suffix)
                storage_uri = blob_store.put_file(key, temp_path)
                video = videos.add(filename=safe_name, storage_uri=storage_uri, sha256=sha256)
                session.commit()
                return JSONResponse(status_code=201, content={"video_id": str(video.id)})
        finally:
            temp_path.unlink(missing_ok=True)

    @app.get("/v1/videos/{video_id}", response_model=VideoDetailResponse)
    def get_video(video_id: uuid.UUID) -> VideoDetailResponse:
        with session_factory() as session:
            video = VideoRepository(session).get(video_id)
            if video is None:
                raise ApiError(
                    404,
                    "video_not_found",
                    f"Không tìm thấy video với mã {video_id}",
                )
            return VideoDetailResponse(
                video_id=video.id,
                filename=video.filename,
                sha256=video.sha256,
                duration_s=video.duration_s,
                fps_sampled=video.fps_sampled,
                n_frames=video.n_frames,
                created_at=video.created_at,
            )


def _register_job_routes(
    app: FastAPI,
    *,
    session_factory: sessionmaker[Session],
    queue: JobQueue,
    settings: Settings,
) -> None:
    @app.post("/v1/summarize", status_code=202, response_model=SummarizeResponse)
    async def create_summarize_job(payload: SummarizeRequest) -> SummarizeResponse:
        effective_lam = payload.lam if payload.lam is not None else settings.query_weight
        spec = JobSpec(
            k=payload.k,
            query=payload.query,
            lam=effective_lam,
            method=payload.method,
        )
        with session_factory() as session:
            if VideoRepository(session).get(payload.video_id) is None:
                raise ApiError(
                    404,
                    "video_not_found",
                    f"Không tìm thấy video với mã {payload.video_id}",
                )
            job = JobRepository(session).create(payload.video_id, spec)
            session.commit()
            job_id = job.id
            status_value = job.status.value

        try:
            await queue.enqueue(job_id)
        except Exception as exc:
            with session_factory() as session:
                jobs = JobRepository(session)
                stored_job = jobs.get(job_id)
                if stored_job is not None:
                    jobs.mark_failed(stored_job, f"Không đẩy được job vào hàng đợi: {exc}")
                    session.commit()
            raise

        return SummarizeResponse(job_id=job_id, status=status_value)

    @app.get("/v1/jobs/{job_id}", response_model=JobDetailResponse)
    def get_job(job_id: uuid.UUID) -> JSONResponse:
        with session_factory() as session:
            job = JobRepository(session).get(job_id)
            if job is None:
                raise ApiError(
                    404,
                    "job_not_found",
                    f"Không tìm thấy job với mã {job_id}",
                )
            return JSONResponse(status_code=200, content=_build_job_response(job))


def create_app(
    settings: Settings | None = None,
    *,
    blob_store: BlobStore | None = None,
    job_queue: JobQueue | None = None,
) -> FastAPI:
    """Tạo ứng dụng FastAPI; cho phép tiêm `BlobStore` và `JobQueue` giả khi kiểm thử."""
    resolved_settings = settings or get_settings()
    engine = make_engine(resolved_settings.database_url)
    session_factory = make_session_factory(engine)
    resolved_blob_store = (
        blob_store if blob_store is not None else build_blob_store(resolved_settings)
    )
    owned_arq_queue: ArqJobQueue | None = None
    if job_queue is None:
        owned_arq_queue = ArqJobQueue(resolved_settings.redis_url)
        resolved_queue: JobQueue = owned_arq_queue
    else:
        resolved_queue = job_queue

    @asynccontextmanager
    async def lifespan(_app: FastAPI) -> AsyncIterator[None]:
        yield
        if owned_arq_queue is not None:
            await owned_arq_queue.close()
        engine.dispose()

    app = FastAPI(title="vidsum", version=__version__, lifespan=lifespan)
    register_error_handlers(app)

    @app.get("/health")
    def health() -> dict[str, str]:
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        return {"status": "ok", "version": __version__}

    _register_video_routes(
        app,
        session_factory=session_factory,
        blob_store=resolved_blob_store,
        settings=resolved_settings,
    )
    _register_job_routes(
        app,
        session_factory=session_factory,
        queue=resolved_queue,
        settings=resolved_settings,
    )

    return app
