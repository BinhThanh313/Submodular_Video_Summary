"""Baseline: chọn ngẫu nhiên (bài học từ nghiên cứu gốc: luôn phải so với baseline này)."""

from __future__ import annotations

import numpy as np

from vidsum.domain import Selection, VideoFrames


class RandomSelector:
    name = "random"

    def __init__(self, seed: int = 0) -> None:
        self._seed = seed

    def select(self, video: VideoFrames, k: int, query: str | None = None) -> Selection:
        n = len(video)
        k = max(0, min(k, n))
        rng = np.random.default_rng(self._seed)
        picked = np.sort(rng.choice(n, size=k, replace=False)) if k else np.array([], dtype=int)
        return Selection(tuple(int(i) for i in picked), self.name)
