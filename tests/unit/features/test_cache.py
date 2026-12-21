"""Kiểm thử CachedFeaturizer: khóa SHA-256 + model_name + fps, phục hồi lỗi và ghi nguyên tử."""

from __future__ import annotations

import errno
import logging
import zipfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Any

import numpy as np
import pytest

from tests.unit.features.fakes import FakeFeatureExtractor, FakeFrameSampler
from vidsum.domain import VideoFrames
from vidsum.errors import VideoDecodeError
from vidsum.features import (
    DEFAULT_CACHE_DIR,
    CachedFeaturizer,
    ExtractorFeaturizer,
    FrameFeaturizer,
)


def _write_dummy_video(path: Path, content: bytes = b"synthetic-mp4-payload-v1") -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(content)
    return path


def test_cache_hit_skips_sampler_and_extractor_and_stores_npz_arrays(tmp_path: Path) -> None:
    """Tiêu chí 3: gọi lần hai cùng (video, model_name, fps) không gọi lại sampler/extractor."""
    video_path = _write_dummy_video(tmp_path / "videos" / "cam.mp4")
    cache_dir = tmp_path / "cache"
    sampler = FakeFrameSampler(frame_count=6, fps=1.5)
    extractor = FakeFeatureExtractor(dim=4, name="clip:ViT-B-32/openai")
    cached: FrameFeaturizer = CachedFeaturizer(
        ExtractorFeaturizer(sampler, extractor, batch_size=4),
        cache_dir=cache_dir,
    )

    first = cached.featurize(video_path)
    second = cached.featurize(video_path)

    assert sampler.call_count == 1
    assert extractor.encode_calls == 2  # 6 khung với batch_size=4 ở lần đầu
    assert second.source == first.source == str(video_path)
    assert second.frames == first.frames
    assert first.features is not None
    assert second.features is not None
    np.testing.assert_allclose(second.features, first.features, atol=1e-12)

    npz_files = list(cache_dir.glob("*.npz"))
    assert len(npz_files) == 1
    with np.load(npz_files[0], allow_pickle=False) as archive:
        assert set(archive.files) == {"features", "timestamps"}
        assert archive["features"].shape == (6, 4)
        assert archive["timestamps"].shape == (6,)


def test_cache_hits_when_identical_video_content_is_moved_or_renamed(tmp_path: Path) -> None:
    """Tiêu chí 4: đổi tên và thư mục file nhưng giữ nguyên nội dung vẫn trúng cache SHA-256."""
    payload = b"identical-camera-recording-bytes"
    original_path = _write_dummy_video(tmp_path / "dir_a" / "raw.mp4", payload)
    copied_path = _write_dummy_video(tmp_path / "dir_b" / "renamed_copy.mp4", payload)
    cache_dir = tmp_path / "cache"

    sampler = FakeFrameSampler(frame_count=4, fps=1.0)
    extractor = FakeFeatureExtractor(dim=5, name="clip:ViT-B-32/openai")
    cached = CachedFeaturizer(ExtractorFeaturizer(sampler, extractor), cache_dir=cache_dir)

    first = cached.featurize(original_path)
    second = cached.featurize(copied_path)

    assert sampler.call_count == 1
    assert extractor.encode_calls == 1
    assert first.source == str(original_path)
    assert second.source == str(copied_path)
    assert second.frames == first.frames
    assert first.features is not None
    assert second.features is not None
    np.testing.assert_array_equal(second.features, first.features)


def test_cache_misses_when_model_name_fps_or_video_bytes_change(tmp_path: Path) -> None:
    """Tiêu chí 5: đổi model_name, fps hoặc nội dung video đều không trúng cache cũ."""
    video_a = _write_dummy_video(tmp_path / "a.mp4", b"video-bytes-A")
    video_b = _write_dummy_video(tmp_path / "b.mp4", b"video-bytes-B")
    cache_dir = tmp_path / "cache"

    sampler_1fps = FakeFrameSampler(frame_count=3, fps=1.0)
    sampler_2fps = FakeFrameSampler(frame_count=6, fps=2.0)
    clip_extractor = FakeFeatureExtractor(dim=4, name="clip:ViT-B-32/openai")
    siglip_extractor = FakeFeatureExtractor(dim=4, name="siglip:ViT-B-16-SigLIP/webli")

    cached_clip_1fps = CachedFeaturizer(
        ExtractorFeaturizer(sampler_1fps, clip_extractor),
        cache_dir=cache_dir,
    )
    cached_siglip_1fps = CachedFeaturizer(
        ExtractorFeaturizer(sampler_1fps, siglip_extractor),
        cache_dir=cache_dir,
    )
    cached_clip_2fps = CachedFeaturizer(
        ExtractorFeaturizer(sampler_2fps, clip_extractor),
        cache_dir=cache_dir,
    )

    cached_clip_1fps.featurize(video_a)
    cached_siglip_1fps.featurize(video_a)
    cached_clip_2fps.featurize(video_a)
    cached_clip_1fps.featurize(video_b)

    assert clip_extractor.encode_calls == 3  # (a, 1fps), (a, 2fps), (b, 1fps)
    assert siglip_extractor.encode_calls == 1  # (a, 1fps)
    assert len(list(cache_dir.glob("*.npz"))) == 4


@pytest.mark.parametrize(
    "corruption_mode",
    [
        "empty_file",
        "random_bytes",
        "missing_timestamps_key",
        "mismatched_rows",
        "empty_rows_nonzero_cols",
        "nan_timestamps",
        "nan_features",
        "corrupt_deflate_payload",
    ],
)
def test_corrupted_cache_file_is_recomputed_and_overwritten(
    tmp_path: Path,
    corruption_mode: str,
) -> None:
    """Tiêu chí 6: file cache hỏng dưới mọi dạng đều được tính lại, ghi đè và dùng lại được."""
    video_path = _write_dummy_video(tmp_path / "video.mp4")
    cache_dir = tmp_path / "cache"
    sampler = FakeFrameSampler(frame_count=4, fps=1.0)
    extractor = FakeFeatureExtractor(dim=3, name="clip:ViT-B-32/openai")
    cached = CachedFeaturizer(ExtractorFeaturizer(sampler, extractor), cache_dir=cache_dir)

    initial = cached.featurize(video_path)
    cache_file = next(cache_dir.glob("*.npz"))
    _corrupt_npz_file(cache_file, corruption_mode)

    recovered = cached.featurize(video_path)
    after_repair = cached.featurize(video_path)

    assert sampler.call_count == 2  # lần đầu + lần phục hồi; lần 3 trúng cache đã sửa
    assert initial.features is not None
    assert recovered.features is not None
    assert after_repair.features is not None
    np.testing.assert_allclose(recovered.features, initial.features)
    np.testing.assert_allclose(after_repair.features, initial.features)


def _corrupt_npz_file(cache_file: Path, mode: str) -> None:
    if mode == "empty_file":
        cache_file.write_bytes(b"")
    elif mode == "random_bytes":
        cache_file.write_bytes(b"not-a-zip-archive-at-all")
    elif mode == "missing_timestamps_key":
        np.savez(cache_file, features=np.ones((4, 3), dtype=np.float64))
    elif mode == "mismatched_rows":
        np.savez(
            cache_file,
            features=np.ones((4, 3), dtype=np.float64),
            timestamps=np.array([0.0, 1.0], dtype=np.float64),
        )
    elif mode == "empty_rows_nonzero_cols":
        np.savez(
            cache_file,
            features=np.empty((0, 3), dtype=np.float64),
            timestamps=np.empty(0, dtype=np.float64),
        )
    elif mode == "nan_timestamps":
        np.savez(
            cache_file,
            features=np.ones((2, 3), dtype=np.float64),
            timestamps=np.array([0.0, float("nan")], dtype=np.float64),
        )
    elif mode == "nan_features":
        bad_features = np.full((4, 3), np.nan, dtype=np.float64)
        np.savez(
            cache_file,
            features=bad_features,
            timestamps=np.arange(4, dtype=np.float64),
        )
    elif mode == "corrupt_deflate_payload":
        with zipfile.ZipFile(cache_file, mode="w", compression=zipfile.ZIP_DEFLATED) as zf:
            zf.writestr("features.npy", b"x" * 256)
            zf.writestr("timestamps.npy", b"y" * 256)
        raw_bytes = bytearray(cache_file.read_bytes())
        raw_bytes[40:55] = b"\xff" * 15
        cache_file.write_bytes(bytes(raw_bytes))


def test_cache_roundtrip_for_zero_frame_video(tmp_path: Path) -> None:
    """Trường hợp biên 0 khung: vẫn lưu và đọc lại VideoFrames rỗng không gọi lại sampler."""
    video_path = _write_dummy_video(tmp_path / "empty_stream.mp4")
    cache_dir = tmp_path / "cache"
    sampler = FakeFrameSampler(frame_count=0, fps=1.0)
    extractor = FakeFeatureExtractor(dim=4)
    cached = CachedFeaturizer(ExtractorFeaturizer(sampler, extractor), cache_dir=cache_dir)

    first = cached.featurize(video_path)
    second = cached.featurize(video_path)

    assert sampler.call_count == 1
    assert len(second) == 0
    assert second.frames == ()
    assert second.features is not None
    assert first.features is not None
    assert second.features.shape == (0, 0)


def test_concurrent_cache_writes_leave_valid_npz_and_no_temp_files(tmp_path: Path) -> None:
    """Trường hợp biên đồng thời: nhiều luồng cùng ghi vào một khóa không hỏng file hay sót .tmp."""
    video_path = _write_dummy_video(tmp_path / "shared.mp4", b"concurrent-video-bytes")
    cache_dir = tmp_path / "cache"

    def worker(_index: int) -> tuple[int, int]:
        sampler = FakeFrameSampler(frame_count=5, fps=2.0)
        extractor = FakeFeatureExtractor(dim=4, name="clip:ViT-B-32/openai")
        featurizer = CachedFeaturizer(ExtractorFeaturizer(sampler, extractor), cache_dir=cache_dir)
        video_frames = featurizer.featurize(video_path)
        assert video_frames.features is not None
        return video_frames.features.shape

    with ThreadPoolExecutor(max_workers=6) as pool:
        shapes = list(pool.map(worker, range(12)))

    assert all(shape == (5, 4) for shape in shapes)
    assert list(cache_dir.glob("*.tmp")) == []
    assert len(list(cache_dir.glob("*.npz"))) == 1


def test_missing_input_video_file_raises_video_decode_error(tmp_path: Path) -> None:
    sampler = FakeFrameSampler(frame_count=2, fps=1.0)
    extractor = FakeFeatureExtractor(dim=4)
    cached = CachedFeaturizer(ExtractorFeaturizer(sampler, extractor), cache_dir=tmp_path / "cache")

    with pytest.raises(VideoDecodeError, match="Không tìm thấy file video"):
        cached.featurize(tmp_path / "nonexistent.mp4")


def test_default_cache_dir_matches_data_cache() -> None:
    assert Path("data/cache") == DEFAULT_CACHE_DIR
    sampler = FakeFrameSampler(frame_count=1, fps=1.0)
    extractor = FakeFeatureExtractor(dim=4)
    cached = CachedFeaturizer(ExtractorFeaturizer(sampler, extractor))
    assert cached.model_name == extractor.name
    assert cached.fps == 1.0


def test_cached_featurizer_validates_inner_metadata() -> None:
    class BadNameFeaturizer:
        model_name = "  "
        fps = 1.0

        def featurize(self, path: Path) -> VideoFrames:
            return VideoFrames(source=str(path), frames=())

    class BadFpsFeaturizer:
        model_name = "clip:ViT-B-32/openai"
        fps = 0.0

        def featurize(self, path: Path) -> VideoFrames:
            return VideoFrames(source=str(path), frames=())

    with pytest.raises(ValueError, match="model_name"):
        CachedFeaturizer(BadNameFeaturizer())
    with pytest.raises(ValueError, match="fps"):
        CachedFeaturizer(BadFpsFeaturizer())


def test_unwritable_cache_dir_still_returns_computed_features(
    tmp_path: Path, caplog: pytest.LogCaptureFixture
) -> None:
    """Thư mục cache không ghi được (trùng tên file) vẫn trả kết quả đúng và chỉ cảnh báo."""
    video_path = _write_dummy_video(tmp_path / "video.mp4")
    blocker = tmp_path / "cache_is_a_file"
    blocker.write_bytes(b"readonly")

    inner_sampler = FakeFrameSampler(frame_count=4, fps=1.0)
    inner_extractor = FakeFeatureExtractor(dim=3, name="clip:ViT-B-32/openai")
    expected = ExtractorFeaturizer(inner_sampler, inner_extractor).featurize(video_path)

    cached_sampler = FakeFrameSampler(frame_count=4, fps=1.0)
    cached_extractor = FakeFeatureExtractor(dim=3, name="clip:ViT-B-32/openai")
    cached = CachedFeaturizer(
        ExtractorFeaturizer(cached_sampler, cached_extractor),
        cache_dir=blocker,
    )

    with caplog.at_level(logging.WARNING, logger="vidsum.features.cache"):
        first = cached.featurize(video_path)
        second = cached.featurize(video_path)

    assert cached_sampler.call_count == 2
    assert first.frames == expected.frames
    assert second.frames == expected.frames
    assert first.features is not None
    assert second.features is not None
    assert expected.features is not None
    np.testing.assert_array_equal(first.features, expected.features)
    np.testing.assert_array_equal(second.features, expected.features)
    warnings = [r for r in caplog.records if r.levelno == logging.WARNING]
    assert len(warnings) == 2
    assert all("Không thể ghi cache" in r.message for r in warnings)


def test_disk_full_during_cache_save_logs_warning_and_returns_result(
    tmp_path: Path,
    caplog: pytest.LogCaptureFixture,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Lỗi ENOSPC khi ghi file cache chỉ cảnh báo, dọn file tạm và trả về kết quả."""
    video_path = _write_dummy_video(tmp_path / "video.mp4")
    cache_dir = tmp_path / "cache"
    sampler = FakeFrameSampler(frame_count=3, fps=1.0)
    extractor = FakeFeatureExtractor(dim=4, name="clip:ViT-B-32/openai")
    cached = CachedFeaturizer(ExtractorFeaturizer(sampler, extractor), cache_dir=cache_dir)

    def raise_enospc(*_args: Any, **_kwargs: Any) -> None:
        raise OSError(errno.ENOSPC, "No space left on device")

    monkeypatch.setattr("vidsum.features.cache.np.savez", raise_enospc)

    with caplog.at_level(logging.WARNING, logger="vidsum.features.cache"):
        result = cached.featurize(video_path)

    assert len(result.frames) == 3
    assert result.features is not None
    assert result.features.shape == (3, 4)
    assert list(cache_dir.glob("*.tmp")) == []
    assert list(cache_dir.glob("*.npz")) == []
    warnings = [r for r in caplog.records if r.levelno == logging.WARNING]
    assert len(warnings) == 1
    assert "Không thể ghi cache" in warnings[0].message
