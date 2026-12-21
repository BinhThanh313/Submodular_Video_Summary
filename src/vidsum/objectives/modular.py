"""Hàm modular: F(S) = Σ_{i∈S} r(i), với r(i) >= 0 (độ liên quan / chất lượng)."""

from __future__ import annotations

from collections.abc import Iterable

import numpy as np

from vidsum.domain import FloatArray
from vidsum.objectives.base import SetFunction


class Modular(SetFunction[None]):
    """Điểm số r cố định trước khi tối ưu; không có state."""

    def __init__(self, scores: FloatArray) -> None:
        r = np.asarray(scores, dtype=np.float64)
        if r.ndim != 1:
            raise ValueError("scores phải là vector 1 chiều")
        if r.size and np.min(r) < 0.0:
            raise ValueError("scores phải không âm để F đơn điệu")
        self._scores = r

    @property
    def n(self) -> int:
        return int(self._scores.shape[0])

    def value(self, subset: Iterable[int]) -> float:
        idx = list(set(subset))
        return float(self._scores[idx].sum()) if idx else 0.0

    def initial_state(self) -> None:
        return None

    def gain(self, state: None, x: int) -> float:
        return float(self._scores[x])

    def add(self, state: None, x: int) -> None:
        return None
