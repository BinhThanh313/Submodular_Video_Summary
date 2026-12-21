"""Cấu hình hạ tầng, đọc từ biến môi trường `VIDSUM_*` hoặc file `.env`.

Giá trị mặc định khớp với docker-compose.yml khi chạy API/worker trên máy (ngoài container).
"""

from __future__ import annotations

from functools import lru_cache

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="VIDSUM_", env_file=".env", extra="ignore")

    database_url: str = "postgresql+psycopg://vidsum:vidsum@localhost:5432/vidsum"
    redis_url: str = "redis://localhost:6379/0"

    s3_endpoint_url: str | None = "http://localhost:9000"  # None = AWS S3 thật
    # Không có giá trị mặc định cho secret: bắt buộc đọc từ môi trường / .env (xem .env.example).
    s3_access_key: str | None = None
    s3_secret_key: SecretStr | None = None
    s3_bucket: str = "vidsum"

    max_upload_mb: int = 2048


@lru_cache
def get_settings() -> Settings:
    return Settings()
