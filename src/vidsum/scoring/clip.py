"""Điểm liên quan của từng khung với truy vấn chữ."""

import numpy as np

from vidsum.domain import FloatArray, VideoFrames
from vidsum.features.base import FeatureExtractor


class ClipRelevance:
    """Tính độ liên quan trong cùng không gian CLIP với ảnh đã mã hóa."""

    def __init__(self, extractor: FeatureExtractor) -> None:
        self._extractor = extractor

    def __call__(self, video: VideoFrames, query: str | None) -> FloatArray:
        """Trả (N,) cosine cắt về [0, 1] từ ảnh (N, D) và chữ (D,) chuẩn hóa L2."""
        if video.features is None or not query:
            raise ValueError("Hãy cung cấp đặc trưng ảnh và truy vấn không rỗng")
        direction = self._extractor.encode_text(query)
        scores: FloatArray = np.clip(video.features @ direction, 0.0, 1.0)
        return scores
