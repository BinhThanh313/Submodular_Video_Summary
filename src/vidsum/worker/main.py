"""Worker xử lý job tóm tắt video bất đồng bộ (US-13).

Chạy: `arq vidsum.worker.main.WorkerSettings`.
"""

from __future__ import annotations

import asyncio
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
from vidsum.storage.blob import BlobStore, build_blob_store
from vidsum.storage.db import make_engine, make_session_factory
from vidsum.storage.models import JobStatus, SummaryFrame
from vidsum.storage.repositories import JobRepository, VideoRepository

logger = logging.getLogger(__name__)


def _mark_job_failed(session_factory: sessionmaker[Session], job_id: uuid.UUID, error: str) -> None:
    with session_factory() as session:
        job = JobRepository(session).get(job_id)
        if job is not None:
            JobRepository(session).mark_failed(job, error)
            session.commit()


@dataclass(frozen=True)
class _PipelineTask:
    video_storage_uri: str
    video_filename: str
    k: int
    query: str | None
    lam: float


@dataclass(frozen=True)
class _PipelineResult:
    objective_value: float
    runtime_ms: int
    frames: tuple[SummaryFrame, ...]
    n_frames: int | None
    duration_s: float | None


def _execute_pipeline(
    task: _PipelineTask,
    *,
    blob_store: BlobStore,
    settings: Settings,
) -> _PipelineResult:
    started = time.perf_counter()
    safe_name = Path(task.video_filename).name or "video.mp4"
    blob_key = blob_store.key_from_uri(task.video_storage_uri)
    job_settings = settings.model_copy(update={"query_weight": task.lam})

    with tempfile.TemporaryDirectory(prefix="vidsum_job_") as tmpdir:
        local_path = Path(tmpdir) / safe_name
        blob_store.download_file(blob_key, local_path)
        summary = summarize_video(
            str(local_path), k=task.k, query=task.query, settings=job_settings
        )

    runtime_ms = max(0, int((time.perf_counter() - started) * 1000))
    objective_value = float(sum(summary.selection.gains))
    frames = tuple(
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
    )
    return _PipelineResult(
        objective_value=objective_value,
        runtime_ms=runtime_ms,
        frames=frames,
        n_frames=summary.n_frames,
        duration_s=summary.duration_s,
    )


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
        video_info = (video.storage_uri, video.filename) if video is not None else None
        jobs.mark_running(job)
        session.commit()

    try:
        if video_info is None:
            raise ValueError("Không tìm thấy bản ghi video cho job")
        task = _PipelineTask(
            video_storage_uri=video_info[0],
            video_filename=video_info[1],
            k=job_k,
            query=job_query,
            lam=job_lam,
        )
        result = _execute_pipeline(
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
            video = VideoRepository(session).get(job.video_id)
            if video is not None and result.n_frames is not None:
                VideoRepository(session).set_stats(
                    video,
                    n_frames=result.n_frames,
                    duration_s=result.duration_s,
                    fps_sampled=settings.sample_fps,
                )
            jobs.complete(
                job,
                objective_value=result.objective_value,
                runtime_ms=result.runtime_ms,
                frames=result.frames,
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
        # Pipeline nặng CPU: chạy ở luồng riêng để vòng lặp arq còn gửi heartbeat.
        await asyncio.to_thread(
            run_summarize_job,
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
