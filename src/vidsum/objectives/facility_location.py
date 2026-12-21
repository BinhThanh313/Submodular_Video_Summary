"""Facility location: F(S) = (1/N) · Σ_{j∈V} max_{i∈S} sim(i, j)."""

from __future__ import annotations

from collections.abc import Iterable

import numpy as np

from vidsum.domain import FloatArray
from vidsum.objectives.base import SetFunction


class FacilityLocation(SetFunction[FloatArray]):
    """State là vector `cover[j] = max_{i∈S} sim(i, j)` (bằng 0 khi S rỗng)."""

    def __init__(self, similarity: FloatArray) -> None:
        sim = np.asarray(similarity, dtype=np.float64)
        if sim.ndim != 2 or sim.shape[0] != sim.shape[1]:
            raise ValueError("similarity phải là ma trận vuông N×N")
        if sim.size and (np.min(sim) < 0.0 or np.max(sim) > 1.0):
            # Điều kiện để F chuẩn hóa + đơn điệu: sim không âm. Cắt trước khi đưa vào.
            raise ValueError("similarity phải nằm trong [0, 1]; hãy cắt cosine trước")
        self._sim = sim

    @property
    def n(self) -> int:
        return int(self._sim.shape[0])

    def value(self, subset: Iterable[int]) -> float:
        idx = list(subset)
        if not idx or self.n == 0:
            return 0.0
        return float(self._sim[idx].max(axis=0).mean())

    def initial_state(self) -> FloatArray:
        return np.zeros(self.n, dtype=np.float64)

    def gain(self, state: FloatArray, x: int) -> float:
        return float(np.maximum(self._sim[x] - state, 0.0).sum() / self.n)

    def add(self, state: FloatArray, x: int) -> FloatArray:
        new_state: FloatArray = np.maximum(state, self._sim[x])
        return new_state
