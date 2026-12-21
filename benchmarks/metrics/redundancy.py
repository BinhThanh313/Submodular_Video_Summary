"""Metric độ trùng lặp giữa các khung được chọn (US-03).

Cảnh báo đánh giá (AGENTS.md mục 7): đo cosine lớn nhất trên **cùng đặc trưng CLIP** mà
`FacilityLocation` đang tối ưu KHÔNG phải bằng chứng độc lập — kết quả submodular thắng
uniform trên cùng không gian là điều hiển nhiên. Chế độ mặc định (không truyền
`eval_features`) chỉ dùng để **kiểm tra nhanh nội bộ**, không dùng để kết luận cho US-03.
Để đánh giá độc lập, truyền `eval_features` từ không gian khác (ví dụ SigLIP, histogram
màu hoặc đặc trưng SSIM).
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass

import numpy as np

from vidsum.domain import FloatArray, VideoFrames
from vidsum.selectors import FrameSelector, UniformSelector


@dataclass(frozen=True)
class RedundancyResult:
    """Độ trùng lặp theo cặp trên tập khung được chọn."""

    max_cosine: float
    mean_cosine: float
    n_pairs: int


@dataclass(frozen=True)
class RedundancyComparison:
    """So sánh độ trùng lặp của một bộ chọn với baseline `uniform` trên cùng video, cùng K.

    `is_independent_space` là `True` khi đo trên `eval_features` riêng biệt; `False` nghĩa
    là chỉ kiểm tra nhanh trên cùng đặc trưng dùng để chọn khung.
    """

    method: str
    k: int
    candidate: RedundancyResult
    uniform: RedundancyResult
    is_independent_space: bool = False

    @property
    def delta_max_cosine(self) -> float:
        """Hiệu `candidate.max_cosine - uniform.max_cosine` (âm nghĩa là ít trùng hơn)."""
        return self.candidate.max_cosine - self.uniform.max_cosine


def _validate_indices(indices: Sequence[int], n_frames: int) -> list[int]:
    validated: list[int] = []
    seen: set[int] = set()
    for raw_index in indices:
        if isinstance(raw_index, bool) or not isinstance(raw_index, int | np.integer):
            raise ValueError(f"Chỉ số khung phải là số nguyên; nhận {raw_index!r}")
        idx = int(raw_index)
        if idx < 0 or idx >= n_frames:
            raise ValueError(f"Chỉ số khung {idx} nằm ngoài phạm vi [0, {n_frames})")
        if idx in seen:
            raise ValueError(f"Tập chỉ số chứa phần tử trùng lặp: {idx}")
        seen.add(idx)
        validated.append(idx)
    return validated


def compute_redundancy(features: FloatArray, indices: Sequence[int]) -> RedundancyResult:
    """Tính độ tương đồng cosine lớn nhất và trung bình giữa các cặp khung được chọn.

    `features` có shape `(N, D)` hữu hạn; các dòng tại `indices` phải có chuẩn L2 dương.
    Trả về 0.0 và `n_pairs=0` khi chọn ít hơn 2 khung.
    """
    arr = np.asarray(features, dtype=np.float64)
    if arr.ndim != 2:
        raise ValueError(f"features phải là mảng 2D shape (N, D); nhận shape {arr.shape}")
    if not np.all(np.isfinite(arr)):
        raise ValueError("features phải chỉ chứa giá trị hữu hạn (không NaN/Inf)")

    selected_indices = _validate_indices(indices, arr.shape[0])
    if len(selected_indices) < 2:
        return RedundancyResult(max_cosine=0.0, mean_cosine=0.0, n_pairs=0)

    subset = arr[selected_indices]
    norms = np.linalg.norm(subset, axis=1, keepdims=True)
    if np.any(norms <= 0.0):
        raise ValueError("Các vector đặc trưng được chọn phải có chuẩn L2 lớn hơn 0")
    normalized = subset / norms
    cosine_matrix = normalized @ normalized.T
    upper_i, upper_j = np.triu_indices(len(selected_indices), k=1)
    pair_cosines = np.clip(cosine_matrix[upper_i, upper_j], -1.0, 1.0)
    return RedundancyResult(
        max_cosine=float(np.max(pair_cosines)),
        mean_cosine=float(np.mean(pair_cosines)),
        n_pairs=int(pair_cosines.size),
    )


def compare_redundancy_with_uniform(
    video: VideoFrames,
    selector: FrameSelector,
    *,
    k: int,
    query: str | None = None,
    eval_features: FloatArray | None = None,
) -> RedundancyComparison:
    """So sánh `selector` và `UniformSelector` trên cùng video, cùng `k`.

    Nếu truyền `eval_features` (không gian độc lập với không gian chọn, shape `(N, D_eval)`),
    hàm đo trên `eval_features` và đặt `is_independent_space=True`. Nếu bỏ trống, hàm đo
    trên `video.features` (chỉ là kiểm tra nhanh nội bộ, không dùng làm kết luận US-03).
    """
    if video.features is None:
        raise ValueError("video.features không được None; hãy trích đặc trưng trước khi đo")

    if eval_features is not None:
        eval_arr = np.asarray(eval_features, dtype=np.float64)
        if eval_arr.ndim != 2:
            raise ValueError(
                f"eval_features phải là mảng 2D shape (N, D_eval); nhận shape {eval_arr.shape}"
            )
        if eval_arr.shape[0] != len(video):
            raise ValueError(
                f"eval_features phải có số dòng bằng số khung video ({len(video)}); "
                f"nhận {eval_arr.shape[0]}"
            )
        metric_features: FloatArray = eval_arr
        is_independent = True
    else:
        metric_features = video.features
        is_independent = False

    candidate_selection = selector.select(video, k=k, query=query)
    uniform_selection = UniformSelector().select(video, k=k)
    return RedundancyComparison(
        method=candidate_selection.method,
        k=k,
        candidate=compute_redundancy(metric_features, candidate_selection.indices),
        uniform=compute_redundancy(metric_features, uniform_selection.indices),
        is_independent_space=is_independent,
    )
