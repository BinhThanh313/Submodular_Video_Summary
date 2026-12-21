"""Lưu file lớn (video, khung hình, đặc trưng .npy) ngoài database.

S3BlobStore chạy với MinIO (docker compose) hoặc AWS S3; LocalBlobStore cho test và dev nhanh.
"""

from __future__ import annotations

import re
import shutil
from pathlib import Path
from typing import TYPE_CHECKING, Protocol
from urllib.parse import urlparse
from urllib.request import url2pathname

import boto3

if TYPE_CHECKING:
    from mypy_boto3_s3 import S3Client

    from vidsum.settings import Settings

_SHA256_RE = re.compile(r"^[0-9a-f]{64}$")
_SAFE_SUFFIX_RE = re.compile(r"^\.[A-Za-z0-9]{1,10}$")


class BlobStore(Protocol):
    def put_bytes(self, key: str, data: bytes, content_type: str | None = None) -> str:
        """Lưu và trả về URI."""
        ...

    def put_file(self, key: str, path: Path) -> str: ...

    def get_bytes(self, key: str) -> bytes: ...

    def download_file(self, key: str, dest: Path) -> None: ...

    def key_from_uri(self, uri: str) -> str:
        """Tách khóa blob từ URI do chính store này tạo ra."""
        ...


def _check_key(key: str) -> str:
    if not key or key.startswith("/") or ".." in Path(key).parts:
        raise ValueError(f"key không hợp lệ: {key!r}")
    return key


def video_blob_key(sha256: str, suffix: str) -> str:
    """Tạo key lưu trữ an toàn dạng `videos/<sha256><suffix>` từ mã băm và đuôi file.

    Từ chối mã băm không phải 64 ký tự hex thường hoặc đuôi file chứa ký tự ngoài chữ/số
    để chặn path traversal.
    """
    if not _SHA256_RE.match(sha256):
        raise ValueError(f"sha256 phải là 64 ký tự hex chữ thường; nhận {sha256!r}")
    if not _SAFE_SUFFIX_RE.match(suffix):
        raise ValueError(
            f"đuôi file video không hợp lệ ({suffix!r}); chỉ chấp nhận dấu chấm kèm chữ và số"
        )
    return _check_key(f"videos/{sha256}{suffix.lower()}")


class LocalBlobStore:
    """Lưu blob trên hệ thống tệp cục bộ, sao chép file theo luồng để tránh nạp cả file vào RAM."""

    def __init__(self, root: Path) -> None:
        self._root = root
        self._root.mkdir(parents=True, exist_ok=True)

    def _path(self, key: str) -> Path:
        return self._root / _check_key(key)

    def put_bytes(self, key: str, data: bytes, content_type: str | None = None) -> str:
        path = self._path(key)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
        return path.resolve().as_uri()

    def put_file(self, key: str, path: Path) -> str:
        target = self._path(key)
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(path, target)
        return target.resolve().as_uri()

    def get_bytes(self, key: str) -> bytes:
        return self._path(key).read_bytes()

    def download_file(self, key: str, dest: Path) -> None:
        source = self._path(key)
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, dest)

    def key_from_uri(self, uri: str) -> str:
        """Tách khóa blob tương đối từ `file://` URI thuộc thư mục gốc của store."""
        parsed = urlparse(uri)
        if parsed.scheme != "file" or parsed.netloc not in ("", "localhost"):
            raise ValueError(
                f"URI không hợp lệ cho LocalBlobStore ({uri!r}); cần định dạng file:// cục bộ"
            )
        if not parsed.path or parsed.query or parsed.fragment:
            raise ValueError(
                f"URI cục bộ không hợp lệ ({uri!r}); thiếu đường dẫn hoặc chứa query/fragment"
            )
        target = Path(url2pathname(parsed.path)).resolve()
        root = self._root.resolve()
        try:
            relative = target.relative_to(root)
        except ValueError as exc:
            raise ValueError(f"URI {uri!r} nằm ngoài thư mục gốc của LocalBlobStore") from exc
        if not relative.parts:
            raise ValueError(f"URI {uri!r} trỏ tới thư mục gốc, không chứa khóa blob")
        return _check_key(relative.as_posix())


class S3BlobStore:
    def __init__(self, client: S3Client, bucket: str) -> None:
        self._client = client
        self._bucket = bucket

    @classmethod
    def from_settings(cls, settings: Settings) -> S3BlobStore:
        if settings.s3_access_key is None or settings.s3_secret_key is None:
            raise ValueError(
                "thiếu VIDSUM_S3_ACCESS_KEY / VIDSUM_S3_SECRET_KEY; copy .env.example thành .env"
            )
        client = boto3.client(
            "s3",
            endpoint_url=settings.s3_endpoint_url,
            aws_access_key_id=settings.s3_access_key,
            aws_secret_access_key=settings.s3_secret_key.get_secret_value(),
        )
        return cls(client, settings.s3_bucket)

    def _uri(self, key: str) -> str:
        return f"s3://{self._bucket}/{key}"

    def put_bytes(self, key: str, data: bytes, content_type: str | None = None) -> str:
        extra = {"ContentType": content_type} if content_type else {}
        self._client.put_object(Bucket=self._bucket, Key=_check_key(key), Body=data, **extra)  # type: ignore[arg-type]
        return self._uri(key)

    def put_file(self, key: str, path: Path) -> str:
        self._client.upload_file(str(path), self._bucket, _check_key(key))
        return self._uri(key)

    def get_bytes(self, key: str) -> bytes:
        obj = self._client.get_object(Bucket=self._bucket, Key=_check_key(key))
        return obj["Body"].read()

    def download_file(self, key: str, dest: Path) -> None:
        dest.parent.mkdir(parents=True, exist_ok=True)
        self._client.download_file(self._bucket, _check_key(key), str(dest))

    def key_from_uri(self, uri: str) -> str:
        """Tách khóa blob từ `s3://<bucket>/<key>` URI thuộc bucket của store."""
        prefix = f"s3://{self._bucket}/"
        if not uri.startswith(prefix):
            raise ValueError(f"URI không hợp lệ cho S3BlobStore ({uri!r}); cần tiền tố {prefix!r}")
        return _check_key(uri.removeprefix(prefix))


def build_blob_store(settings: Settings) -> BlobStore:
    """Tạo `BlobStore` theo cấu hình: S3/MinIO nếu đủ khóa, ngược lại dùng đĩa cục bộ."""
    if settings.s3_access_key is not None and settings.s3_secret_key is not None:
        return S3BlobStore.from_settings(settings)
    return LocalBlobStore(settings.cache_dir.parent / "blobs")
