"""Chuẩn hóa L2 cho vector và ma trận đặc trưng mà không sửa mảng đầu vào tại chỗ."""

from __future__ import annotations

import numpy as np

from vidsum.domain import FloatArray

_L2_EPS = 1e-12


def normalize_l2_rows(matrix: FloatArray) -> FloatArray:
    """Chuẩn hóa L2 từng hàng của ma trận (N, D) theo công thức v_i / ||v_i||_2.

    Không sửa mảng đầu vào tại chỗ; luôn trả về mảng float64 mới có shape (N, D).
    Khi N == 0, trả về bản sao rỗng cùng shape (0, D).
    Ném ValueError nếu mảng không phải 2 chiều, D == 0 (khi N > 0), chứa NaN/Inf,
    hoặc có hàng chuẩn L2 bằng 0.
    """
    arr = np.asarray(matrix, dtype=np.float64)
    if arr.ndim != 2:
        raise ValueError(f"Ma trận đặc trưng phải có shape 2 chiều (N, D); nhận shape {arr.shape}")
    if arr.shape[0] == 0:
        empty_copy: FloatArray = arr.copy()
        return empty_copy
    if arr.shape[1] == 0:
        raise ValueError("Chiều đặc trưng D phải > 0 khi có ít nhất 1 khung hình")
    if not np.all(np.isfinite(arr)):
        raise ValueError("Ma trận đặc trưng chứa NaN hoặc Inf; hãy kiểm tra đầu ra mô hình")
    norms = np.linalg.norm(arr, axis=1, keepdims=True)
    if np.any(norms <= _L2_EPS):
        raise ValueError(
            "Vector đặc trưng có chuẩn L2 bằng 0; không thể chuẩn hóa về vector đơn vị"
        )
    normalized: FloatArray = arr / norms
    return normalized


def normalize_l2_vector(vector: FloatArray) -> FloatArray:
    """Chuẩn hóa L2 một vector 1 chiều (D,) theo công thức v / ||v||_2.

    Không sửa mảng đầu vào tại chỗ; trả về mảng float64 mới có shape (D,).
    Ném ValueError nếu mảng không phải 1 chiều, rỗng, chứa NaN/Inf hoặc có chuẩn bằng 0.
    """
    arr = np.asarray(vector, dtype=np.float64)
    if arr.ndim != 1 or arr.shape[0] == 0:
        raise ValueError(
            f"Vector đặc trưng phải có shape 1 chiều (D,) với D > 0; nhận shape {arr.shape}"
        )
    if not np.all(np.isfinite(arr)):
        raise ValueError("Vector đặc trưng chứa NaN hoặc Inf; hãy kiểm tra đầu ra mô hình")
    norm = float(np.linalg.norm(arr))
    if norm <= _L2_EPS:
        raise ValueError(
            "Vector đặc trưng có chuẩn L2 bằng 0; không thể chuẩn hóa về vector đơn vị"
        )
    normalized: FloatArray = arr / norm
    return normalized
