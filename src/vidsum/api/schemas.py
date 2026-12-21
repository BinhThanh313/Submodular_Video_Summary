"""Schema request/response (Pydantic v2) cho API v1 (US-12, US-13)."""

from __future__ import annotations

import uuid
from datetime import datetime

from pydantic import BaseModel, Field


class ErrorDetail(BaseModel):
    code: str
    message: str


class ErrorResponse(BaseModel):
    error: ErrorDetail


class VideoUploadResponse(BaseModel):
    video_id: uuid.UUID


class VideoDetailResponse(BaseModel):
    video_id: uuid.UUID
    filename: str
    sha256: str
    duration_s: float | None
    fps_sampled: float | None
    n_frames: int | None
    created_at: datetime


class SummarizeRequest(BaseModel):
    video_id: uuid.UUID
    k: int = Field(gt=0)
    query: str | None = None
    lam: float | None = Field(default=None, ge=0.0, le=1.0, allow_inf_nan=False)
    method: str = Field(default="submodular", min_length=1, max_length=50)


class SummarizeResponse(BaseModel):
    job_id: uuid.UUID
    status: str


class SummaryFrameResponse(BaseModel):
    rank: int
    frame_index: int
    timestamp_s: float
    gain: float


class JobDetailResponse(BaseModel):
    job_id: uuid.UUID
    video_id: uuid.UUID
    status: str
    progress: float
    k: int
    query: str | None = None
    lam: float
    method: str
    created_at: datetime
    started_at: datetime | None = None
    finished_at: datetime | None = None
    error: str | None = None
    objective_value: float | None = None
    runtime_ms: int | None = None
    frames: list[SummaryFrameResponse] | None = None
