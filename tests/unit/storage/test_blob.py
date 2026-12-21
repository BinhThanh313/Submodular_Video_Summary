from __future__ import annotations

import io
from pathlib import Path

import pytest
from pydantic import SecretStr

from vidsum.settings import Settings
from vidsum.storage.blob import LocalBlobStore, S3BlobStore, build_blob_store, video_blob_key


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


def test_build_blob_store_uses_local_disk_without_s3_keys(tmp_path: Path) -> None:
    settings = Settings(cache_dir=tmp_path / "cache" / "features", s3_access_key=None)

    store = build_blob_store(settings)

    assert isinstance(store, LocalBlobStore)
    uri = store.put_bytes("a.bin", b"x")
    assert (tmp_path / "cache" / "blobs").exists()
    assert store.get_bytes("a.bin") == b"x"
    assert uri


def test_build_blob_store_uses_s3_when_keys_present(tmp_path: Path) -> None:
    settings = Settings(
        cache_dir=tmp_path / "cache" / "features",
        s3_access_key="key",
        s3_secret_key=SecretStr("secret"),
    )

    assert isinstance(build_blob_store(settings), S3BlobStore)


class _FakeS3Client:
    """Thay boto3 client (ranh giới mạng): ghi lại lời gọi và trả nội dung đã lưu."""

    def __init__(self) -> None:
        self.objects: dict[str, bytes] = {}

    def put_object(self, *, Bucket: str, Key: str, Body: bytes, **_extra: object) -> None:  # noqa: N803
        self.objects[f"{Bucket}/{Key}"] = Body

    def upload_file(self, filename: str, bucket: str, key: str) -> None:
        self.objects[f"{bucket}/{key}"] = Path(filename).read_bytes()

    def get_object(self, *, Bucket: str, Key: str) -> dict[str, io.BytesIO]:  # noqa: N803
        return {"Body": io.BytesIO(self.objects[f"{Bucket}/{Key}"])}

    def download_file(self, bucket: str, key: str, filename: str) -> None:
        Path(filename).write_bytes(self.objects[f"{bucket}/{key}"])


def test_s3_blob_roundtrip_with_fake_client(tmp_path: Path) -> None:
    store = S3BlobStore(_FakeS3Client(), "bucket")  # type: ignore[arg-type]  # client giả
    source = tmp_path / "in.bin"
    source.write_bytes(b"video")

    uri_bytes = store.put_bytes("a/b.bin", b"data", content_type="application/octet-stream")
    uri_file = store.put_file("a/c.bin", source)
    store.download_file("a/c.bin", tmp_path / "sub" / "out.bin")

    assert uri_bytes == "s3://bucket/a/b.bin"
    assert uri_file == "s3://bucket/a/c.bin"
    assert store.get_bytes("a/b.bin") == b"data"
    assert (tmp_path / "sub" / "out.bin").read_bytes() == b"video"


def test_s3_blob_rejects_path_traversal() -> None:
    store = S3BlobStore(_FakeS3Client(), "bucket")  # type: ignore[arg-type]  # client giả

    with pytest.raises(ValueError, match="key"):
        store.put_bytes("../escape", b"x")


@pytest.mark.parametrize(
    "key",
    ["clip.mp4", "videos/nested/cam_01.mp4", "legacy/my video clip.avi"],
)
def test_local_blob_key_from_uri_roundtrip(tmp_path: Path, key: str) -> None:
    store = LocalBlobStore(tmp_path / "blobs")
    source = tmp_path / "source.bin"
    source.write_bytes(b"payload")

    uri_bytes = store.put_bytes(key, b"data")
    uri_file = store.put_file(key, source)

    assert store.key_from_uri(uri_bytes) == key
    assert store.key_from_uri(uri_file) == key


def test_local_blob_key_from_uri_handles_relative_root(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.chdir(tmp_path)
    store = LocalBlobStore(Path("relative_blobs"))
    uri = store.put_bytes("legacy/sample.avi", b"data")

    assert store.key_from_uri(uri) == "legacy/sample.avi"


@pytest.mark.parametrize(
    "bad_uri",
    [
        "s3://bucket/videos/a.mp4",
        "file://evil/share/a.mp4",
        "file://",
        "file:///tmp/a.mp4?token=1",
        "file:///tmp/a.mp4#frag",
    ],
)
def test_local_blob_key_from_uri_rejects_invalid_uri(tmp_path: Path, bad_uri: str) -> None:
    store = LocalBlobStore(tmp_path / "blobs")

    with pytest.raises(ValueError, match="URI"):
        store.key_from_uri(bad_uri)


def test_local_blob_key_from_uri_rejects_root_and_outside_paths(tmp_path: Path) -> None:
    root = tmp_path / "blobs"
    store = LocalBlobStore(root)
    outside = tmp_path / "outside.mp4"
    outside.write_bytes(b"x")
    traversal_uri = f"{root.resolve().as_uri()}/../outside.mp4"

    with pytest.raises(ValueError, match="thư mục gốc"):
        store.key_from_uri(root.resolve().as_uri())
    with pytest.raises(ValueError, match="ngoài thư mục gốc"):
        store.key_from_uri(outside.resolve().as_uri())
    with pytest.raises(ValueError, match="ngoài thư mục gốc"):
        store.key_from_uri(traversal_uri)


def test_local_blob_key_from_uri_rejects_query_or_fragment_on_valid_path(tmp_path: Path) -> None:
    store = LocalBlobStore(tmp_path / "blobs")
    uri = store.put_bytes("videos/a.mp4", b"data")

    with pytest.raises(ValueError, match="query/fragment"):
        store.key_from_uri(f"{uri}?x=1")
    with pytest.raises(ValueError, match="query/fragment"):
        store.key_from_uri(f"{uri}#part")


@pytest.mark.parametrize("key", ["clip.mp4", "videos/nested/cam_01.mp4", "legacy/my video.avi"])
def test_s3_blob_key_from_uri_roundtrip(tmp_path: Path, key: str) -> None:
    store = S3BlobStore(_FakeS3Client(), "bucket")  # type: ignore[arg-type]  # client giả
    source = tmp_path / "source.bin"
    source.write_bytes(b"video")

    uri_bytes = store.put_bytes(key, b"data")
    uri_file = store.put_file(key, source)

    assert store.key_from_uri(uri_bytes) == key
    assert store.key_from_uri(uri_file) == key


@pytest.mark.parametrize(
    "bad_uri",
    [
        "file:///tmp/a.mp4",
        "s3://other/a.mp4",
        "s3://bucket/",
        "s3://bucket//etc/passwd",
        "s3://bucket/../escape",
        "s3://bucket/a/../../escape",
    ],
)
def test_s3_blob_key_from_uri_rejects_invalid_uri(bad_uri: str) -> None:
    store = S3BlobStore(_FakeS3Client(), "bucket")  # type: ignore[arg-type]  # client giả

    with pytest.raises(ValueError, match=r"(URI|key)"):
        store.key_from_uri(bad_uri)
