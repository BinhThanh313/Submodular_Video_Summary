"""US-07: kiểm tra ánh xạ thời gian và ranh giới với công cụ ngoài."""

import json
import os
import shutil
import subprocess
import sys
from pathlib import Path
from unittest.mock import Mock, patch

import pytest

from vidsum.domain import Frame, VideoFrames
from vidsum.errors import VideoDecodeError, VidsumError
from vidsum.selectors import FrameSelector
from vidsum.selectors.adapters import FFmpegSelector, PyMoviePrintSelector, PySceneDetectSelector
from vidsum.selectors.adapters._timestamps import map_timestamps


@pytest.fixture
def video(tmp_path: Path) -> VideoFrames:
    path = tmp_path / "cảnh mùa hè.mp4"
    path.touch()
    return VideoFrames(str(path), tuple(Frame(i, float(i)) for i in range(9)))


def test_collisions_use_nearest_free_position_and_clamp_to_bounds() -> None:
    frames = tuple(Frame(i, t) for i, t in enumerate([0.0, 1.0, 1.1, 5.0, 9.0]))
    assert map_timestamps(frames, times_s=[1.0, 1.01, 100.0, -1.0], k=4) == (1, 2, 4, 0)


def test_fills_longest_time_gaps_and_logs(
    video: VideoFrames, caplog: pytest.LogCaptureFixture
) -> None:
    with caplog.at_level("INFO"):
        indices = map_timestamps(video.frames, times_s=[0, 8], k=5)
    assert sorted(indices) == [0, 2, 4, 6, 8]
    assert "bổ sung 3" in caplog.text


def test_fill_uses_seconds_instead_of_positions() -> None:
    frames = tuple(Frame(i, t) for i, t in enumerate([0.0, 0.1, 0.2, 5.0, 10.0]))
    assert map_timestamps(frames, times_s=[0, 10], k=3) == (0, 4, 3)


def test_surplus_points_cover_the_full_timeline(video: VideoFrames) -> None:
    assert map_timestamps(video.frames, times_s=range(9), k=3) == (0, 4, 8)


def test_invalid_timestamps_do_not_trigger_silent_fallback(video: VideoFrames) -> None:
    with pytest.raises(VideoDecodeError, match="hữu hạn"):
        map_timestamps(video.frames, times_s=[float("nan")], k=1)
    with pytest.raises(ValueError, match="tăng"):
        map_timestamps(video.frames[::-1], times_s=[0], k=1)


@pytest.mark.parametrize(
    "selector", [FFmpegSelector(), PySceneDetectSelector(), PyMoviePrintSelector()]
)
def test_missing_source_precedes_tool_lookup(selector: FrameSelector) -> None:
    with pytest.raises(VideoDecodeError, match="missing"):
        selector.select(VideoFrames("missing.mp4", (Frame(0, 0.0),)), 1)


def test_missing_binary_or_package(video: VideoFrames) -> None:
    with patch("shutil.which", return_value=None), pytest.raises(ImportError, match="ffmpeg"):
        FFmpegSelector().select(video, 1)
    with (
        patch.dict(sys.modules, {"scenedetect": None}),
        pytest.raises(ImportError, match="scenedetect"),
    ):
        PySceneDetectSelector().select(video, 1)
    with pytest.raises(ImportError, match=r"movieprint_maker\.py"):
        PyMoviePrintSelector(script=Path(video.source).with_name("missing.py")).select(video, 1)


@pytest.mark.parametrize(("mode", "expression"), [("scene", "scene"), ("keyframe", "key")])
def test_ffmpeg_uses_safe_command_and_showinfo(
    video: VideoFrames, mode: str, expression: str
) -> None:
    with patch("shutil.which", return_value="ffmpeg"), patch("subprocess.run") as run:
        run.return_value.stderr = "n: 0 pts_time:1.9 pos:0\nn: 1 pts_time:6.1 pos:4"
        result = FFmpegSelector(mode=mode, timeout_s=12).select(video, 2)
    args = run.call_args.args[0]
    assert isinstance(args, list)
    assert args[args.index("-i") + 1] == video.source
    assert expression in args[args.index("-vf") + 1]
    assert run.call_args.kwargs["timeout"] == 12
    assert not run.call_args.kwargs.get("shell")
    assert result.indices == (2, 6)


def test_ffmpeg_timeout_reports_tool(video: VideoFrames) -> None:
    with (
        patch("shutil.which", return_value="ffmpeg"),
        patch("subprocess.run", side_effect=subprocess.TimeoutExpired("ffmpeg", 1)),
        pytest.raises(VidsumError, match="ffmpeg"),
    ):
        FFmpegSelector().select(video, 1)


def test_ffmpeg_failure_is_not_treated_as_zero_cuts(video: VideoFrames) -> None:
    failure = subprocess.CalledProcessError(1, ["ffmpeg"], stderr="invalid codec")
    with (
        patch("shutil.which", return_value="ffmpeg"),
        patch("subprocess.run", side_effect=failure),
        pytest.raises(VideoDecodeError, match="invalid codec"),
    ):
        FFmpegSelector().select(video, 1)


@pytest.mark.parametrize("timeout_s", [0, -1, float("inf"), float("nan")])
def test_timeout_must_be_positive_and_finite(video: VideoFrames, timeout_s: float) -> None:
    with (
        patch("shutil.which", return_value="ffmpeg"),
        patch("subprocess.run") as run,
        pytest.raises(ValueError, match="timeout_s"),
    ):
        FFmpegSelector(timeout_s=timeout_s).select(video, 1)
    run.assert_not_called()


def test_missing_metadata_is_not_treated_as_zero_thumbnails(video: VideoFrames) -> None:
    with (
        patch("shutil.which", return_value="ffmpeg"),
        patch("subprocess.run"),
        pytest.raises(VidsumError, match="metadata JSON"),
    ):
        PyMoviePrintSelector(script=Path(__file__)).select(video, 1)


def test_scene_midpoints_are_mapped_in_seconds(video: VideoFrames) -> None:
    api = Mock()
    start, end = Mock(), Mock()
    start.seconds = 2.0
    end.seconds = 8.0
    api.detect.return_value = [(start, end)]
    with patch.dict(sys.modules, {"scenedetect": api}):
        assert PySceneDetectSelector().select(video, 1).indices == (5,)
    assert api.detect.call_args.args[0] == video.source


@pytest.mark.slow
@pytest.mark.skipif(not shutil.which("ffmpeg"), reason="Máy chưa có ffmpeg")
def test_real_ffmpeg_detects_hard_cut(tmp_path: Path) -> None:
    path = tmp_path / "hai cảnh.mkv"
    binary = shutil.which("ffmpeg")
    assert binary
    subprocess.run(
        [
            binary,
            "-v",
            "error",
            "-f",
            "lavfi",
            "-i",
            "color=black:s=64x48:r=10:d=1",
            "-f",
            "lavfi",
            "-i",
            "color=white:s=64x48:r=10:d=1",
            "-filter_complex",
            "concat=n=2:v=1:a=0",
            "-c:v",
            "ffv1",
            str(path),
        ],
        check=True,
        timeout=30,
    )
    source = VideoFrames(str(path), tuple(Frame(i, i / 10) for i in range(20)))
    assert FFmpegSelector().select(source, 1).indices == (10,)
    assert FFmpegSelector(mode="keyframe").select(source, 1).indices == (0,)


@pytest.mark.slow
def test_real_pyscenedetect_detects_scene_midpoints(tmp_path: Path) -> None:
    import numpy as np

    cv2 = pytest.importorskip("cv2")
    pytest.importorskip("scenedetect")

    path = tmp_path / "hai cảnh.avi"
    writer = cv2.VideoWriter(str(path), cv2.VideoWriter_fourcc(*"FFV1"), 10, (64, 48))
    try:
        assert writer.isOpened()
        black = np.zeros((48, 64, 3), dtype=np.uint8)
        white = np.full((48, 64, 3), 255, dtype=np.uint8)
        for _ in range(10):
            writer.write(black)
        for _ in range(10):
            writer.write(white)
    finally:
        writer.release()

    source = VideoFrames(str(path), tuple(Frame(i, i / 10) for i in range(20)))
    selection = PySceneDetectSelector().select(source, 2)
    assert selection.method == "pyscenedetect"
    assert len(selection.indices) == 2
    assert len(set(selection.indices)) == 2
    low, high = sorted(selection.indices)
    assert 0 <= low <= 9
    assert 10 <= high <= 19

    surplus = PySceneDetectSelector().select(source, 30)
    assert len(surplus.indices) == 20
    assert len(set(surplus.indices)) == 20

    bad_path = tmp_path / "bad.avi"
    bad_path.write_bytes(b"not-a-video")
    bad_source = VideoFrames(str(bad_path), (Frame(0, 0.0),))
    with pytest.raises(VideoDecodeError, match=r"bad\.avi"):
        PySceneDetectSelector().select(bad_source, 1)


def test_movieprint_reads_cli_metadata_and_cleans_output(
    video: VideoFrames, tmp_path: Path
) -> None:
    script = tmp_path / "movieprint_maker.py"
    script.touch()

    def export(args: list[str], **kwargs: object) -> Mock:
        assert args[2] == video.source
        assert "--save_metadata_json" in args
        assert kwargs["timeout"] == 15
        assert not kwargs.get("shell")
        thumbnails = [{"timestamp_sec": t} for t in (1.25, 2.5, 3.75)]
        (Path(args[3]) / "out.json").write_text(
            json.dumps({"thumbnails": thumbnails}), encoding="utf-8"
        )
        return Mock(stderr="")

    with (
        patch("shutil.which", return_value="ffmpeg"),
        patch("subprocess.run", side_effect=export) as run,
    ):
        selection = PyMoviePrintSelector(script=script, timeout_s=15).select(video, 3)
    assert selection.indices == (1, 2, 4)
    assert not Path(run.call_args.args[0][3]).exists()


@pytest.mark.slow
@pytest.mark.skipif(
    not os.environ.get("VIDSUM_PYMOVIEPRINT_SCRIPT"),
    reason="Cần đặt biến môi trường VIDSUM_PYMOVIEPRINT_SCRIPT trỏ tới movieprint_maker.py",
)
def test_real_pymovieprint_extracts_timestamps(tmp_path: Path) -> None:
    import numpy as np

    if not shutil.which("ffmpeg") or not shutil.which("ffprobe"):
        pytest.skip("Máy chưa có ffmpeg và ffprobe trên PATH")
    cv2 = pytest.importorskip("cv2")

    script = Path(os.environ["VIDSUM_PYMOVIEPRINT_SCRIPT"])
    python = Path(os.environ.get("VIDSUM_PYMOVIEPRINT_PYTHON", sys.executable))
    path = tmp_path / "hard_cut.avi"
    writer = cv2.VideoWriter(str(path), cv2.VideoWriter_fourcc(*"FFV1"), 10, (128, 96))
    try:
        assert writer.isOpened()
        black = np.zeros((96, 128, 3), dtype=np.uint8)
        white = np.full((96, 128, 3), 255, dtype=np.uint8)
        red = np.zeros((96, 128, 3), dtype=np.uint8)
        red[:, :, 2] = 255
        for _ in range(15):
            writer.write(black)
        for _ in range(15):
            writer.write(white)
        for _ in range(15):
            writer.write(red)
    finally:
        writer.release()

    source = VideoFrames(str(path), tuple(Frame(i, i / 10) for i in range(45)))
    selector = PyMoviePrintSelector(script=script, python=python, timeout_s=60)
    selection = selector.select(source, 3)
    assert selection.method == "pymovieprint"
    assert selection.indices == (11, 22, 34)
    assert len(set(selection.indices)) == 3
    assert all(0 <= i < len(source) for i in selection.indices)

    surplus = selector.select(source, 50)
    assert len(surplus.indices) == 45
    assert len(set(surplus.indices)) == 45
