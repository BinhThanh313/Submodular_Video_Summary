"""vidsum: tóm tắt video dài thành bảng K khung hình bằng tối ưu submodular."""

from __future__ import annotations

from vidsum.domain import Selection
from vidsum.summary import VideoSummary

__version__ = "0.1.0"


def summarize(video_path: str, k: int, query: str | None = None) -> Selection:
    """Chọn tối đa k khung (k >= 0) trên máy, cần extras video và features.

    Chỉ số tính trên dãy mẫu, theo thứ tự chọn. Truy vấn
    không trống bổ sung điểm CLIP vào độ phủ. Ma trận tương đồng cần
    O(N²) bộ nhớ với N khung mẫu.
    """
    return summarize_with_timestamps(video_path, k=k, query=query).selection


def summarize_with_timestamps(video_path: str, k: int, query: str | None = None) -> VideoSummary:
    """Trả kết quả và tối đa k khung mẫu kèm mốc giây theo thứ tự chọn.

    k phải là số nguyên không âm. Dùng O(N²) bộ nhớ cho N khung mẫu.
    Mỗi frames[i] ứng với selection.indices[i] và selection.gains[i].
    """
    if isinstance(k, bool) or not isinstance(k, int) or k < 0:
        raise ValueError("k không hợp lệ, hãy dùng số nguyên không âm")
    if k == 0:
        return VideoSummary(selection=Selection(indices=(), method="submodular"), frames=())

    from vidsum.pipeline import summarize_video  # noqa: PLC0415  # Giữ cv2 ngoài lõi.

    return summarize_video(video_path, k=k, query=query)


__all__ = ["Selection", "VideoSummary", "__version__", "summarize", "summarize_with_timestamps"]
