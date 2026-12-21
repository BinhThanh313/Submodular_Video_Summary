from __future__ import annotations

import numpy as np

from vidsum.domain import FloatArray


def cosine_similarity_01(features: FloatArray) -> FloatArray:
    """Cosine giữa các hàng của `features`, cắt về [0, 1].

    Cosine của CLIP có thể âm; cắt về [0, 1] là điều kiện để facility location
    chuẩn hóa và đơn điệu (README mục 4.3).
    """
    x = np.asarray(features, dtype=np.float64)
    if x.ndim != 2:
        raise ValueError("features phải có shape (N, D)")
    norms = np.linalg.norm(x, axis=1, keepdims=True)
    x = x / np.where(norms == 0.0, 1.0, norms)
    return np.clip(x @ x.T, 0.0, 1.0)
