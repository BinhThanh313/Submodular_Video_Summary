"""Kết quả tóm tắt có mốc thời gian."""

from dataclasses import dataclass
from math import isfinite

from vidsum.domain import Frame, Selection


@dataclass(frozen=True)
class VideoSummary:
    """Các khung theo thứ tự chọn, với timestamp tính bằng giây từ đầu video.

    `n_frames` là tổng số khung đã lấy mẫu từ video và `duration_s` là mốc thời gian
    của khung mẫu cuối cùng (đơn vị giây); cả hai mặc định là `None` để giữ tương thích ngược.
    """

    selection: Selection
    frames: tuple[Frame, ...]
    n_frames: int | None = None
    duration_s: float | None = None

    def __post_init__(self) -> None:
        if tuple(frame.index for frame in self.frames) != self.selection.indices:
            raise ValueError("Hãy xếp các khung theo đúng thứ tự selection.indices")
        if self.n_frames is not None and self.n_frames < len(self.frames):
            raise ValueError(
                f"n_frames phải >= số khung được chọn ({len(self.frames)}), nhận {self.n_frames}"
            )
        if self.duration_s is not None and (not isfinite(self.duration_s) or self.duration_s < 0.0):
            raise ValueError(f"duration_s phải là số hữu hạn >= 0, nhận {self.duration_s!r}")
