"""Strategy: mọi cách chọn khung (lấy đều, cắt cảnh, submodular, ...) dùng chung interface.

Nhờ vậy benchmarks/ chạy mọi phương pháp trên cùng video, cùng K.
"""

from __future__ import annotations

from typing import Protocol, runtime_checkable

from vidsum.domain import Selection, VideoFrames


@runtime_checkable
class FrameSelector(Protocol):
    name: str

    def select(self, video: VideoFrames, k: int, query: str | None = None) -> Selection:
        """Chọn tối đa k khung từ `video`. Trả về đúng min(k, N) khung, không trùng."""
        ...
