"""Chọn khung giữa từng cảnh do PySceneDetect phát hiện."""

from pathlib import Path

from vidsum.domain import Selection, VideoFrames
from vidsum.errors import VideoDecodeError
from vidsum.selectors.adapters._timestamps import select_from_file


class PySceneDetectSelector:
    """Phát hiện cảnh bằng ContentDetector của PySceneDetect."""

    name = "pyscenedetect"

    def select(self, video: VideoFrames, k: int, query: str | None = None) -> Selection:
        """Chọn tối đa k khung giữa cảnh, bỏ qua truy vấn chữ."""
        return select_from_file(video, k=k, name=self.name, detect=self._detect)

    def _detect(self, path: Path, _count: int) -> list[float]:
        try:
            import scenedetect  # noqa: PLC0415  # Chỉ cần extra baselines khi chạy adapter.
        except ImportError as error:
            raise ImportError(
                "Hãy cài scenedetect (extra baselines) và OpenCV (extra video)"
            ) from error
        try:
            scenes = scenedetect.detect(
                str(path), scenedetect.ContentDetector(), start_in_scene=True
            )
        except (OSError, scenedetect.VideoOpenFailure) as error:
            raise VideoDecodeError(f"Không đọc được {path}, hãy kiểm tra codec video") from error
        return [(start.get_seconds() + end.get_seconds()) / 2 for start, end in scenes]
