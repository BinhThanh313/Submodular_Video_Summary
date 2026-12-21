"""Composite: F(S) = Σ_k w_k · f_k(S), w_k >= 0.

Tổ hợp tuyến tính không âm của các hàm submodular đơn điệu chuẩn hóa vẫn giữ
đủ ba tính chất, nên Mixture tuân thủ hợp đồng của SetFunction.
"""

from __future__ import annotations

from collections.abc import Iterable, Sequence
from typing import Any

from vidsum.objectives.base import SetFunction

Term = tuple[str, float, SetFunction[Any]]


class Mixture(SetFunction[tuple[Any, ...]]):
    def __init__(self, terms: Sequence[Term]) -> None:
        if not terms:
            raise ValueError("Mixture cần ít nhất một thành phần")
        sizes = {f.n for _, _, f in terms}
        if len(sizes) != 1:
            raise ValueError(f"các thành phần phải cùng kích thước tập nền, nhận {sizes}")
        if any(w < 0 for _, w, _ in terms):
            raise ValueError("trọng số phải không âm")
        self._terms = tuple(terms)
        self._n = sizes.pop()

    @classmethod
    def relevance_coverage(
        cls, relevance: SetFunction[Any], coverage: SetFunction[Any], lam: float
    ) -> Mixture:
        """F(S) = λ · relevance(S) + (1 − λ) · coverage(S), như trong README mục 4.3."""
        if not 0.0 <= lam <= 1.0:
            raise ValueError("lambda phải thuộc [0, 1]")
        return cls([("relevance", lam, relevance), ("coverage", 1.0 - lam, coverage)])

    @property
    def n(self) -> int:
        return self._n

    def value(self, subset: Iterable[int]) -> float:
        s = list(subset)
        return sum(w * f.value(s) for _, w, f in self._terms)

    def initial_state(self) -> tuple[Any, ...]:
        return tuple(f.initial_state() for _, _, f in self._terms)

    def gain(self, state: tuple[Any, ...], x: int) -> float:
        return sum(w * f.gain(st, x) for (_, w, f), st in zip(self._terms, state, strict=True))

    def add(self, state: tuple[Any, ...], x: int) -> tuple[Any, ...]:
        return tuple(f.add(st, x) for (_, _, f), st in zip(self._terms, state, strict=True))

    def gain_breakdown(self, state: tuple[Any, ...], x: int) -> dict[str, float]:
        """Phần lợi ích biên đến từ từng thành phần (dùng cho module explain)."""
        return {
            name: w * f.gain(st, x) for (name, w, f), st in zip(self._terms, state, strict=True)
        }
