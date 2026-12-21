"""Mô hình dữ liệu (SQLAlchemy 2). Đổi schema => tạo migration Alembic mới, không sửa migration cũ.

Kiểu cột dùng loại trung lập (Uuid, JSON->JSONB trên Postgres) để test unit chạy được trên SQLite.
"""

from __future__ import annotations

import enum
import uuid
from datetime import datetime
from typing import Any

from sqlalchemy import (
    JSON,
    DateTime,
    Enum,
    Float,
    ForeignKey,
    Integer,
    String,
    Text,
    Uuid,
    func,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship

JsonType = JSON().with_variant(JSONB(), "postgresql")


class Base(DeclarativeBase):
    pass


class JobStatus(enum.StrEnum):
    QUEUED = "queued"
    RUNNING = "running"
    DONE = "done"
    FAILED = "failed"


def _now_column() -> Mapped[datetime]:
    return mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)


class ApiKey(Base):
    __tablename__ = "api_keys"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(100))
    key_hash: Mapped[str] = mapped_column(String(64), unique=True)  # sha256, không lưu key gốc
    created_at: Mapped[datetime] = _now_column()


class Video(Base):
    __tablename__ = "videos"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    api_key_id: Mapped[int | None] = mapped_column(ForeignKey("api_keys.id"))
    filename: Mapped[str] = mapped_column(String(255))
    storage_uri: Mapped[str] = mapped_column(String(1024))
    sha256: Mapped[str] = mapped_column(String(64), index=True)
    duration_s: Mapped[float | None] = mapped_column(Float)
    fps_sampled: Mapped[float | None] = mapped_column(Float)
    n_frames: Mapped[int | None] = mapped_column(Integer)
    created_at: Mapped[datetime] = _now_column()

    jobs: Mapped[list[Job]] = relationship(back_populates="video")


class Job(Base):
    __tablename__ = "jobs"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    video_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("videos.id"), index=True)
    k: Mapped[int] = mapped_column(Integer)
    query: Mapped[str | None] = mapped_column(Text)
    lam: Mapped[float] = mapped_column(Float, default=0.0)
    method: Mapped[str] = mapped_column(String(50), default="submodular")
    config: Mapped[dict[str, Any]] = mapped_column(JsonType, default=dict)
    status: Mapped[JobStatus] = mapped_column(
        Enum(JobStatus, name="job_status", values_callable=lambda e: [m.value for m in e]),
        default=JobStatus.QUEUED,
        index=True,
    )
    progress: Mapped[float] = mapped_column(Float, default=0.0)  # 0..1
    error: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime] = _now_column()
    started_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    finished_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))

    video: Mapped[Video] = relationship(back_populates="jobs")
    summary: Mapped[Summary | None] = relationship(back_populates="job", uselist=False)


class Summary(Base):
    __tablename__ = "summaries"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    job_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("jobs.id"), unique=True)
    objective_value: Mapped[float] = mapped_column(Float)
    runtime_ms: Mapped[int] = mapped_column(Integer)
    created_at: Mapped[datetime] = _now_column()

    job: Mapped[Job] = relationship(back_populates="summary")
    frames: Mapped[list[SummaryFrame]] = relationship(
        back_populates="summary", order_by="SummaryFrame.rank", cascade="all, delete-orphan"
    )


class SummaryFrame(Base):
    __tablename__ = "summary_frames"

    summary_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("summaries.id"), primary_key=True)
    rank: Mapped[int] = mapped_column(Integer, primary_key=True)  # thứ tự Greedy chọn
    frame_index: Mapped[int] = mapped_column(Integer)
    timestamp_s: Mapped[float] = mapped_column(Float)
    thumbnail_uri: Mapped[str | None] = mapped_column(String(1024))
    gain: Mapped[float] = mapped_column(Float)
    gain_breakdown: Mapped[dict[str, float]] = mapped_column(JsonType, default=dict)
    represents_count: Mapped[int | None] = mapped_column(Integer)

    summary: Mapped[Summary] = relationship(back_populates="frames")


class FeatureCache(Base):
    """Đặc trưng đã trích, khóa theo nội dung video + model: chạy lại với K/query khác rất nhanh."""

    __tablename__ = "feature_cache"

    video_sha256: Mapped[str] = mapped_column(String(64), primary_key=True)
    model_name: Mapped[str] = mapped_column(String(100), primary_key=True)
    fps_sampled: Mapped[float] = mapped_column(Float, primary_key=True)
    storage_uri: Mapped[str] = mapped_column(String(1024))
    n_frames: Mapped[int] = mapped_column(Integer)
    dim: Mapped[int] = mapped_column(Integer)
    created_at: Mapped[datetime] = _now_column()
