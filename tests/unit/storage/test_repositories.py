from __future__ import annotations

from collections.abc import Iterator
from typing import Any

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from vidsum.storage.models import Base, FeatureCache, JobStatus, SummaryFrame
from vidsum.storage.repositories import (
    FeatureCacheRepository,
    JobRepository,
    JobSpec,
    VideoRepository,
)


@pytest.fixture
def session() -> Iterator[Session]:
    # SQLite trong bộ nhớ: đủ để kiểm tra logic repository. Postgres thật được CI kiểm qua alembic.
    engine = create_engine("sqlite://", poolclass=StaticPool)
    Base.metadata.create_all(engine)
    with Session(engine) as s:
        yield s


def test_video_roundtrip_and_lookup_by_hash(session: Session) -> None:
    videos = VideoRepository(session)
    v = videos.add(filename="cam.mp4", storage_uri="s3://b/cam.mp4", sha256="a" * 64)
    session.commit()

    assert videos.get(v.id) is not None
    found = videos.find_by_sha256("a" * 64)
    assert found is not None
    assert found.id == v.id
    assert videos.find_by_sha256("b" * 64) is None


def test_job_lifecycle_queued_running_done(session: Session) -> None:
    video = VideoRepository(session).add(filename="x.mp4", storage_uri="u", sha256="c" * 64)
    jobs = JobRepository(session)
    job = jobs.create(video.id, JobSpec(k=3, query="xe tải", lam=0.3))
    assert job.status is JobStatus.QUEUED

    jobs.mark_running(job)
    jobs.set_progress(job, 1.7)  # bị kẹp về [0, 1]
    assert job.progress == 1.0
    assert job.started_at is not None

    frames = [
        SummaryFrame(rank=r, frame_index=i, timestamp_s=float(i), gain=0.5, gain_breakdown={})
        for r, i in enumerate([10, 3, 42])
    ]
    jobs.complete(job, objective_value=0.9, runtime_ms=1234, frames=frames)
    session.commit()

    loaded = jobs.get(job.id)
    assert loaded is not None
    assert loaded.status is JobStatus.DONE
    assert loaded.summary is not None
    assert [f.frame_index for f in loaded.summary.frames] == [10, 3, 42]


def test_job_failure_records_error(session: Session) -> None:
    video = VideoRepository(session).add(filename="x.mp4", storage_uri="u", sha256="d" * 64)
    jobs = JobRepository(session)
    job = jobs.create(video.id, JobSpec(k=5))
    jobs.mark_failed(job, "ffmpeg lỗi")
    session.commit()
    assert job.status is JobStatus.FAILED
    assert job.error == "ffmpeg lỗi"
    assert job.finished_at is not None


@pytest.mark.parametrize(
    ("kwargs", "field"), [({"k": 0}, "k"), ({"k": -3}, "k"), ({"k": 5, "lam": 1.5}, "lam")]
)
def test_job_spec_rejects_invalid_input(kwargs: dict[str, float], field: str) -> None:
    with pytest.raises(ValueError, match=field):
        JobSpec(**kwargs)  # type: ignore[arg-type]  # kwargs động trong parametrize


def test_feature_cache_put_is_idempotent(session: Session) -> None:
    repo = FeatureCacheRepository(session)
    key = ("f" * 64, "clip-ViT-B-32", 1.0)
    repo.put(
        FeatureCache(
            video_sha256=key[0],
            model_name=key[1],
            fps_sampled=key[2],
            storage_uri="s3://b/old.npy",
            n_frames=100,
            dim=512,
        )
    )
    repo.put(
        FeatureCache(
            video_sha256=key[0],
            model_name=key[1],
            fps_sampled=key[2],
            storage_uri="s3://b/new.npy",
            n_frames=100,
            dim=512,
        )
    )
    session.commit()
    entry = repo.get(*key)
    assert entry is not None
    assert entry.storage_uri == "s3://b/new.npy"
    assert repo.get(key[0], "siglip", 1.0) is None


def test_video_set_stats_updates_metadata(session: Session) -> None:
    videos = VideoRepository(session)
    video = videos.add(filename="cam.mp4", storage_uri="s3://b/cam.mp4", sha256="e" * 64)
    session.commit()

    videos.set_stats(video, n_frames=120, duration_s=59.5, fps_sampled=2.0)
    session.commit()

    loaded = videos.get(video.id)
    assert loaded is not None
    assert loaded.n_frames == 120
    assert loaded.duration_s == pytest.approx(59.5)
    assert loaded.fps_sampled == pytest.approx(2.0)


@pytest.mark.parametrize(
    ("kwargs", "field"),
    [
        ({"n_frames": -1, "duration_s": 1.0}, "n_frames"),
        ({"n_frames": 3, "duration_s": -0.5}, "duration_s"),
        ({"n_frames": 3, "duration_s": float("nan")}, "duration_s"),
        ({"n_frames": 3, "duration_s": 1.0, "fps_sampled": 0.0}, "fps_sampled"),
        ({"n_frames": 3, "duration_s": 1.0, "fps_sampled": -1.0}, "fps_sampled"),
    ],
)
def test_video_set_stats_rejects_invalid_values(
    session: Session, kwargs: dict[str, Any], field: str
) -> None:
    videos = VideoRepository(session)
    video = videos.add(filename="cam.mp4", storage_uri="s3://b/cam.mp4", sha256="1" * 64)

    with pytest.raises(ValueError, match=field):
        videos.set_stats(video, **kwargs)
