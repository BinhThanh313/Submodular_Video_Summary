"""US-17: gọi API Python với video thật do test tạo và mô hình nhẹ thay CLIP."""

from pathlib import Path
from unittest.mock import patch

import numpy as np
import pytest

from vidsum import Selection, VideoSummary, summarize, summarize_with_timestamps
from vidsum.domain import Frame
from vidsum.errors import VideoDecodeError
from vidsum.features import ClipExtractor, SiglipExtractor
from vidsum.settings import PipelineSettings


@pytest.fixture(autouse=True)
def _isolate_settings(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.chdir(tmp_path)
    for name in PipelineSettings.model_fields:
        monkeypatch.delenv(f"VIDSUM_{name.upper()}", raising=False)


@pytest.fixture
def video(tmp_path: Path) -> str:
    cv2 = pytest.importorskip("cv2")
    path = tmp_path / "colors.avi"
    writer = cv2.VideoWriter(str(path), cv2.VideoWriter_fourcc(*"FFV1"), 2, (32, 32))
    try:
        assert writer.isOpened()
        for channel in (2, 2, 0):
            image = np.zeros((32, 32, 3), dtype=np.uint8)
            image[:, :, channel] = 255
            writer.write(image)
            writer.write(image)
    finally:
        writer.release()
    return str(path)


def test_local_selection_caps_k_and_reuses_features(video: str) -> None:
    with patch.object(ClipExtractor, "encode_images", return_value=np.eye(3)) as encode:
        selection = summarize(video, 8)
        assert summarize(video, 8, "  ") == selection
        encode.assert_called_once()
    assert selection.method == "submodular"
    assert sorted(selection.indices) == [0, 1, 2]
    assert len(selection.gains) == 3


def test_query_prioritizes_matching_frame(video: str) -> None:
    with (
        patch.object(ClipExtractor, "encode_images", return_value=np.eye(3)),
        patch.object(ClipExtractor, "encode_text", return_value=np.array([0, 0, 1])) as encode,
    ):
        assert summarize(video, 1).indices == (0,)
        assert summarize(video, 1, " blue ").indices == (2,)
        encode.assert_called_once_with("blue")


def test_zero_budget_skips_decoding() -> None:
    assert summarize("missing.avi", 0) == Selection(indices=(), method="submodular")


def test_negative_budget_fails_before_decoding() -> None:
    with pytest.raises(ValueError, match="k"):
        summarize("missing.avi", -1)


def test_missing_video_reports_decode_error(tmp_path: Path) -> None:
    pytest.importorskip("cv2")
    with pytest.raises(VideoDecodeError, match="missing"):
        summarize(str(tmp_path / "missing.avi"), 1)


def test_timestamps_use_source_frames_even_from_cache(
    video: str, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    # 3 fps yêu cầu trên video 2 fps: lấy index chia 3 sẽ sai mốc giây.
    monkeypatch.setenv("VIDSUM_SAMPLE_FPS", "3")
    monkeypatch.setenv("VIDSUM_CACHE_DIR", str(tmp_path / "custom"))
    monkeypatch.setenv("VIDSUM_QUERY_WEIGHT", "1")
    with (
        patch.object(ClipExtractor, "encode_images", return_value=np.eye(6)) as encode,
        patch.object(ClipExtractor, "encode_text", return_value=np.arange(6) / 5),
    ):
        result = summarize_with_timestamps(video, 2, "blue")
        assert summarize_with_timestamps(video, 2, "blue") == result
        assert summarize(video, 2, "blue") == result.selection
        encode.assert_called_once()
    assert result.selection.indices == (5, 4)
    assert result.selection.gains == pytest.approx((1, 0.8))
    assert [(frame.index, frame.timestamp) for frame in result.frames] == [(5, 2.5), (4, 2)]
    assert len(list((tmp_path / "custom").glob("*.npz"))) == 1


def test_zero_budget_has_no_timestamps() -> None:
    assert summarize_with_timestamps("missing.avi", 0).frames == ()


def test_zero_query_weight_skips_text_encoding(video: str, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("VIDSUM_QUERY_WEIGHT", "0")
    with (
        patch.object(ClipExtractor, "encode_images", return_value=np.eye(3)),
        patch.object(ClipExtractor, "encode_text") as encode,
    ):
        assert summarize(video, 1, "blue") == summarize(video, 1)
        encode.assert_not_called()


def test_mismatched_frame_order_is_rejected() -> None:
    with pytest.raises(ValueError, match=r"selection\.indices"):
        VideoSummary(selection=Selection((1,), "submodular"), frames=(Frame(0, 0.0),))


def test_video_summary_keeps_backward_compatible_defaults_and_validates_stats() -> None:
    summary = VideoSummary(selection=Selection((0,), "submodular"), frames=(Frame(0, 0.0),))
    assert summary.n_frames is None
    assert summary.duration_s is None

    with pytest.raises(ValueError, match="n_frames"):
        VideoSummary(
            selection=Selection((0, 1), "submodular"),
            frames=(Frame(0, 0.0), Frame(1, 1.0)),
            n_frames=1,
        )

    for bad_duration in (-0.1, float("nan"), float("inf")):
        with pytest.raises(ValueError, match="duration_s"):
            VideoSummary(
                selection=Selection((0,), "submodular"),
                frames=(Frame(0, 0.0),),
                duration_s=bad_duration,
            )


def test_summarize_with_timestamps_reports_sampled_stats_not_just_selected(video: str) -> None:
    # Video 6 khung ở 2 fps, lấy mẫu mặc định 1 fps -> 3 khung ở các mốc [0.0, 1.0, 2.0].
    # Chỉ chọn k=1 (khung 0), nhưng thống kê phải phản ánh toàn bộ 3 khung đã lấy mẫu.
    with patch.object(ClipExtractor, "encode_images", return_value=np.eye(3)):
        result = summarize_with_timestamps(video, 1)

    assert len(result.frames) == 1
    assert result.frames[0].index == 0
    assert result.n_frames == 3
    assert result.duration_s == pytest.approx(2.0)


def test_model_settings_from_dotenv_and_environment(
    video: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    Path(".env").write_text(
        "VIDSUM_FEATURE_BACKEND=siglip\nVIDSUM_MODEL_NAME=custom\nVIDSUM_PRETRAINED=old\n",
        encoding="utf-8",
    )
    monkeypatch.setenv("VIDSUM_PRETRAINED", "new")
    with patch.object(
        SiglipExtractor, "encode_images", autospec=True, return_value=np.eye(3)
    ) as encode:
        summarize(video, 1)
    extractor = encode.call_args.args[0]
    assert (extractor.model_name, extractor.pretrained) == ("custom", "new")


def test_injected_settings_override_environment(
    video: str, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    from vidsum.pipeline import summarize_video  # cần cv2, chỉ nạp khi test chạy

    monkeypatch.setenv("VIDSUM_CACHE_DIR", str(tmp_path / "from_env"))
    injected = PipelineSettings(cache_dir=tmp_path / "injected")
    with patch.object(ClipExtractor, "encode_images", return_value=np.eye(3)):
        summarize_video(video, k=1, query=None, settings=injected)
    assert len(list((tmp_path / "injected").glob("*.npz"))) == 1
    assert not (tmp_path / "from_env").exists()


@pytest.mark.parametrize(("name", "value"), [("SAMPLE_FPS", "0"), ("QUERY_WEIGHT", "1.1")])
def test_invalid_pipeline_settings_fail_before_decode(
    video: str, monkeypatch: pytest.MonkeyPatch, name: str, value: str
) -> None:
    monkeypatch.setenv(f"VIDSUM_{name}", value)
    with pytest.raises(ValueError, match=name.lower()):
        summarize(video, 1)
