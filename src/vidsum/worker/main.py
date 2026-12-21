"""Chạy: `arq vidsum.worker.main.WorkerSettings`."""

from __future__ import annotations

from typing import Any, ClassVar

from arq.connections import RedisSettings

from vidsum.settings import get_settings


async def summarize_job(ctx: dict[str, Any], job_id: str) -> None:
    """TODO (ngày 8): JobRepository.mark_running -> pipeline -> JobRepository.complete.

    Lỗi bất kỳ phải được bắt và ghi bằng JobRepository.mark_failed, không để job treo ở RUNNING.
    """
    raise NotImplementedError(f"pipeline chưa được cài (job {job_id})")


class WorkerSettings:
    functions: ClassVar[list[Any]] = [summarize_job]
    redis_settings = RedisSettings.from_dsn(get_settings().redis_url)
    max_jobs = 2  # trích đặc trưng tốn RAM/GPU, không chạy quá nhiều job song song
    job_timeout = 60 * 60
