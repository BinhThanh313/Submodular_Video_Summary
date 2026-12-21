"""Thước đo: F1 (giao thức chuẩn), độ trùng lặp, tỉ lệ sự kiện bắt được, thời gian chạy.

Mọi metric phải nằm NGOÀI hàm mục tiêu (bài học từ nghiên cứu gốc).
"""

from benchmarks.metrics.redundancy import (
    RedundancyComparison,
    RedundancyResult,
    compare_redundancy_with_uniform,
    compute_redundancy,
)

__all__ = [
    "RedundancyComparison",
    "RedundancyResult",
    "compare_redundancy_with_uniform",
    "compute_redundancy",
]
