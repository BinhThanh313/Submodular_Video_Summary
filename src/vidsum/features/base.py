"""Interface bộ trích đặc trưng.

Cài đặt cụ thể (CLIP, SigLIP) import torch bên trong module riêng.
"""

from __future__ import annotations

from collections.abc import Sequence
from pathlib import Path
from typing import Protocol

from vidsum.domain import FloatArray, Image, VideoFrames


class FeatureExtractor(Protocol):
    name: str

    def encode_images(self, images: Sequence[Image]) -> FloatArray:
        """Trả về ma trận (N, D) đã chuẩn hóa L2."""
        ...

    def encode_text(self, text: str) -> FloatArray:
        """Trả về vector (D,) trong cùng không gian với ảnh."""
        ...


class FrameFeaturizer(Protocol):
    """Biến một file video thành `VideoFrames` đã có đặc trưng (US-02).

    Bản gốc ghép `FrameSampler` + `FeatureExtractor`; `CachedFeaturizer` là Decorator cùng
    interface, thêm cache theo (hash video, model_name, fps).
    """

    model_name: str
    fps: float

    def featurize(self, path: Path) -> VideoFrames:
        """Trả về `VideoFrames` có `features` shape (N, D) chuẩn hóa L2; `source` là `str(path)`."""
        ...
