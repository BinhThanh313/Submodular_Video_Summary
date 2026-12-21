"""Interface bộ trích đặc trưng.

Cài đặt cụ thể (CLIP, SigLIP) import torch bên trong module riêng.
"""

from __future__ import annotations

from collections.abc import Sequence
from typing import Protocol

import numpy as np
from numpy.typing import NDArray

from vidsum.domain import FloatArray

Image = NDArray[np.uint8]  # H×W×3, RGB


class FeatureExtractor(Protocol):
    name: str

    def encode_images(self, images: Sequence[Image]) -> FloatArray:
        """Trả về ma trận (N, D) đã chuẩn hóa L2."""
        ...

    def encode_text(self, text: str) -> FloatArray:
        """Trả về vector (D,) trong cùng không gian với ảnh."""
        ...
