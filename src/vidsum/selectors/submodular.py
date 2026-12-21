"""Phương pháp chính: F(S) = λ · Σ r(i) + (1 − λ) · FacilityLocation(S), tối ưu bằng Greedy."""

from __future__ import annotations

from collections.abc import Callable

import numpy as np

from vidsum.domain import FloatArray, Selection, VideoFrames
from vidsum.objectives import FacilityLocation, Mixture, Modular
from vidsum.optimizers import GreedyBase, LazyGreedy
from vidsum.similarity import cosine_similarity_01

# Nhận video + truy vấn, trả về r(i) >= 0 cho từng khung (CLIP-query, chất lượng, LLM, ...).
RelevanceScorer = Callable[[VideoFrames, str | None], FloatArray]


class SubmodularSelector:
    name = "submodular"

    def __init__(
        self,
        lam: float = 0.0,
        relevance: RelevanceScorer | None = None,
        optimizer: GreedyBase | None = None,
    ) -> None:
        if lam > 0.0 and relevance is None:
            raise ValueError("lam > 0 cần một RelevanceScorer")
        self._lam = lam
        self._relevance = relevance
        self._optimizer = optimizer or LazyGreedy()

    def select(self, video: VideoFrames, k: int, query: str | None = None) -> Selection:
        if video.features is None:
            raise ValueError("SubmodularSelector cần video.features; hãy trích đặc trưng trước")
        coverage = FacilityLocation(cosine_similarity_01(video.features))
        if self._relevance is None:
            objective = Mixture([("coverage", 1.0, coverage)])
        else:
            scores = np.asarray(self._relevance(video, query), dtype=np.float64)
            objective = Mixture.relevance_coverage(Modular(scores), coverage, self._lam)

        result = self._optimizer.maximize(objective, k)
        return Selection(result.selected, self.name, result.gains)
