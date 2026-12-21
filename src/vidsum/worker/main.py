"""Worker xử lý job tóm tắt video bất đồng bộ (US-13).

Chạy: `arq vidsum.worker.main.WorkerSettings`.
"""

from __future__ import annotations

import logging
import tempfile
import time
import uuid
from dataclasses import dataclass
from pathlib import Path
from typing import Any, ClassVar

from arq.connections import RedisSettings
from sqlalchemy.orm import Session, sessionmaker

from vidsum.pipeline import summarize_video
from vidsum.settings import Settings, get_settings
from vidsum.storage.blob import BlobStore, LocalBlobStore, S3BlobStore, video_blob_key
from vidsum.storage.db import make_engine, make_session_factory
from vidsum.storage.models import JobStatus, SummaryFrame
from vidsum.storage.repositories import JobRepository, VideoRepository

logger = logging.getLogger(__name__)


def build_blob_store(settings: Settings) -> BlobStore:
    """Tạo `BlobStore` theo cấu hình: S3/MinIO nếu đủ khóa, ngược lại dùng đĩa cục bộ."""
    if settings.s3_access_key is not None and settings.s3_secret_key is not None:
        return S3BlobStore.from_settings(settings)
    return LocalBlobStore(settings.cache_dir.parent / "blobs")


def _mark_job_failed(session_factory: sessionmaker[Session], job_id: uuid.UUID, error: str) -> None:
    with session_factory() as session:
        job = JobRepository(session).get(job_id)
        if job is not None:
            JobRepository(session).mark_failed(job, error)
            session.commit()


@dataclass(frozen=True)
class _PipelineTask:
    video_sha256: str
    video_filename: str
    k: int
    query: str | None
    lam: float


def _execute_pipeline(
    task: _PipelineTask,
    *,
    blob_store: BlobStore,
    settings: Settings,
) -> tuple[float, int, list[SummaryFrame]]:
    started = time.perf_counter()
    safe_name = Path(task.video_filename).name or "video.mp4"
    suffix = Path(safe_name).suffix or ".mp4"
    blob_key = video_blob_key(task.video_sha256, suffix)
    job_settings = settings.model_copy(update={"query_weight": task.lam})

    with tempfile.TemporaryDirectory(prefix="vidsum_job_") as tmpdir:
        local_path = Path(tmpdir) / safe_name
        blob_store.download_file(blob_key, local_path)
        summary = summarize_video(
            str(local_path), k=task.k, query=task.query, settings=job_settings
        )

    runtime_ms = max(0, int((time.perf_counter() - started) * 1000))
    objective_value = float(sum(summary.selection.gains))
    frames = [
        SummaryFrame(
            rank=rank,
            frame_index=frame.index,
            timestamp_s=frame.timestamp,
            gain=float(gain),
            gain_breakdown={},
        )
        for rank, (frame, gain) in enumerate(
            zip(summary.frames, summary.selection.gains, strict=True)
        )
    ]
    return objective_value, runtime_ms, frames


def run_summarize_job(
    job_id: uuid.UUID,
    *,
    session_factory: sessionmaker[Session],
    blob_store: BlobStore,
    settings: Settings,
) -> None:
    """Thực thi trọn vòng đời job: `queued → running → done` (hoặc `failed` khi có lỗi).

    Idempotent: nếu job đã ở trạng thái `done` hoặc không tồn tại thì bỏ qua.
    """
    with session_factory() as session:
        jobs = JobRepository(session)
        job = jobs.get(job_id)
        if job is None:
            logger.warning("Không tìm thấy job %s; bỏ qua", job_id)
            return
        if job.status is JobStatus.DONE:
            logger.info("Job %s đã hoàn tất trước đó; bỏ qua để đảm bảo idempotent", job_id)
            return
        video = VideoRepository(session).get(job.video_id)
        job_k, job_query, job_lam = job.k, job.query, job.lam
        video_info = (video.sha256, video.filename) if video is not None else None
        jobs.mark_running(job)
        session.commit()

    try:
        if video_info is None:
            raise ValueError("Không tìm thấy bản ghi video cho job")
        task = _PipelineTask(
            video_sha256=video_info[0],
            video_filename=video_info[1],
            k=job_k,
            query=job_query,
            lam=job_lam,
        )
        objective_value, runtime_ms, frames = _execute_pipeline(
            task,
            blob_store=blob_store,
            settings=settings,
        )
        with session_factory() as session:
            jobs = JobRepository(session)
            job = jobs.get(job_id)
            if job is None:
                logger.warning("Job %s bị xóa trong lúc xử lý; bỏ qua ghi kết quả", job_id)
                return
            jobs.complete(
                job,
                objective_value=objective_value,
                runtime_ms=runtime_ms,
                frames=frames,
            )
            session.commit()
    except Exception as exc:
        logger.exception("Job %s thất bại", job_id)
        message = str(exc) or type(exc).__name__
        _mark_job_failed(session_factory, job_id, message)


async def summarize_job(ctx: dict[str, Any], job_id: str) -> None:
    """Task arq nhận `job_id` dạng chuỗi UUID, lấy phụ thuộc từ `ctx` và chạy pipeline."""
    parsed_id = uuid.UUID(job_id)
    settings: Settings = ctx.get("settings") or get_settings()
    session_factory: sessionmaker[Session] | None = ctx.get("session_factory")
    created_engine = None
    if session_factory is None:
        created_engine = make_engine(settings.database_url)
        session_factory = make_session_factory(created_engine)
    blob_store: BlobStore = ctx.get("blob_store") or build_blob_store(settings)
    try:
        run_summarize_job(
            parsed_id,
            session_factory=session_factory,
            blob_store=blob_store,
            settings=settings,
        )
    finally:
        if created_engine is not None:
            created_engine.dispose()


async def on_startup(ctx: dict[str, Any]) -> None:
    """Khởi tạo cấu hình, engine DB và `BlobStore` dùng chung cho worker arq."""
    settings = get_settings()
    engine = make_engine(settings.database_url)
    ctx["settings"] = settings
    ctx["engine"] = engine
    ctx["session_factory"] = make_session_factory(engine)
    ctx["blob_store"] = build_blob_store(settings)


async def on_shutdown(ctx: dict[str, Any]) -> None:
    """Giải phóng kết nối database khi worker dừng."""
    engine = ctx.get("engine")
    if engine is not None:
        engine.dispose()


class WorkerSettings:
    functions: ClassVar[list[Any]] = [summarize_job]
    on_startup = on_startup
    on_shutdown = on_shutdown
    redis_settings = RedisSettings.from_dsn(get_settings().redis_url)
    max_jobs = 2  # trích đặc trưng tốn RAM/GPU, không chạy quá nhiều job song song
    job_timeout = 60 * 60
