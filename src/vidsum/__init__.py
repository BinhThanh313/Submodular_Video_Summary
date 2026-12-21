"""vidsum: tóm tắt video dài thành bảng K khung hình bằng tối ưu submodular."""

from __future__ import annotations

from vidsum.domain import Selection

__version__ = "0.1.0"


def summarize(video_path: str, k: int, query: str | None = None) -> Selection:
    """Facade: che toàn bộ pipeline phía sau. TODO (ngày 8): nối với vidsum.pipeline."""
    raise NotImplementedError("pipeline chưa được cài; xem vidsum.pipeline")


__all__ = ["Selection", "__version__", "summarize"]
