"""Kiểm thử API US-12: POST /v1/videos và GET /v1/videos/{video_id}."""

from __future__ import annotations

import hashlib
import uuid
from dataclasses import dataclass
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from vidsum.api.main import create_app
from vidsum.settings import Settings
from vidsum.storage.blob import LocalBlobStore
from vidsum.storage.db import make_engine, make_session_factory
from vidsum.storage.models import Base
from vidsum.storage.repositories import VideoRepository


class _FakeJobQueue:
    def __init__(self) -> None:
        self.enqueued: list[uuid.UUID] = []

    async def enqueue(self, job_id: uuid.UUID) -> None:
        self.enqueued.append(job_id)


@dataclass
class _VideoEnv:
    client: TestClient
    blob_root: Path
    db_url: str


@pytest.fixture
def env(tmp_path: Path) -> _VideoEnv:
    db_path = tmp_path / "videos.db"
    db_url = f"sqlite:///{db_path}"
    blob_root = tmp_path / "blobs"
    engine = make_engine(db_url)
    Base.metadata.create_all(engine)
    engine.dispose()

    settings = Settings(
        database_url=db_url,
        cache_dir=tmp_path / "cache",
        max_upload_mb=1,
    )
    app = create_app(
        settings,
        blob_store=LocalBlobStore(blob_root),
        job_queue=_FakeJobQueue(),
    )
    return _VideoEnv(client=TestClient(app), blob_root=blob_root, db_url=db_url)


def _assert_error_envelope(response_json: dict[str, object], expected_code: str) -> None:
    error = response_json["error"]
    assert isinstance(error, dict)
    assert error["code"] == expected_code
    assert isinstance(error["message"], str)
    assert error["message"]


def test_upload_video_stores_blob_and_sha256(env: _VideoEnv) -> None:
    payload = b"fake-mp4-video-content-001"
    expected_sha = hashlib.sha256(payload).hexdigest()

    response = env.client.post(
        "/v1/videos",
        files={"file": ("camera_01.mp4", payload, "video/mp4")},
    )

    assert response.status_code == 201
    video_id = uuid.UUID(response.json()["video_id"])
    blobs = list((env.blob_root / "videos").glob("*"))
    assert len(blobs) == 1
    assert blobs[0].name == f"{expected_sha}.mp4"
    assert blobs[0].read_bytes() == payload

    engine = make_engine(env.db_url)
    try:
        with make_session_factory(engine)() as session:
            stored = VideoRepository(session).get(video_id)
            assert stored is not None
            assert stored.sha256 == expected_sha
            assert stored.storage_uri.endswith(f"{expected_sha}.mp4")
            assert stored.filename == "camera_01.mp4"
    finally:
        engine.dispose()


def test_upload_duplicate_content_returns_200_and_reuses_blob(env: _VideoEnv) -> None:
    payload = b"identical-video-bytes"

    first = env.client.post(
        "/v1/videos",
        files={"file": ("first.mp4", payload, "video/mp4")},
    )
    second = env.client.post(
        "/v1/videos",
        files={"file": ("renamed_copy.mp4", payload, "video/mp4")},
    )

    assert first.status_code == 201
    assert second.status_code == 200
    assert second.json()["video_id"] == first.json()["video_id"]
    assert len(list((env.blob_root / "videos").glob("*"))) == 1


def test_upload_oversized_video_returns_413_without_leaving_blob(env: _VideoEnv) -> None:
    oversized = b"x" * (1024 * 1024 + 1)

    response = env.client.post(
        "/v1/videos",
        files={"file": ("huge.mp4", oversized, "video/mp4")},
    )

    assert response.status_code == 413
    _assert_error_envelope(response.json(), "video_too_large")
    assert list(env.blob_root.rglob("*")) == []


@pytest.mark.parametrize(
    ("filename", "mime"),
    [
        ("notes.txt", "text/plain"),
        ("photo.jpg", "image/jpeg"),
        ("clip.mp4", "text/plain"),
        ("no_extension", "video/mp4"),
    ],
)
def test_upload_unsupported_format_returns_415(env: _VideoEnv, filename: str, mime: str) -> None:
    response = env.client.post(
        "/v1/videos",
        files={"file": (filename, b"data", mime)},
    )

    assert response.status_code == 415
    _assert_error_envelope(response.json(), "unsupported_media_type")
    assert list(env.blob_root.rglob("*")) == []


def test_upload_empty_file_returns_422(env: _VideoEnv) -> None:
    response = env.client.post(
        "/v1/videos",
        files={"file": ("empty.mp4", b"", "video/mp4")},
    )

    assert response.status_code == 422
    _assert_error_envelope(response.json(), "empty_video")
    assert list(env.blob_root.rglob("*")) == []


@pytest.mark.parametrize("malicious_name", ["../../x.mp4", "..\\..\\evil.mp4", "/etc/x.mp4"])
def test_upload_sanitizes_path_traversal_filename(env: _VideoEnv, malicious_name: str) -> None:
    payload = f"video-for-{malicious_name}".encode()
    expected_sha = hashlib.sha256(payload).hexdigest()

    response = env.client.post(
        "/v1/videos",
        files={"file": (malicious_name, payload, "video/mp4")},
    )

    assert response.status_code == 201
    video_id = response.json()["video_id"]
    stored_blob = env.blob_root / "videos" / f"{expected_sha}.mp4"
    assert stored_blob.is_file()
    assert stored_blob.resolve().is_relative_to(env.blob_root.resolve())

    detail = env.client.get(f"/v1/videos/{video_id}")
    assert detail.status_code == 200
    assert "/" not in detail.json()["filename"]
    assert "\\" not in detail.json()["filename"]
    assert ".." not in detail.json()["filename"]


def test_get_video_returns_metadata_and_404_for_unknown_id(env: _VideoEnv) -> None:
    payload = b"sample-video-for-get"
    expected_sha = hashlib.sha256(payload).hexdigest()
    upload = env.client.post(
        "/v1/videos",
        files={"file": ("site.mp4", payload, "video/mp4")},
    )
    video_id = upload.json()["video_id"]

    found = env.client.get(f"/v1/videos/{video_id}")
    assert found.status_code == 200
    body = found.json()
    assert body["video_id"] == video_id
    assert body["filename"] == "site.mp4"
    assert body["sha256"] == expected_sha
    assert body["duration_s"] is None
    assert body["n_frames"] is None

    missing = env.client.get(f"/v1/videos/{uuid.uuid4()}")
    assert missing.status_code == 404
    _assert_error_envelope(missing.json(), "video_not_found")
