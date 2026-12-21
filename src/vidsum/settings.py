"""Cấu hình pipeline và hạ tầng, đọc từ biến môi trường `VIDSUM_*` hoặc file `.env`.

Giá trị mặc định khớp với docker-compose.yml khi chạy API/worker trên máy (ngoài container).
"""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path

from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class PipelineSettings(BaseSettings):
    """Cấu hình cho mỗi lần tóm tắt cục bộ, độc lập với kết nối hạ tầng."""

    model_config = SettingsConfigDict(env_prefix="VIDSUM_", env_file=".env", extra="ignore")

    sample_fps: float = Field(default=1.0, gt=0, allow_inf_nan=False)
    query_weight: float = Field(default=0.3, ge=0, le=1, allow_inf_nan=False)
    cache_dir: Path = Path("data/cache/features")
    feature_backend: str = "clip"
    # Trọng số OpenAI dùng QuickGELU, khác GELU của cấu hình ViT-B-32 mặc định.
    model_name: str = "ViT-B-32-quickgelu"
    pretrained: str = "openai"


class Settings(PipelineSettings):
    """Cấu hình đầy đủ cho API và worker."""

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
