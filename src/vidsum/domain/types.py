"""Kiểu dữ liệu thuần của miền bài toán. Không phụ thuộc thư viện ngoài ngoài numpy."""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
from numpy.typing import NDArray

FloatArray = NDArray[np.float64]
Image = NDArray[np.uint8]  # H×W×3, RGB


@dataclass(frozen=True)
class Frame:
    """Một khung hình đã lấy mẫu từ video."""

    index: int
    timestamp: float  # giây tính từ đầu video


@dataclass(frozen=True)
class SampledFrame:
    """Một khung vừa lấy mẫu: siêu dữ liệu `frame` cùng ảnh RGB `image` (H, W, 3).

    Ảnh không nằm trong `VideoFrames` vì video dài có hàng chục nghìn khung, không thể giữ hết
    trong RAM; bên dùng nhận từng khung qua iterator rồi bỏ ảnh sau khi trích đặc trưng.
    """

    frame: Frame
    image: Image


@dataclass(frozen=True)
class VideoFrames:
    """Tập V gồm N khung của một video, kèm đặc trưng (nếu đã trích)."""

    source: str
    frames: tuple[Frame, ...]
    features: FloatArray | None = None  # shape (N, D)

    def __post_init__(self) -> None:
        if self.features is not None and self.features.shape[0] != len(self.frames):
            msg = f"features có {self.features.shape[0]} dòng nhưng có {len(self.frames)} khung"
            raise ValueError(msg)

    def __len__(self) -> int:
        return len(self.frames)


@dataclass(frozen=True)
class Selection:
    """Kết quả chọn khung: chỉ số theo thứ tự được chọn và lợi ích biên tương ứng."""

    indices: tuple[int, ...]
    method: str
    gains: tuple[float, ...] = field(default=())

    def __post_init__(self) -> None:
        if self.gains and len(self.gains) != len(self.indices):
            raise ValueError("gains phải cùng độ dài với indices")
        if len(set(self.indices)) != len(self.indices):
            raise ValueError("indices không được trùng")
