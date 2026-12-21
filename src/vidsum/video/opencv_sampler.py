"""Lấy mẫu tuần tự bằng OpenCV, thuộc extra video."""

from collections.abc import Iterator
from fractions import Fraction
from math import isfinite
from pathlib import Path

import cv2
import numpy as np

from vidsum.domain import Frame, SampledFrame
from vidsum.errors import VideoDecodeError


class OpenCVFrameSampler:
    """Lấy mẫu theo fps hữu hạn, dương (khung/giây), tối đa bằng fps gốc."""

    def __init__(self, fps: float) -> None:
        if not isfinite(fps) or fps <= 0:
            raise ValueError("fps không hợp lệ, hãy dùng số hữu hạn lớn hơn 0")
        self.fps = fps

    def sample(self, path: Path) -> Iterator[SampledFrame]:
        """Sinh ảnh RGB uint8 (H, W, 3) với thời gian tính bằng giây từ fps gốc.

        Chọn khung đang hiển thị ở mỗi mốc lấy mẫu, dùng O(1) khung trong RAM.
        File cắt cụt trả phần đọc được vì OpenCV báo hết khung như khi hết file.
        Nếu không đọc được khung nào (kể cả video 0 khung) hoặc fps gốc không
        hợp lệ, ném VideoDecodeError khi duyệt. Backend hỗ trợ sẽ tự xoay ảnh
        theo metadata.
        """
        if not path.is_file():
            raise VideoDecodeError(f"Không tìm thấy video {path}, hãy kiểm tra đường dẫn")
        try:
            capture = cv2.VideoCapture(str(path))
            try:
                if not capture.isOpened():
                    raise VideoDecodeError(f"Không mở được {path}, hãy kiểm tra định dạng video")
                capture.set(cv2.CAP_PROP_ORIENTATION_AUTO, 1)
                yield from self._decode(capture, path)
            finally:
                capture.release()
        except cv2.error as error:
            raise VideoDecodeError(f"Lỗi OpenCV với {path}, hãy mã hóa lại video") from error

    def _decode(self, capture: cv2.VideoCapture, path: Path) -> Iterator[SampledFrame]:
        source_fps = capture.get(cv2.CAP_PROP_FPS)
        if not isfinite(source_fps) or source_fps <= 0:
            raise VideoDecodeError(f"fps gốc của {path} bị lỗi, hãy mã hóa lại với fps dương")

        # Dùng tỉ lệ hữu tỉ để mốc trùng biên khung không bị làm tròn xuống khung trước.
        stride = Fraction(str(source_fps)) / Fraction(str(min(self.fps, source_fps)))
        source_index = sample_index = next_index = 0
        while True:
            success, bgr = capture.read()
            if not success:
                if source_index == 0:
                    raise VideoDecodeError(
                        f"Video {path} không có khung đọc được, hãy kiểm tra file"
                    )
                return
            if source_index == next_index:
                frame = Frame(index=sample_index, timestamp=source_index / source_fps)
                rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
                yield SampledFrame(frame=frame, image=np.asarray(rgb, dtype=np.uint8))
                sample_index += 1
                next_index = sample_index * stride.numerator // stride.denominator
            source_index += 1
