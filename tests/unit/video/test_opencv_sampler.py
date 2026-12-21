"""US-01: kiểm tra lấy mẫu bằng video tổng hợp nén không mất dữ liệu."""

from pathlib import Path
from unittest.mock import patch
from weakref import ref

import numpy as np
import pytest

from vidsum.errors import VideoDecodeError
from vidsum.video import FrameSampler

cv2 = pytest.importorskip("cv2")

_WIDTH, _HEIGHT = 64, 48


def _sampler(fps: float) -> FrameSampler:
    from vidsum.video.opencv_sampler import OpenCVFrameSampler

    return OpenCVFrameSampler(fps=fps)


def _write_video(path: Path, *, count: int, fps: float = 30) -> Path:
    writer = cv2.VideoWriter(str(path), cv2.VideoWriter_fourcc(*"FFV1"), fps, (_WIDTH, _HEIGHT))
    try:
        assert writer.isOpened()
        for index in range(count):
            writer.write(np.full((_HEIGHT, _WIDTH, 3), (index % 256, 0, 255), np.uint8))
    finally:
        writer.release()
    return path


def test_ten_seconds_at_two_fps(tmp_path: Path) -> None:
    path = _write_video(tmp_path / "ten.avi", count=300)
    samples = list(_sampler(2).sample(path))

    assert [sample.frame.index for sample in samples] == list(range(20))
    assert [sample.frame.timestamp for sample in samples] == pytest.approx(
        np.arange(20) / 2, abs=1 / 30
    )
    assert [sample.image[0, 0, 2] for sample in samples] == [i * 15 % 256 for i in range(20)]


def test_single_red_frame_is_rgb_uint8(tmp_path: Path) -> None:
    path = _write_video(tmp_path / "red.avi", count=1)
    (sample,) = _sampler(1).sample(path)

    assert sample.image.dtype == np.uint8
    assert sample.image.shape == (_HEIGHT, _WIDTH, 3)
    assert np.all(sample.image == [255, 0, 0])


def test_iterator_opens_lazily_and_releases_old_images(tmp_path: Path) -> None:
    path = tmp_path / "long.avi"
    samples = _sampler(30).sample(path)
    _write_video(path, count=600)
    first_image = ref(next(samples).image)
    for _ in range(10):
        next(samples)
    assert first_image() is None
    assert sum(1 for _ in samples) == 589


def test_high_rate_keeps_each_source_frame_once(tmp_path: Path) -> None:
    path = _write_video(tmp_path / "slow.avi", count=7, fps=3)
    samples = list(_sampler(10).sample(path))
    assert [sample.image[0, 0, 2] for sample in samples] == list(range(7))
    assert [sample.frame.timestamp for sample in samples] == pytest.approx(np.arange(7) / 3)


def test_fractional_stride_selects_frame_visible_at_each_target(tmp_path: Path) -> None:
    path = _write_video(tmp_path / "fractional.avi", count=10, fps=5)
    samples = list(_sampler(2).sample(path))
    assert [sample.image[0, 0, 2] for sample in samples] == [0, 2, 5, 7]


@pytest.mark.parametrize("source_fps", [0, float("nan")])
def test_invalid_source_rate_releases_capture(tmp_path: Path, source_fps: float) -> None:
    path = _write_video(tmp_path / "metadata.avi", count=1)
    with patch.object(cv2, "VideoCapture") as open_capture:
        capture = open_capture.return_value
        capture.get.return_value = source_fps
        with pytest.raises(VideoDecodeError, match="fps gốc"):
            list(_sampler(1).sample(path))
        capture.release.assert_called_once()


@pytest.mark.parametrize("name", ["missing.avi", "invalid.avi", "empty.avi"])
def test_unreadable_video_reports_path_and_remedy(tmp_path: Path, name: str) -> None:
    path = tmp_path / name
    if name == "invalid.avi":
        path.write_bytes(b"invalid")
    elif name == "empty.avi":
        _write_video(path, count=0)

    with pytest.raises(VideoDecodeError, match="hãy") as error:
        list(_sampler(1).sample(path))
    assert str(path) in str(error.value)


@pytest.mark.parametrize("fps", [0, -1, float("nan"), float("inf")])
def test_invalid_rate_fails_at_construction(fps: float) -> None:
    with pytest.raises(ValueError, match="fps"):
        _sampler(fps)


def test_truncated_video_returns_decodable_prefix(tmp_path: Path) -> None:
    path = _write_video(tmp_path / "cut.avi", count=300)
    encoded = path.read_bytes()
    body = encoded.index(b"movi")
    path.write_bytes(encoded[: (body + len(encoded)) // 2])

    samples = list(_sampler(30).sample(path))
    assert 0 < len(samples) < 300
    assert [sample.frame.index for sample in samples] == list(range(len(samples)))
