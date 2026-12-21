"""Đọc metadata từ CLI PyMoviePrint của eldorado230 (MIT).

Đã kiểm tra movieprint_maker.py tại ca70409e692cb3941a153bf16db993bc6a572082.
Cài requirements.txt trong venv riêng và đặt ffmpeg, ffprobe trên PATH.
"""

import json
import shutil
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

from vidsum.domain import Selection, VideoFrames
from vidsum.errors import VidsumError
from vidsum.selectors.adapters._process import DEFAULT_TIMEOUT_S, run_tool
from vidsum.selectors.adapters._timestamps import select_from_file


class PyMoviePrintSelector:
    """Chọn theo mốc ảnh của PyMoviePrint qua script và Python của venv riêng."""

    name = "pymovieprint"

    def __init__(
        self,
        *,
        script: Path | None = None,
        python: Path = Path(sys.executable),
        timeout_s: float = DEFAULT_TIMEOUT_S,
    ) -> None:
        self._script = script
        self._python = python
        self._timeout_s = timeout_s

    def select(self, video: VideoFrames, k: int, query: str | None = None) -> Selection:
        """Chọn tối đa k khung theo metadata, bỏ qua truy vấn chữ."""
        return select_from_file(video, k=k, name=self.name, detect=self._detect)

    def _detect(self, path: Path, count: int) -> list[float]:
        script = self._script or shutil.which("movieprint_maker.py")
        if not script or not Path(script).is_file():
            raise ImportError(
                "Hãy cài PyMoviePrint từ github.com/eldorado230/PyMoviePrint và truyền "
                "script=Path('.../movieprint_maker.py'), python=Path('...') của venv riêng"
            )
        if not shutil.which("ffmpeg") or not shutil.which("ffprobe"):
            raise ImportError("PyMoviePrint cần cài ffmpeg và ffprobe trên PATH")
        with TemporaryDirectory() as folder:
            args = [
                str(self._python),
                str(Path(script).resolve()),
                str(path),
                folder,
                "--columns",
                str(count),
                "--rows",
                "1",
                "--save_metadata_json",
            ]
            run_tool(args, timeout_s=self._timeout_s, tool="PyMoviePrint")
            return _read_timestamps(Path(folder))


def _read_timestamps(folder: Path) -> list[float]:
    try:
        (metadata,) = folder.glob("*.json")
        payload = json.loads(metadata.read_text(encoding="utf-8"))
        return [float(item["timestamp_sec"]) for item in payload["thumbnails"]]
    except (OSError, ValueError, KeyError, TypeError) as error:
        raise VidsumError("Hãy kiểm tra phiên bản PyMoviePrint và metadata JSON xuất ra") from error
