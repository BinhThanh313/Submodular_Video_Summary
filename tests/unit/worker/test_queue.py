"""ArqJobQueue: kết nối Redis lười, đẩy đúng tên tác vụ và chuỗi UUID (ranh giới mạng được thay)."""

from __future__ import annotations

import asyncio
import uuid
from unittest.mock import AsyncMock, patch

from vidsum.worker.queue import SUMMARIZE_JOB_NAME, ArqJobQueue


def test_enqueue_opens_pool_once_and_sends_job_name_with_string_id() -> None:
    pool = AsyncMock()
    job_id = uuid.uuid4()

    async def scenario() -> None:
        queue = ArqJobQueue("redis://example:6379/0")
        with patch("vidsum.worker.queue.create_pool", AsyncMock(return_value=pool)) as create:
            await queue.enqueue(job_id)
            await queue.enqueue(job_id)
            assert create.await_count == 1
        await queue.close()

    asyncio.run(scenario())

    pool.enqueue_job.assert_awaited_with(SUMMARIZE_JOB_NAME, str(job_id))
    assert pool.enqueue_job.await_count == 2
    pool.aclose.assert_awaited_once()


def test_close_without_enqueue_is_noop() -> None:
    asyncio.run(ArqJobQueue("redis://example:6379/0").close())
