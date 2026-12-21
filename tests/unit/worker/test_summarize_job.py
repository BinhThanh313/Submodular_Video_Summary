"""Kiểm thử worker summarize_job (US-13) với SQLite, LocalBlobStore và extractor giả."""

from __future__ import annotations

import asyncio
import threading
import uuid
from dataclasses import dataclass
from pathlib import Path
from typing import Any
from unittest.mock import patch

import numpy as np
import pytest
from fastapi.testclient import TestClient

from vidsum.api.main import create_app
from vidsum.features import ClipExtractor
from vidsum.pipeline import summarize_video
from vidsum.settings import Settings
from vidsum.storage.blob import LocalBlobStore
from vidsum.storage.db import make_engine, make_session_factory
from vidsum.storage.models import Base
from vidsum.storage.repositories import VideoRepository
from vidsum.worker.main import summarize_job


class _FakeJobQueue:
    def __init__(self) -> None:
        self.enqueued: list[uuid.UUID] = []

    async def enqueue(self, job_id: uuid.UUID) -> None:
        self.enqueued.append(job_id)


@dataclass
class _WorkerEnv:
    client: TestClient
    settings: Settings
    blob_store: LocalBlobStore
    blob_root: Path
    db_url: str
    video_path: Path
    video_id: str


@pytest.fixture
def env(tmp_path: Path) -> _WorkerEnv:
    cv2 = pytest.importorskip("cv2")
    video_path = tmp_path / "synthetic.avi"
    writer = cv2.VideoWriter(str(video_path), cv2.VideoWriter_fourcc(*"FFV1"), 2, (32, 32))
    try:
        assert writer.isOpened()
        for channel in (2, 1, 0):
            frame = np.zeros((32, 32, 3), dtype=np.uint8)
            frame[:, :, channel] = 255
            writer.write(frame)
            writer.write(frame)
    finally:
        writer.release()

    db_url = f"sqlite:///{tmp_path / 'worker.db'}"
    engine = make_engine(db_url)
    Base.metadata.create_all(engine)
    engine.dispose()

    blob_root = tmp_path / "blobs"
    blob_store = LocalBlobStore(blob_root)
    settings = Settings(
        database_url=db_url,
        cache_dir=tmp_path / "cache",
        sample_fps=1.0,
        query_weight=0.3,
    )
    app = create_app(settings, blob_store=blob_store, job_queue=_FakeJobQueue())
    client = TestClient(app)

    upload = client.post(
        "/v1/videos",
        files={"file": ("synthetic.avi", video_path.read_bytes(), "video/x-msvideo")},
    )
    assert upload.status_code == 201
    return _WorkerEnv(
        client=client,
        settings=settings,
        blob_store=blob_store,
        blob_root=blob_root,
        db_url=db_url,
        video_path=video_path,
        video_id=upload.json()["video_id"],
    )


def _worker_ctx(env: _WorkerEnv) -> tuple[dict[str, Any], Any]:
    engine = make_engine(env.db_url)
    ctx: dict[str, Any] = {
        "settings": env.settings,
        "session_factory": make_session_factory(engine),
        "blob_store": env.blob_store,
    }
    return ctx, engine


def test_worker_completes_job_matching_direct_pipeline(env: _WorkerEnv) -> None:
    created = env.client.post(
        "/v1/summarize",
        json={"video_id": env.video_id, "k": 2, "query": "blue", "lam": 1.0},
    )
    job_id = created.json()["job_id"]
    ctx, engine = _worker_ctx(env)
    try:
        with (
            patch.object(ClipExtractor, "encode_images", return_value=np.eye(3)),
            patch.object(ClipExtractor, "encode_text", return_value=np.array([0.0, 0.2, 1.0])),
        ):
            direct = summarize_video(
                str(env.video_path),
                k=2,
                query="blue",
                settings=env.settings.model_copy(update={"query_weight": 1.0}),
            )
            asyncio.run(summarize_job(ctx, job_id))
            # Chạy lại lần hai trên job đã done phải idempotent.
            asyncio.run(summarize_job(ctx, job_id))
    finally:
        engine.dispose()

    response = env.client.get(f"/v1/jobs/{job_id}")
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "done"
    assert body["progress"] == 1.0
    assert body["runtime_ms"] >= 0
    assert body["objective_value"] == pytest.approx(sum(direct.selection.gains))
    assert [f["frame_index"] for f in body["frames"]] == list(direct.selection.indices)
    assert [f["timestamp_s"] for f in body["frames"]] == pytest.approx(
        [frame.timestamp for frame in direct.frames]
    )
    assert [f["gain"] for f in body["frames"]] == pytest.approx(list(direct.selection.gains))


def test_worker_reuses_feature_cache_across_two_jobs(env: _WorkerEnv) -> None:
    first_id = env.client.post("/v1/summarize", json={"video_id": env.video_id, "k": 2}).json()[
        "job_id"
    ]
    second_id = env.client.post("/v1/summarize", json={"video_id": env.video_id, "k": 10}).json()[
        "job_id"
    ]
    ctx, engine = _worker_ctx(env)
    try:
        with patch.object(ClipExtractor, "encode_images", return_value=np.eye(3)) as encode:
            asyncio.run(summarize_job(ctx, first_id))
            asyncio.run(summarize_job(ctx, second_id))
            encode.assert_called_once()
    finally:
        engine.dispose()

    first_body = env.client.get(f"/v1/jobs/{first_id}").json()
    second_body = env.client.get(f"/v1/jobs/{second_id}").json()
    assert len(first_body["frames"]) == 2
    assert len(second_body["frames"]) == 3  # k=10 > N=3 trả đủ 3 khung


def test_worker_marks_job_failed_on_pipeline_error(env: _WorkerEnv) -> None:
    job_id = env.client.post("/v1/summarize", json={"video_id": env.video_id, "k": 2}).json()[
        "job_id"
    ]
    ctx, engine = _worker_ctx(env)
    try:
        with patch.object(
            ClipExtractor, "encode_images", side_effect=RuntimeError("mô hình gặp lỗi")
        ):
            asyncio.run(summarize_job(ctx, job_id))
    finally:
        engine.dispose()

    body = env.client.get(f"/v1/jobs/{job_id}").json()
    assert body["status"] == "failed"
    assert "mô hình gặp lỗi" in body["error"]
    assert "frames" not in body


def test_worker_marks_job_failed_when_blob_missing(env: _WorkerEnv) -> None:
    for blob_file in (env.blob_root / "videos").glob("*"):
        blob_file.unlink()
    job_id = env.client.post("/v1/summarize", json={"video_id": env.video_id, "k": 2}).json()[
        "job_id"
    ]
    ctx, engine = _worker_ctx(env)
    try:
        asyncio.run(summarize_job(ctx, job_id))
    finally:
        engine.dispose()

    body = env.client.get(f"/v1/jobs/{job_id}").json()
    assert body["status"] == "failed"
    assert body["error"]


def test_worker_ignores_unknown_job_id(env: _WorkerEnv) -> None:
    ctx, engine = _worker_ctx(env)
    try:
        asyncio.run(summarize_job(ctx, str(uuid.uuid4())))
    finally:
        engine.dispose()


def test_summarize_job_runs_pipeline_off_the_event_loop_thread() -> None:
    """Pipeline nặng CPU phải chạy ở luồng khác để arq còn gửi heartbeat."""
    seen: dict[str, int] = {}

    def fake_run(*_args: Any, **_kwargs: Any) -> None:
        seen["worker_thread"] = threading.get_ident()

    async def scenario() -> int:
        with patch("vidsum.worker.main.run_summarize_job", fake_run):
            await summarize_job(
                {"session_factory": object(), "blob_store": object(), "settings": Settings()},
                str(uuid.uuid4()),
            )
        return threading.get_ident()

    loop_thread = asyncio.run(scenario())

    assert seen["worker_thread"] != loop_thread


def test_worker_downloads_video_using_storage_uri_with_non_default_key(env: _WorkerEnv) -> None:
    """Worker phải tải blob theo video.storage_uri, không tự suy ra từ sha256/suffix."""
    custom_key = "legacy/custom_clip.avi"
    custom_uri = env.blob_store.put_file(custom_key, env.video_path)

    ctx, engine = _worker_ctx(env)
    try:
        with ctx["session_factory"]() as session:
            custom_video = VideoRepository(session).add(
                filename="custom_clip.avi",
                storage_uri=custom_uri,
                sha256="b" * 64,
            )
            custom_video_id = str(custom_video.id)
            session.commit()

        created = env.client.post("/v1/summarize", json={"video_id": custom_video_id, "k": 2})
        assert created.status_code == 202
        job_id = created.json()["job_id"]

        with patch.object(ClipExtractor, "encode_images", return_value=np.eye(3)):
            asyncio.run(summarize_job(ctx, job_id))
    finally:
        engine.dispose()

    body = env.client.get(f"/v1/jobs/{job_id}").json()
    assert body["status"] == "done"
    assert len(body["frames"]) == 2


def test_worker_populates_video_stats_on_job_completion(env: _WorkerEnv) -> None:
    """Sau khi job done, GET /v1/videos/{id} trả n_frames, duration_s (khung cuối) và fps."""
    before = env.client.get(f"/v1/videos/{env.video_id}").json()
    assert before["n_frames"] is None
    assert before["duration_s"] is None
    assert before["fps_sampled"] is None

    created = env.client.post("/v1/summarize", json={"video_id": env.video_id, "k": 1})
    assert created.status_code == 202
    job_id = created.json()["job_id"]

    ctx, engine = _worker_ctx(env)
    try:
        with patch.object(ClipExtractor, "encode_images", return_value=np.eye(3)):
            asyncio.run(summarize_job(ctx, job_id))
    finally:
        engine.dispose()

    job_body = env.client.get(f"/v1/jobs/{job_id}").json()
    assert job_body["status"] == "done"
    assert len(job_body["frames"]) == 1

    after = env.client.get(f"/v1/videos/{env.video_id}").json()
    assert after["n_frames"] == 3
    assert after["duration_s"] == pytest.approx(2.0)
    assert after["fps_sampled"] == pytest.approx(1.0)
