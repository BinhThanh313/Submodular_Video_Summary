from __future__ import annotations

from pathlib import Path

import pytest

from vidsum.storage.blob import LocalBlobStore, video_blob_key


def test_local_blob_roundtrip(tmp_path: Path) -> None:
    store = LocalBlobStore(tmp_path / "blobs")
    uri = store.put_bytes("videos/abc/frame_0001.jpg", b"\xff\xd8data")
    assert uri.startswith("file://")
    assert store.get_bytes("videos/abc/frame_0001.jpg") == b"\xff\xd8data"

    dest = tmp_path / "out" / "f.jpg"
    store.download_file("videos/abc/frame_0001.jpg", dest)
    assert dest.read_bytes() == b"\xff\xd8data"


def test_local_blob_put_file_streams_content(tmp_path: Path) -> None:
    store = LocalBlobStore(tmp_path / "blobs")
    source = tmp_path / "source.mp4"
    payload = b"video-chunk-" * 1024
    source.write_bytes(payload)

    uri = store.put_file(video_blob_key("a" * 64, ".MP4"), source)
    assert uri.startswith("file://")

    dest = tmp_path / "downloaded.mp4"
    store.download_file(f"videos/{'a' * 64}.mp4", dest)
    assert dest.read_bytes() == payload


def test_video_blob_key_returns_normalized_safe_key() -> None:
    digest = "0123456789abcdef" * 4
    assert video_blob_key(digest, ".MP4") == f"videos/{digest}.mp4"


@pytest.mark.parametrize(
    ("sha256", "suffix"),
    [
        ("not-a-hash", ".mp4"),
        ("A" * 64, ".mp4"),
        ("a" * 63, ".mp4"),
        ("a" * 64, ""),
        ("a" * 64, "mp4"),
        ("a" * 64, "/../evil.mp4"),
        ("a" * 64, ".mp4/../../x"),
        ("a" * 64, ".mp4\\x"),
    ],
)
def test_video_blob_key_rejects_invalid_digest_or_suffix(sha256: str, suffix: str) -> None:
    with pytest.raises(ValueError, match=r"(sha256|đuôi file)"):
        video_blob_key(sha256, suffix)


@pytest.mark.parametrize("bad_key", ["", "/etc/passwd", "../escape.txt", "a/../../b"])
def test_local_blob_rejects_path_traversal(tmp_path: Path, bad_key: str) -> None:
    store = LocalBlobStore(tmp_path)
    with pytest.raises(ValueError, match="key"):
        store.put_bytes(bad_key, b"x")
