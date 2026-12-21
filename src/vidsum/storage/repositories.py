"""Repository: che chi tiết SQL khỏi pipeline/API.

Repository KHÔNG commit; bên gọi (request handler, worker task) quyết định ranh giới transaction.
"""

from __future__ import annotations

import uuid
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from datetime import UTC, datetime
from math import isfinite
from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from vidsum.storage.models import FeatureCache, Job, JobStatus, Summary, SummaryFrame, Video


def _now() -> datetime:
    return datetime.now(UTC)


@dataclass(frozen=True)
class JobSpec:
    """Yêu cầu tóm tắt do người dùng gửi (value object). Hợp lệ ngay khi được tạo."""

    k: int
    query: str | None = None
    lam: float = 0.0
    method: str = "submodular"
    config: Mapping[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        if self.k <= 0:
            raise ValueError(f"k phải > 0, nhận {self.k}")
        if not 0.0 <= self.lam <= 1.0:
            raise ValueError(f"lam phải thuộc [0, 1], nhận {self.lam}")


class VideoRepository:
    def __init__(self, session: Session) -> None:
        self._s = session

    def add(
        self, *, filename: str, storage_uri: str, sha256: str, api_key_id: int | None = None
    ) -> Video:
        video = Video(
            filename=filename, storage_uri=storage_uri, sha256=sha256, api_key_id=api_key_id
        )
        self._s.add(video)
        self._s.flush()
        return video

    def get(self, video_id: uuid.UUID) -> Video | None:
        return self._s.get(Video, video_id)

    def find_by_sha256(self, sha256: str) -> Video | None:
        return self._s.scalars(select(Video).where(Video.sha256 == sha256).limit(1)).first()

    def set_stats(
        self,
        video: Video,
        *,
        n_frames: int,
        duration_s: float | None,
        fps_sampled: float | None = None,
    ) -> None:
        """Cập nhật số khung lấy mẫu, thời lượng và fps lấy mẫu của video (không commit)."""
        if n_frames < 0:
            raise ValueError(f"n_frames phải >= 0, nhận {n_frames}")
        if duration_s is not None and (not isfinite(duration_s) or duration_s < 0.0):
            raise ValueError(f"duration_s phải là số hữu hạn >= 0, nhận {duration_s!r}")
        if fps_sampled is not None and (not isfinite(fps_sampled) or fps_sampled <= 0.0):
            raise ValueError(f"fps_sampled phải là số hữu hạn > 0, nhận {fps_sampled!r}")
        video.n_frames = n_frames
        video.duration_s = duration_s
        if fps_sampled is not None:
            video.fps_sampled = fps_sampled


class JobRepository:
    def __init__(self, session: Session) -> None:
        self._s = session

    def create(self, video_id: uuid.UUID, spec: JobSpec) -> Job:
        job = Job(
            video_id=video_id,
            k=spec.k,
            query=spec.query,
            lam=spec.lam,
            method=spec.method,
            config=dict(spec.config),
            status=JobStatus.QUEUED,
            progress=0.0,
        )
        self._s.add(job)
        self._s.flush()
        return job

    def get(self, job_id: uuid.UUID) -> Job | None:
        return self._s.get(Job, job_id)

    def mark_running(self, job: Job) -> None:
        job.status = JobStatus.RUNNING
        job.started_at = _now()

    def set_progress(self, job: Job, progress: float) -> None:
        job.progress = min(max(progress, 0.0), 1.0)

    def mark_failed(self, job: Job, error: str) -> None:
        job.status = JobStatus.FAILED
        job.error = error
        job.finished_at = _now()

    def complete(
        self,
        job: Job,
        *,
        objective_value: float,
        runtime_ms: int,
        frames: Sequence[SummaryFrame],
    ) -> Summary:
        summary = Summary(
            job_id=job.id,
            objective_value=objective_value,
            runtime_ms=runtime_ms,
            frames=list(frames),
        )
        self._s.add(summary)
        job.status = JobStatus.DONE
        job.progress = 1.0
        job.finished_at = _now()
        self._s.flush()
        return summary


class FeatureCacheRepository:
    def __init__(self, session: Session) -> None:
        self._s = session

    def get(self, video_sha256: str, model_name: str, fps_sampled: float) -> FeatureCache | None:
        return self._s.get(FeatureCache, (video_sha256, model_name, fps_sampled))

    def put(self, entry: FeatureCache) -> FeatureCache:
        merged = self._s.merge(entry)
        self._s.flush()
        return merged
