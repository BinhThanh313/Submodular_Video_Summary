"""Chọn khung tại điểm cắt cảnh hoặc keyframe do FFmpeg phát hiện."""

import re
import shutil
from pathlib import Path

from vidsum.domain import Selection, VideoFrames
from vidsum.selectors.adapters._process import DEFAULT_TIMEOUT_S, run_tool
from vidsum.selectors.adapters._timestamps import select_from_file

_PTS = re.compile(r"\bpts_time:\s*([-+0-9.eE]+)")
_DEFAULT_THRESHOLD = 0.3


class FFmpegSelector:
    """Dùng bộ lọc select của FFmpeg ở chế độ scene hoặc keyframe."""

    def __init__(
        self,
        mode: str = "scene",
        *,
        threshold: float = _DEFAULT_THRESHOLD,
        timeout_s: float = DEFAULT_TIMEOUT_S,
    ) -> None:
        if mode not in {"scene", "keyframe"}:
            raise ValueError("Hãy chọn mode là scene hoặc keyframe")
        if not 0 <= threshold <= 1:
            raise ValueError("Hãy đặt ngưỡng chuyển cảnh trong [0, 1]")
        self.name = f"ffmpeg_{mode}"
        self._expression = f"gt(scene\\,{threshold})" if mode == "scene" else "key"
        self._timeout_s = timeout_s

    def select(self, video: VideoFrames, k: int, query: str | None = None) -> Selection:
        """Chọn tối đa k khung theo thời gian trình chiếu, bỏ qua truy vấn chữ."""
        return select_from_file(video, k=k, name=self.name, detect=self._detect)

    def _detect(self, path: Path, _count: int) -> list[float]:
        binary = shutil.which("ffmpeg")
        if not binary:
            raise ImportError("Hãy cài FFmpeg và thêm ffmpeg vào PATH")
        args = [
            binary,
            "-nostdin",
            "-hide_banner",
            "-nostats",
            "-loglevel",
            "info",
            "-i",
            str(path),
            "-map",
            "0:v:0",
            "-vf",
            f"select={self._expression},showinfo",
            "-f",
            "null",
            "-",
        ]
        stderr = run_tool(args, timeout_s=self._timeout_s, tool="ffmpeg")
        return [float(value) for value in _PTS.findall(stderr)]
