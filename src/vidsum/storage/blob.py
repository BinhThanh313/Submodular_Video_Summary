"""Lưu file lớn (video, khung hình, đặc trưng .npy) ngoài database.

S3BlobStore chạy với MinIO (docker compose) hoặc AWS S3; LocalBlobStore cho test và dev nhanh.
"""

from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING, Protocol

import boto3

if TYPE_CHECKING:
    from mypy_boto3_s3 import S3Client

    from vidsum.settings import Settings


class BlobStore(Protocol):
    def put_bytes(self, key: str, data: bytes, content_type: str | None = None) -> str:
        """Lưu và trả về URI."""
        ...

    def put_file(self, key: str, path: Path) -> str: ...

    def get_bytes(self, key: str) -> bytes: ...

    def download_file(self, key: str, dest: Path) -> None: ...


def _check_key(key: str) -> str:
    if not key or key.startswith("/") or ".." in Path(key).parts:
        raise ValueError(f"key không hợp lệ: {key!r}")
    return key


class LocalBlobStore:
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
        return self.put_bytes(key, path.read_bytes())

    def get_bytes(self, key: str) -> bytes:
        return self._path(key).read_bytes()

    def download_file(self, key: str, dest: Path) -> None:
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(self.get_bytes(key))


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
