"""Hợp đồng chung của mọi hàm tập f: 2^V -> R.

HỢP ĐỒNG TOÁN HỌC (Liskov): mọi lớp con PHẢI thỏa
  1. chuẩn hóa:   f(∅) = 0
  2. đơn điệu:    f(A) <= f(B) với A ⊆ B
  3. submodular:  f(A ∪ {x}) - f(A) >= f(B ∪ {x}) - f(B) với A ⊆ B, x ∉ B
  4. nhất quán:   gain(state(S), x) == value(S ∪ {x}) - value(S)
Lớp con phá hợp đồng thì bảo đảm (1 - 1/e) của Greedy không còn đúng.
Mỗi lớp con mới phải được thêm vào test property trong tests/unit/objectives/.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from collections.abc import Iterable
from typing import Generic, TypeVar

StateT = TypeVar("StateT")


class SetFunction(ABC, Generic[StateT]):
    """Hàm tập có lợi ích biên tính gia tăng qua một `state` không đổi (immutable)."""

    @property
    @abstractmethod
    def n(self) -> int:
        """Kích thước tập nền V."""

    @abstractmethod
    def value(self, subset: Iterable[int]) -> float:
        """Tính f(S) trực tiếp từ định nghĩa (dùng để kiểm chứng, không cần nhanh)."""

    @abstractmethod
    def initial_state(self) -> StateT:
        """Trạng thái ứng với S = ∅."""

    @abstractmethod
    def gain(self, state: StateT, x: int) -> float:
        """Lợi ích biên f(S ∪ {x}) - f(S), tính gia tăng từ `state`."""

    @abstractmethod
    def add(self, state: StateT, x: int) -> StateT:
        """Trả về trạng thái mới sau khi thêm x. Không sửa `state` cũ."""
