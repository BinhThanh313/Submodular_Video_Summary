"""US-17: gọi API Python với video thật do test tạo và mô hình nhẹ thay CLIP."""

from pathlib import Path
from unittest.mock import patch

import numpy as np
import pytest

from vidsum import Selection, summarize
from vidsum.errors import VideoDecodeError
from vidsum.features import ClipExtractor


@pytest.fixture
def video(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> str:
    cv2 = pytest.importorskip("cv2")
    monkeypatch.chdir(tmp_path)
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
