"""Template Method: vòng lặp Greedy dùng chung; lớp con chỉ định nghĩa bước chọn."""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Any

from vidsum.objectives.base import SetFunction


@dataclass(frozen=True)
class GreedyResult:
    selected: tuple[int, ...]
    gains: tuple[float, ...]
    value: float
    evaluations: int  # số lần gọi gain(), dùng để so Greedy vs Lazy Greedy


class GreedyBase(ABC):
    """Chọn tối đa k phần tử, mỗi bước thêm phần tử có lợi ích biên lớn nhất.

    Với f chuẩn hóa, đơn điệu, submodular: f(S_greedy) >= (1 - 1/e) · f(S*).
    """

    def maximize(self, f: SetFunction[Any], k: int) -> GreedyResult:
        if k < 0:
            raise ValueError("k phải >= 0")
        state = f.initial_state()
        remaining = set(range(f.n))
        selected: list[int] = []
        gains: list[float] = []
        self._evaluations = 0
        self._prepare(f, state)

        for _ in range(min(k, f.n)):
            x, g = self._pick(f, state, remaining)
            selected.append(x)
            gains.append(g)
            remaining.discard(x)
            state = f.add(state, x)

        return GreedyResult(tuple(selected), tuple(gains), float(sum(gains)), self._evaluations)

    def _gain(self, f: SetFunction[Any], state: Any, x: int) -> float:
        self._evaluations += 1
        return f.gain(state, x)

    def _prepare(self, f: SetFunction[Any], state: Any) -> None:  # noqa: B027 - hook tùy chọn
        """Hook trước vòng lặp (Lazy Greedy dùng để dựng hàng đợi ưu tiên)."""

    @abstractmethod
    def _pick(self, f: SetFunction[Any], state: Any, remaining: set[int]) -> tuple[int, float]:
        """Trả về (phần tử được chọn, lợi ích biên của nó) tại `state`."""
