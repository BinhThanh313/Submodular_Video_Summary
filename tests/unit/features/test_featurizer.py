"""Kiểm thử ExtractorFeaturizer: ghép FrameSampler + FeatureExtractor theo batch (US-02)."""

from __future__ import annotations

import gc
from collections.abc import Sequence
from pathlib import Path

import numpy as np
import pytest

from tests.unit.features.fakes import FakeFeatureExtractor, FakeFrameSampler
from vidsum.domain import FloatArray, Frame, Image
from vidsum.features import ExtractorFeaturizer, FrameFeaturizer
from vidsum.features._l2 import normalize_l2_rows, normalize_l2_vector
from vidsum.video.base import FrameSampler


def test_featurize_returns_l2_normalized_video_frames_matching_sampler(tmp_path: Path) -> None:
    """Tiêu chí 1: N khung, D chiều -> len == N, shape (N, D) chuẩn hóa L2, khớp frame."""
    video_path = tmp_path / "camera_01.mp4"
    sampler = FakeFrameSampler(frame_count=5, fps=2.0)
    extractor = FakeFeatureExtractor(dim=6, name="clip:ViT-B-32/openai")
    featurizer: FrameFeaturizer = ExtractorFeaturizer(sampler, extractor, batch_size=4)

    video_frames = featurizer.featurize(video_path)

    assert len(video_frames) == 5
    assert video_frames.source == str(video_path)
    assert featurizer.model_name == "clip:ViT-B-32/openai"
    assert featurizer.fps == 2.0
    assert video_frames.frames == tuple(Frame(index=i, timestamp=i / 2.0) for i in range(5))
    assert video_frames.features is not None
    assert video_frames.features.shape == (5, 6)
    row_norms = np.linalg.norm(video_frames.features, axis=1)
    np.testing.assert_allclose(row_norms, np.ones(5), atol=1e-6)


@pytest.mark.parametrize(
    ("frame_count", "batch_size", "expected_batches"),
    [
        (10, 4, [4, 4, 2]),
        (8, 4, [4, 4]),
        (3, 1, [1, 1, 1]),
        (1, 32, [1]),
    ],
)
def test_featurize_processes_configurable_batches_including_short_tail(
    tmp_path: Path,
    frame_count: int,
    batch_size: int,
    expected_batches: list[int],
) -> None:
    """Tiêu chí 2 & biên: gọi extractor đúng theo batch_size, kể cả batch cuối ngắn và batch=1."""
    sampler = FakeFrameSampler(frame_count=frame_count, fps=1.0)
    extractor = FakeFeatureExtractor(dim=4)
    featurizer = ExtractorFeaturizer(sampler, extractor, batch_size=batch_size)

    video_frames = featurizer.featurize(tmp_path / "clip.mp4")

    assert extractor.batch_sizes == expected_batches
    assert len(video_frames) == frame_count
    assert video_frames.features is not None
    assert video_frames.features.shape == (frame_count, 4)


def test_featurize_releases_previous_batch_images_before_next_batch(tmp_path: Path) -> None:
    """Tiêu chí 2: khi đang xử lý batch sau, toàn bộ ảnh của batch trước đã được giải phóng."""
    batch_size = 3
    sampler = FakeFrameSampler(frame_count=7, fps=1.0)
    freed_checks: list[bool] = []

    def check_previous_freed(batch_idx: int, current_images: Sequence[Image]) -> None:
        _ = current_images
        if batch_idx > 0:
            gc.collect()
            previous_refs = sampler.weak_images[: batch_idx * batch_size]
            freed_checks.append(all(ref() is None for ref in previous_refs))

    extractor = FakeFeatureExtractor(dim=4, on_batch=check_previous_freed)
    featurizer = ExtractorFeaturizer(sampler, extractor, batch_size=batch_size)

    video_frames = featurizer.featurize(tmp_path / "long_stream.mp4")
    gc.collect()

    assert len(video_frames) == 7
    assert freed_checks == [True, True]
    assert all(ref() is None for ref in sampler.weak_images)


def test_featurize_empty_sampler_returns_empty_video_frames_without_calling_extractor(
    tmp_path: Path,
) -> None:
    """Trường hợp biên 0 khung: trả VideoFrames rỗng shape (0, 0), không gọi extractor."""
    sampler = FakeFrameSampler(frame_count=0, fps=1.0)
    extractor = FakeFeatureExtractor(dim=4)
    featurizer = ExtractorFeaturizer(sampler, extractor, batch_size=4)

    video_frames = featurizer.featurize(tmp_path / "empty.mp4")

    assert len(video_frames) == 0
    assert video_frames.frames == ()
    assert video_frames.features is not None
    assert video_frames.features.shape == (0, 0)
    assert extractor.encode_calls == 0


@pytest.mark.parametrize("bad_batch_size", [0, -5, True, False])
def test_constructor_rejects_invalid_batch_size(bad_batch_size: int) -> None:
    sampler = FakeFrameSampler(frame_count=2, fps=1.0)
    extractor = FakeFeatureExtractor(dim=4)

    with pytest.raises(ValueError, match="batch_size"):
        ExtractorFeaturizer(sampler, extractor, batch_size=bad_batch_size)


@pytest.mark.parametrize("bad_fps", [0.0, -1.0, float("nan"), float("inf")])
def test_constructor_rejects_invalid_sampler_fps(bad_fps: float) -> None:
    sampler: FrameSampler = FakeFrameSampler(frame_count=2, fps=bad_fps)
    extractor = FakeFeatureExtractor(dim=4)

    with pytest.raises(ValueError, match="fps"):
        ExtractorFeaturizer(sampler, extractor)


def test_constructor_rejects_empty_extractor_name() -> None:
    sampler = FakeFrameSampler(frame_count=2, fps=1.0)
    extractor = FakeFeatureExtractor(dim=4, name="   ")

    with pytest.raises(ValueError, match="name"):
        ExtractorFeaturizer(sampler, extractor)


def test_featurize_rejects_zero_norm_vectors(tmp_path: Path) -> None:
    class ZeroExtractor:
        name = "zero"

        def encode_images(self, images: Sequence[Image]) -> FloatArray:
            return np.zeros((len(images), 4), dtype=np.float64)

        def encode_text(self, text: str) -> FloatArray:
            _ = text
            return np.ones(4, dtype=np.float64) / 2.0

    sampler = FakeFrameSampler(frame_count=2, fps=1.0)
    featurizer = ExtractorFeaturizer(sampler, ZeroExtractor())

    with pytest.raises(ValueError, match="chuẩn L2 bằng 0"):
        featurizer.featurize(tmp_path / "zero.mp4")


def test_featurize_rejects_mismatched_row_count_from_extractor(tmp_path: Path) -> None:
    class WrongCountExtractor:
        name = "wrong-count"

        def encode_images(self, images: Sequence[Image]) -> FloatArray:
            return np.ones((len(images) + 1, 4), dtype=np.float64)

        def encode_text(self, text: str) -> FloatArray:
            _ = text
            return np.ones(4, dtype=np.float64) / 2.0

    sampler = FakeFrameSampler(frame_count=2, fps=1.0)
    featurizer = ExtractorFeaturizer(sampler, WrongCountExtractor())

    with pytest.raises(ValueError, match="dòng"):
        featurizer.featurize(tmp_path / "mismatch.mp4")


def test_featurize_rejects_inconsistent_dimensions_across_batches(tmp_path: Path) -> None:
    class ChangingDimExtractor:
        name = "changing-dim"

        def __init__(self) -> None:
            self._calls = 0

        def encode_images(self, images: Sequence[Image]) -> FloatArray:
            self._calls += 1
            dim = 4 if self._calls == 1 else 6
            return np.ones((len(images), dim), dtype=np.float64)

        def encode_text(self, text: str) -> FloatArray:
            _ = text
            return np.ones(4, dtype=np.float64) / 2.0

    sampler = FakeFrameSampler(frame_count=4, fps=1.0)
    featurizer = ExtractorFeaturizer(sampler, ChangingDimExtractor(), batch_size=2)

    with pytest.raises(ValueError, match="không nhất quán"):
        featurizer.featurize(tmp_path / "changing_dim.mp4")


def test_normalize_l2_helpers_validate_shapes_and_values() -> None:
    empty = normalize_l2_rows(np.empty((0, 4), dtype=np.float64))
    assert empty.shape == (0, 4)

    with pytest.raises(ValueError, match="2 chiều"):
        normalize_l2_rows(np.ones(4, dtype=np.float64))
    with pytest.raises(ValueError, match="D phải > 0"):
        normalize_l2_rows(np.empty((2, 0), dtype=np.float64))
    with pytest.raises(ValueError, match="NaN"):
        normalize_l2_rows(np.array([[1.0, float("nan")]]))

    with pytest.raises(ValueError, match="1 chiều"):
        normalize_l2_vector(np.ones((2, 2), dtype=np.float64))
    with pytest.raises(ValueError, match="NaN"):
        normalize_l2_vector(np.array([1.0, float("inf")]))
    with pytest.raises(ValueError, match="chuẩn L2 bằng 0"):
        normalize_l2_vector(np.zeros(3, dtype=np.float64))
