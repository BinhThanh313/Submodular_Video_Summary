"""Kiểm thử metric độ trùng lặp giữa các khung được chọn (US-03).

Lưu ý: đo trên cùng đặc trưng CLIP với hàm mục tiêu chỉ là kiểm tra nhanh nội bộ,
không dùng làm bằng chứng độc lập cho US-03 (AGENTS.md mục 7). Để đánh giá độc lập,
truyền `eval_features` từ không gian khác (ví dụ SigLIP hoặc histogram màu).
"""

from __future__ import annotations

import numpy as np
import pytest
from benchmarks.metrics.redundancy import (
    compare_redundancy_with_uniform,
    compute_redundancy,
)

from vidsum.domain import Frame, VideoFrames
from vidsum.selectors import SubmodularSelector


@pytest.mark.parametrize("indices", [(), (0,)])
def test_redundancy_edge_cases_zero_and_single_frame(indices: tuple[int, ...]) -> None:
    features = np.eye(3, dtype=np.float64)

    result = compute_redundancy(features, indices)

    assert result.max_cosine == 0.0
    assert result.mean_cosine == 0.0
    assert result.n_pairs == 0


def test_redundancy_identical_vs_orthogonal_vectors() -> None:
    identical = np.array([[2.0, 0.0], [5.0, 0.0]], dtype=np.float64)
    identical_result = compute_redundancy(identical, [0, 1])
    assert identical_result.max_cosine == pytest.approx(1.0)
    assert identical_result.mean_cosine == pytest.approx(1.0)
    assert identical_result.n_pairs == 1

    orthogonal = np.eye(3, dtype=np.float64)
    orthogonal_result = compute_redundancy(orthogonal, [0, 1, 2])
    assert orthogonal_result.max_cosine == pytest.approx(0.0)
    assert orthogonal_result.mean_cosine == pytest.approx(0.0)
    assert orthogonal_result.n_pairs == 3


@pytest.mark.parametrize(
    ("features", "indices", "match"),
    [
        (np.ones(3, dtype=np.float64), [0], "2D"),
        (np.array([[1.0, float("nan")], [0.0, 1.0]]), [0, 1], "hữu hạn"),
        (np.array([[0.0, 0.0], [1.0, 0.0]]), [0, 1], "chuẩn L2"),
        (np.eye(3, dtype=np.float64), [1, 1], "trùng"),
        (np.eye(3, dtype=np.float64), [0, 3], "ngoài phạm vi"),
        (np.eye(3, dtype=np.float64), [-1, 0], "ngoài phạm vi"),
    ],
)
def test_redundancy_rejects_invalid_inputs(
    features: np.ndarray[tuple[int, ...], np.dtype[np.float64]],
    indices: list[int],
    match: str,
) -> None:
    with pytest.raises(ValueError, match=match):
        compute_redundancy(features, indices)


def test_compare_with_uniform_shows_submodular_less_redundant_on_repeated_scenes() -> None:
    # UniformSelector chọn tâm từng đoạn: (1, 4, 7) với N=9, k=3 -> cả ba đều là cảnh A giống hệt.
    scene_a = np.array([1.0, 0.0, 0.0])
    scene_b = np.array([0.0, 1.0, 0.0])
    scene_c = np.array([0.0, 0.0, 1.0])
    features = np.vstack(
        [
            scene_b,  # 0
            scene_a,  # 1 (uniform chọn)
            scene_b,  # 2
            scene_c,  # 3
            scene_a,  # 4 (uniform chọn)
            scene_b,  # 5
            scene_c,  # 6
            scene_a,  # 7 (uniform chọn)
            scene_c,  # 8
        ]
    )
    video = VideoFrames(
        source="synthetic.mp4",
        frames=tuple(Frame(i, float(i)) for i in range(len(features))),
        features=features,
    )

    comparison = compare_redundancy_with_uniform(video, SubmodularSelector(), k=3)

    assert comparison.method == "submodular"
    assert comparison.k == 3
    assert comparison.uniform.max_cosine == pytest.approx(1.0)
    assert comparison.candidate.max_cosine == pytest.approx(0.0)
    assert comparison.candidate.max_cosine < comparison.uniform.max_cosine
    assert comparison.delta_max_cosine == pytest.approx(-1.0)
    assert comparison.delta_max_cosine < 0.0
    assert comparison.is_independent_space is False


def test_compare_with_uniform_uses_independent_eval_features() -> None:
    # Trên không gian chọn (features), 3 khung đầu hoàn toàn trực giao; nhưng trên
    # không gian đánh giá độc lập (eval_features), chỉ số 0, 1, 2 (do submodular chọn)
    # lại giống hệt nhau, còn 1, 4, 7 (do uniform chọn) trực giao.
    scene_a = np.array([1.0, 0.0, 0.0])
    scene_b = np.array([0.0, 1.0, 0.0])
    scene_c = np.array([0.0, 0.0, 1.0])
    selection_features = np.vstack(
        [scene_b, scene_a, scene_b, scene_c, scene_a, scene_b, scene_c, scene_a, scene_c]
    )
    eval_features = np.vstack(
        [scene_a, scene_a, scene_a, scene_a, scene_b, scene_a, scene_a, scene_c, scene_a]
    )
    video = VideoFrames(
        source="synthetic.mp4",
        frames=tuple(Frame(i, float(i)) for i in range(len(selection_features))),
        features=selection_features,
    )

    comparison = compare_redundancy_with_uniform(
        video, SubmodularSelector(), k=3, eval_features=eval_features
    )

    assert comparison.is_independent_space is True
    assert comparison.uniform.max_cosine == pytest.approx(0.0)
    assert comparison.candidate.max_cosine == pytest.approx(1.0)
    assert comparison.delta_max_cosine == pytest.approx(1.0)


def test_compare_with_uniform_rejects_mismatched_eval_features_rows() -> None:
    video = VideoFrames(
        source="synthetic.mp4",
        frames=(Frame(0, 0.0), Frame(1, 1.0)),
        features=np.eye(2),
    )

    with pytest.raises(ValueError, match="số khung"):
        compare_redundancy_with_uniform(video, SubmodularSelector(), k=2, eval_features=np.eye(3))


def test_compare_with_uniform_requires_features() -> None:
    video = VideoFrames(source="no_features.mp4", frames=(Frame(0, 0.0),))

    with pytest.raises(ValueError, match="features"):
        compare_redundancy_with_uniform(video, SubmodularSelector(), k=1)
