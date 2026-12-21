from __future__ import annotations

import numpy as np
import pytest

from vidsum.domain import Frame, VideoFrames
from vidsum.selectors import FrameSelector, RandomSelector, SubmodularSelector, UniformSelector


def make_video(n: int, with_features: bool = True) -> VideoFrames:
    rng = np.random.default_rng(42)
    frames = tuple(Frame(i, float(i)) for i in range(n))
    feats = rng.normal(size=(n, 8)) if with_features else None
    return VideoFrames("synthetic", frames, feats)


SELECTORS: list[FrameSelector] = [UniformSelector(), RandomSelector(seed=1), SubmodularSelector()]


@pytest.mark.parametrize("selector", SELECTORS, ids=lambda s: s.name)
@pytest.mark.parametrize(("n", "k"), [(50, 10), (5, 10), (10, 0)])
def test_selector_contract(selector: FrameSelector, n: int, k: int) -> None:
    """Mọi FrameSelector phải trả về đúng min(k, N) khung, không trùng, trong phạm vi."""
    selection = selector.select(make_video(n), k)
    assert len(selection.indices) == min(k, n)
    assert all(0 <= i < n for i in selection.indices)
    assert selection.method == selector.name


def test_submodular_avoids_duplicates_of_repeated_scene() -> None:
    """Video có 2 cảnh lặp lại nhiều lần: K=2 phải lấy 1 khung từ mỗi cảnh."""
    scene_a, scene_b = np.array([1.0, 0.0]), np.array([0.0, 1.0])
    feats = np.array([scene_a] * 30 + [scene_b] * 5 + [scene_a] * 30)
    frames = tuple(Frame(i, float(i)) for i in range(len(feats)))
    selection = SubmodularSelector().select(VideoFrames("repeat", frames, feats), k=2)
    chosen = {tuple(feats[i]) for i in selection.indices}
    assert chosen == {tuple(scene_a), tuple(scene_b)}


def test_submodular_relevance_pulls_selection_toward_query() -> None:
    """λ = 1: chỉ còn độ liên quan, nên phải chọn đúng các khung có điểm cao nhất."""
    video = make_video(20)
    scores = np.zeros(20)
    scores[[4, 17]] = 1.0

    def scorer(_video: VideoFrames, _query: str | None) -> np.ndarray:
        return scores

    selection = SubmodularSelector(lam=1.0, relevance=scorer).select(video, k=2, query="xe")

    assert set(selection.indices) == {4, 17}


def test_submodular_lambda_without_scorer_is_rejected() -> None:
    with pytest.raises(ValueError, match="RelevanceScorer"):
        SubmodularSelector(lam=0.5)


def test_submodular_requires_features() -> None:
    with pytest.raises(ValueError, match="features"):
        SubmodularSelector().select(make_video(5, with_features=False), 2)
