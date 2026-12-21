"""Ghép FrameSampler và FeatureExtractor để trích đặc trưng video theo batch (US-02)."""

from __future__ import annotations

from math import isfinite
from pathlib import Path

import numpy as np

from vidsum.domain import FloatArray, Frame, Image, VideoFrames
from vidsum.features._l2 import normalize_l2_rows
from vidsum.features.base import FeatureExtractor
from vidsum.video.base import FrameSampler

DEFAULT_BATCH_SIZE = 32


class ExtractorFeaturizer:
    """Trích đặc trưng từng batch khung hình từ `FrameSampler` bằng `FeatureExtractor`.

    Chỉ giữ tối đa `batch_size` ảnh RGB trong RAM tại một thời điểm; ngay sau khi mã hóa
    xong một batch thành vector đặc trưng `(B, D)`, tham chiếu tới ảnh của batch đó được
    giải phóng. Mỗi dòng đặc trưng đầu ra đều được chuẩn hóa L2 (`||v_i||_2 == 1`).

    Trường hợp biên video 0 khung (sampler rỗng): trả về `VideoFrames` rỗng với
    `frames=()` và `features` shape `(0, 0)` kiểu `float64`, không gọi `extractor`.
    """

    def __init__(
        self,
        sampler: FrameSampler,
        extractor: FeatureExtractor,
        *,
        batch_size: int = DEFAULT_BATCH_SIZE,
    ) -> None:
        """Khởi tạo bộ trích đặc trưng video với kích thước batch dương."""
        if not extractor.name or not extractor.name.strip():
            raise ValueError("extractor.name không được rỗng; hãy đặt định danh mô hình hợp lệ")
        if not isfinite(sampler.fps) or sampler.fps <= 0.0:
            raise ValueError(
                f"sampler.fps phải là số dương hữu hạn (khung/giây); nhận {sampler.fps!r}"
            )
        if isinstance(batch_size, bool) or batch_size <= 0:
            raise ValueError(f"batch_size phải là số nguyên dương (>= 1); nhận {batch_size!r}")
        self._sampler = sampler
        self._extractor = extractor
        self._batch_size = batch_size
        self.model_name: str = extractor.name
        self.fps: float = float(sampler.fps)

    def featurize(self, path: Path) -> VideoFrames:
        """Lấy mẫu và trích đặc trưng L2 shape `(N, D)` cho video tại `path`.

        Đầu ra có `source == str(path)` và `frames` khớp đúng `index`, `timestamp` (giây)
        do `sampler` sinh ra. Nếu `sampler` không sinh khung nào, trả về `VideoFrames`
        rỗng (`len == 0`, `features.shape == (0, 0)`).
        """
        source = str(path)
        video_path = Path(path)
        frames: list[Frame] = []
        feature_batches: list[FloatArray] = []
        image_batch: list[Image] = []
        expected_dim: int | None = None

        for sampled in self._sampler.sample(video_path):
            frames.append(sampled.frame)
            image_batch.append(sampled.image)
            del sampled
            if len(image_batch) == self._batch_size:
                current_batch = image_batch
                image_batch = []
                encoded = self._encode_batch(current_batch, expected_dim)
                del current_batch
                expected_dim = int(encoded.shape[1])
                feature_batches.append(encoded)

        if image_batch:
            tail_batch = image_batch
            image_batch = []
            encoded = self._encode_batch(tail_batch, expected_dim)
            del tail_batch
            feature_batches.append(encoded)

        if not frames:
            empty_features: FloatArray = np.empty((0, 0), dtype=np.float64)
            return VideoFrames(source=source, frames=(), features=empty_features)

        features: FloatArray = (
            feature_batches[0] if len(feature_batches) == 1 else np.vstack(feature_batches)
        )
        return VideoFrames(source=source, frames=tuple(frames), features=features)

    def _encode_batch(
        self,
        images: list[Image],
        expected_dim: int | None,
    ) -> FloatArray:
        raw = self._extractor.encode_images(images)
        normalized = normalize_l2_rows(raw)
        if normalized.shape[0] != len(images):
            raise ValueError(
                f"FeatureExtractor trả về {normalized.shape[0]} dòng cho batch {len(images)} ảnh"
            )
        if expected_dim is not None and normalized.shape[1] != expected_dim:
            raise ValueError(
                f"Chiều đặc trưng không nhất quán giữa các batch: "
                f"{normalized.shape[1]} != {expected_dim}"
            )
        return normalized
