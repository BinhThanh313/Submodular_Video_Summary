"""Lazy Greedy (Minoux, 1978).

Do submodular, lợi ích biên của mỗi phần tử chỉ giảm khi S lớn lên, nên giá trị cũ
là cận trên. Chỉ cần tính lại phần tử đứng đầu hàng đợi cho đến khi nó vẫn đứng đầu.
"""

from __future__ import annotations

import heapq
from typing import Any

from vidsum.objectives.base import SetFunction
from vidsum.optimizers.base import GreedyBase

_EPS = 1e-12


class LazyGreedy(GreedyBase):
    def _prepare(self, f: SetFunction[Any], state: Any) -> None:
        self._heap: list[tuple[float, int]] = [(-self._gain(f, state, x), x) for x in range(f.n)]
        heapq.heapify(self._heap)

    def _pick(self, f: SetFunction[Any], state: Any, remaining: set[int]) -> tuple[int, float]:
        while True:
            _, x = heapq.heappop(self._heap)
            g = self._gain(f, state, x)
            if not self._heap or g >= -self._heap[0][0] - _EPS:
                return x, g
            heapq.heappush(self._heap, (-g, x))
