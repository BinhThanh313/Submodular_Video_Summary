"""Kiểm thử API US-13: POST /v1/summarize và GET /v1/jobs/{job_id}."""

from __future__ import annotations

import uuid
from dataclasses import dataclass
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select

from vidsum.api.main import create_app
from vidsum.settings import Settings
from vidsum.storage.blob import LocalBlobStore
from vidsum.storage.db import make_engine, make_session_factory
from vidsum.storage.models import Base, Job, SummaryFrame
from vidsum.storage.repositories import JobRepository


class _FakeJobQueue:
    def __init__(self) -> None:
        self.enqueued: list[uuid.UUID] = []

    async def enqueue(self, job_id: uuid.UUID) -> None:
        self.enqueued.append(job_id)


@dataclass
class _JobEnv:
    client: TestClient
    queue: _FakeJobQueue
    db_url: str
    video_id: str


@pytest.fixture
def env(tmp_path: Path) -> _JobEnv:
    db_url = f"sqlite:///{tmp_path / 'jobs.db'}"
    engine = make_engine(db_url)
    Base.metadata.create_all(engine)
    engine.dispose()

    queue = _FakeJobQueue()
    settings = Settings(
        database_url=db_url,
        cache_dir=tmp_path / "cache",
        query_weight=0.35,
    )
    app = create_app(settings, blob_store=LocalBlobStore(tmp_path / "blobs"), job_queue=queue)
    client = TestClient(app)
    upload = client.post("/v1/videos", files={"file": ("cam.mp4", b"video-bytes", "video/mp4")})
    assert upload.status_code == 201
    return _JobEnv(client=client, queue=queue, db_url=db_url, video_id=upload.json()["video_id"])


def _assert_error_envelope(response_json: dict[str, object], expected_code: str) -> None:
    error = response_json["error"]
    assert isinstance(error, dict)
    assert error["code"] == expected_code
    assert isinstance(error["message"], str)
    assert error["message"]


def _count_jobs(db_url: str) -> int:
    engine = make_engine(db_url)
    try:
        with make_session_factory(engine)() as session:
            return len(session.scalars(select(Job)).all())
    finally:
        engine.dispose()


def test_create_summarize_job_enqueues_once_and_uses_default_lam(env: _JobEnv) -> None:
    response = env.client.post(
        "/v1/summarize",
        json={"video_id": env.video_id, "k": 5, "query": "xe tải"},
    )

    assert response.status_code == 202
    body = response.json()
    job_id = uuid.UUID(body["job_id"])
    assert body["status"] == "queued"
    assert env.queue.enqueued == [job_id]

    detail = env.client.get(f"/v1/jobs/{job_id}")
    assert detail.status_code == 200
    job_body = detail.json()
    assert job_body["status"] == "queued"
    assert job_body["progress"] == 0.0
    assert job_body["lam"] == pytest.approx(0.35)
    assert "frames" not in job_body


def test_create_summarize_job_with_explicit_lam_overrides_settings(env: _JobEnv) -> None:
    response = env.client.post(
        "/v1/summarize",
        json={"video_id": env.video_id, "k": 3, "lam": 0.8},
    )

    assert response.status_code == 202
    detail = env.client.get(f"/v1/jobs/{response.json()['job_id']}")
    assert detail.status_code == 200
    assert detail.json()["lam"] == pytest.approx(0.8)


def test_create_summarize_job_unknown_video_returns_404_without_creating_job(env: _JobEnv) -> None:
    response = env.client.post(
        "/v1/summarize",
        json={"video_id": str(uuid.uuid4()), "k": 5},
    )

    assert response.status_code == 404
    _assert_error_envelope(response.json(), "video_not_found")
    assert env.queue.enqueued == []
    assert _count_jobs(env.db_url) == 0


@pytest.mark.parametrize(
    "payload_override",
    [
        {"k": 0},
        {"k": -2},
        {"lam": -0.1},
        {"lam": 1.1},
    ],
)
def test_create_summarize_job_invalid_params_return_422(
    env: _JobEnv, payload_override: dict[str, object]
) -> None:
    payload: dict[str, object] = {"video_id": env.video_id, "k": 5, **payload_override}

    response = env.client.post("/v1/summarize", json=payload)

    assert response.status_code == 422
    _assert_error_envelope(response.json(), "validation_error")
    assert env.queue.enqueued == []
    assert _count_jobs(env.db_url) == 0


def test_get_job_reflects_running_done_and_failed_states(env: _JobEnv) -> None:
    created = env.client.post("/v1/summarize", json={"video_id": env.video_id, "k": 2})
    job_id = uuid.UUID(created.json()["job_id"])

    engine = make_engine(env.db_url)
    try:
        session_factory = make_session_factory(engine)
        with session_factory() as session:
            jobs = JobRepository(session)
            job = jobs.get(job_id)
            assert job is not None
            jobs.mark_running(job)
            jobs.set_progress(job, 0.5)
            session.commit()

        running = env.client.get(f"/v1/jobs/{job_id}")
        assert running.status_code == 200
        assert running.json()["status"] == "running"
        assert running.json()["progress"] == pytest.approx(0.5)
        assert "frames" not in running.json()

        with session_factory() as session:
            jobs = JobRepository(session)
            job = jobs.get(job_id)
            assert job is not None
            jobs.complete(
                job,
                objective_value=0.95,
                runtime_ms=420,
                frames=[
                    SummaryFrame(
                        rank=1, frame_index=20, timestamp_s=10.0, gain=0.35, gain_breakdown={}
                    ),
                    SummaryFrame(
                        rank=0, frame_index=5, timestamp_s=2.5, gain=0.6, gain_breakdown={}
                    ),
                ],
            )
            session.commit()

        done = env.client.get(f"/v1/jobs/{job_id}")
        assert done.status_code == 200
        done_body = done.json()
        assert done_body["status"] == "done"
        assert done_body["objective_value"] == pytest.approx(0.95)
        assert done_body["runtime_ms"] == 420
        assert done_body["frames"] == [
            {"rank": 0, "frame_index": 5, "timestamp_s": 2.5, "gain": 0.6},
            {"rank": 1, "frame_index": 20, "timestamp_s": 10.0, "gain": 0.35},
        ]

        failed_created = env.client.post("/v1/summarize", json={"video_id": env.video_id, "k": 2})
        failed_id = uuid.UUID(failed_created.json()["job_id"])
        with session_factory() as session:
            jobs = JobRepository(session)
            failed_job = jobs.get(failed_id)
            assert failed_job is not None
            jobs.mark_failed(failed_job, "lỗi giải mã video")
            session.commit()

        failed = env.client.get(f"/v1/jobs/{failed_id}")
        assert failed.status_code == 200
        assert failed.json()["status"] == "failed"
        assert failed.json()["error"] == "lỗi giải mã video"
        assert "frames" not in failed.json()
    finally:
        engine.dispose()


def test_get_job_unknown_id_returns_404(env: _JobEnv) -> None:
    response = env.client.get(f"/v1/jobs/{uuid.uuid4()}")

    assert response.status_code == 404
    _assert_error_envelope(response.json(), "job_not_found")
