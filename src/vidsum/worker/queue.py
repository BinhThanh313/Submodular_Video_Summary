"""Abstraction hàng đợi job tóm tắt để tiêm vào API (US-13)."""

from __future__ import annotations

import uuid
from typing import Protocol

from arq.connections import ArqRedis, RedisSettings, create_pool

SUMMARIZE_JOB_NAME = "summarize_job"


class JobQueue(Protocol):
    """Hàng đợi đẩy `job_id` cho worker xử lý bất đồng bộ."""

    async def enqueue(self, job_id: uuid.UUID) -> None:
        """Đưa `job_id` vào hàng đợi đúng một lần."""
        ...


class ArqJobQueue:
    """Cài đặt `JobQueue` dùng arq + Redis, khởi tạo kết nối lười ở lần đẩy đầu tiên."""

    def __init__(self, redis_url: str) -> None:
        self._redis_url = redis_url
        self._pool: ArqRedis | None = None

    async def _ensure_pool(self) -> ArqRedis:
        if self._pool is None:
            self._pool = await create_pool(RedisSettings.from_dsn(self._redis_url))
        return self._pool

    async def enqueue(self, job_id: uuid.UUID) -> None:
        """Đẩy tác vụ `summarize_job` kèm chuỗi UUID của job vào Redis."""
        pool = await self._ensure_pool()
        await pool.enqueue_job(SUMMARIZE_JOB_NAME, str(job_id))

    async def close(self) -> None:
        """Đóng pool Redis nếu đã mở."""
        if self._pool is not None:
            await self._pool.aclose()
            self._pool = None
