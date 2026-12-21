from __future__ import annotations

from typing import Any

from vidsum.objectives.base import SetFunction
from vidsum.optimizers.base import GreedyBase


class Greedy(GreedyBase):
    """Greedy chuẩn: duyệt mọi phần tử còn lại ở mỗi bước. Hòa thì lấy chỉ số nhỏ nhất."""

    def _pick(self, f: SetFunction[Any], state: Any, remaining: set[int]) -> tuple[int, float]:
        best_x, best_g = -1, float("-inf")
        for x in sorted(remaining):
            g = self._gain(f, state, x)
            if g > best_g:
                best_x, best_g = x, g
        return best_x, best_g
