"""Interface lấy mẫu khung từ file video (US-01); cài đặt cụ thể import cv2 trong module riêng."""

from __future__ import annotations

from collections.abc import Iterator
from pathlib import Path
from typing import Protocol

from vidsum.domain import SampledFrame


class FrameSampler(Protocol):
    """Lấy mẫu video thành dãy khung theo `fps` lấy mẫu (khung/giây), cấu hình qua constructor."""

    fps: float

    def sample(self, path: Path) -> Iterator[SampledFrame]:
        """Sinh lần lượt từng khung theo thứ tự thời gian.

        Hợp đồng:
        - `frame.index` đi 0, 1, 2, ... liên tục; `frame.timestamp` (giây) tăng nghiêm ngặt.
        - Ảnh RGB uint8 (H, W, 3).
        - Chạy lười: không nạp cả video vào RAM.
        - Ném `VideoDecodeError` khi file không tồn tại hoặc không giải mã được.
        """
        ...
