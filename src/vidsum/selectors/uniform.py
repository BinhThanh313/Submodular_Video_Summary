"""Baseline: lấy đều theo thời gian (tương đương cách FFmpeg lấy khung định kỳ)."""

from __future__ import annotations

import numpy as np

from vidsum.domain import Selection, VideoFrames


class UniformSelector:
    name = "uniform"

    def select(self, video: VideoFrames, k: int, query: str | None = None) -> Selection:
        n = len(video)
        if k <= 0 or n == 0:
            return Selection((), self.name)
        k = min(k, n)
        # Lấy tâm của k đoạn bằng nhau, tránh dính khung đầu/cuối.
        positions = (np.arange(k) + 0.5) * n / k
        return Selection(tuple(int(p) for p in positions), self.name)
