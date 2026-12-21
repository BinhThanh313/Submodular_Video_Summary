"""Kết quả tóm tắt có mốc thời gian."""

from dataclasses import dataclass

from vidsum.domain import Frame, Selection


@dataclass(frozen=True)
class VideoSummary:
    """Các khung theo thứ tự chọn, với timestamp tính bằng giây từ đầu video."""

    selection: Selection
    frames: tuple[Frame, ...]

    def __post_init__(self) -> None:
        if tuple(frame.index for frame in self.frames) != self.selection.indices:
            raise ValueError("Hãy xếp các khung theo đúng thứ tự selection.indices")
