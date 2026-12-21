"""Đổi mốc giây của công cụ ngoài sang vị trí trong dãy mẫu US-01."""

import logging
from bisect import bisect_left
from collections.abc import Callable, Sequence
from heapq import heappop, heappush
from itertools import pairwise
from math import isfinite
from pathlib import Path

from vidsum.domain import Frame, Selection, VideoFrames
from vidsum.errors import VideoDecodeError

_logger = logging.getLogger(__name__)
_Gap = tuple[float, int, int]


def select_from_file(
    video: VideoFrames, *, k: int, name: str, detect: Callable[[Path, int], Sequence[float]]
) -> Selection:
    """Lấy tối đa k mốc trên file nguồn và chuyển thành chỉ số khung mẫu."""
    if k < 0:
        raise ValueError("k âm, hãy dùng số nguyên không âm")
    count = min(k, len(video))
    if not count:
        return Selection((), name)
    path = Path(video.source)
    if not path.is_file():
        raise VideoDecodeError(f"Không thấy video {path}, hãy kiểm tra đường dẫn")
    times_s = detect(path.resolve(), count)
    return Selection(map_timestamps(video.frames, times_s=times_s, k=count), name)


def _nearest(timeline: Sequence[float], target: float, *, start: int, stop: int) -> int:
    right = bisect_left(timeline, target, start, stop)
    if right == start:
        return start
    if right == stop or target - timeline[right - 1] <= timeline[right] - target:
        return right - 1
    return right


def _fill_gaps(timeline: list[float], chosen: list[int], *, count: int) -> None:
    gaps: list[_Gap] = []

    def enqueue(left: int, right: int) -> None:
        if right - left > 1:
            span_s = timeline[min(right, len(timeline) - 1)] - timeline[max(left, 0)]
            heappush(gaps, (-span_s, left, right))

    # Hai biên ảo giữ cả khung đầu và cuối trong tập ứng viên.
    boundaries = [-1, *sorted(chosen), len(timeline)]
    for left, right in pairwise(boundaries):
        enqueue(left, right)
    while len(chosen) < count:
        negative_span, left, right = heappop(gaps)
        middle_s = timeline[max(left, 0)] - negative_span / 2
        position = _nearest(timeline, middle_s, start=left + 1, stop=right)
        chosen.append(position)
        enqueue(left, position)
        enqueue(position, right)


def map_timestamps(frames: Sequence[Frame], *, times_s: Sequence[float], k: int) -> tuple[int, ...]:
    """Ghép mốc giây với khung gần nhất chưa dùng trên dãy thời gian tăng dần.

    Khi dư mốc, lấy trải đều theo thứ tự công cụ trả về. Khi hòa, ưu tiên
    khung sớm hơn. Khi thiếu, chia đôi khoảng dài nhất còn khung trống.
    """
    count = min(k, len(frames))
    if count <= 0:
        return ()
    timeline = [frame.timestamp for frame in frames]
    if not all(map(isfinite, timeline)) or any(a >= b for a, b in pairwise(timeline)):
        raise ValueError("Hãy dùng mốc giây hữu hạn và tăng nghiêm ngặt theo thứ tự khung")
    free = timeline.copy()
    chosen: list[int] = []
    for rank in range(min(count, len(times_s))):
        offset = rank * (len(times_s) - 1) // max(1, count - 1) if len(times_s) > count else rank
        target = times_s[offset]
        if not isfinite(target):
            raise VideoDecodeError("Mốc giây không hữu hạn, hãy kiểm tra đầu ra công cụ")
        slot = _nearest(free, target, start=0, stop=len(free))
        chosen.append(bisect_left(timeline, free.pop(slot)))
    if len(chosen) < count:
        _logger.info("Thiếu mốc giây, bổ sung %d khung từ các khoảng dài nhất", count - len(chosen))
        _fill_gaps(timeline, chosen, count=count)
    return tuple(chosen)
