"""Decorator cache đặc trưng video xuống đĩa theo (SHA-256 nội dung, model_name, fps)."""

from __future__ import annotations

import hashlib
import json
import logging
import os
import tempfile
import time
import zipfile
import zlib
from math import isfinite
from pathlib import Path

import numpy as np

from vidsum.domain import FloatArray, Frame, VideoFrames
from vidsum.errors import VideoDecodeError
from vidsum.features._l2 import normalize_l2_rows
from vidsum.features.base import FrameFeaturizer

logger = logging.getLogger(__name__)

DEFAULT_CACHE_DIR = Path("data/cache")
_FEATURES_KEY = "features"
_TIMESTAMPS_KEY = "timestamps"
_REPLACE_RETRIES = 3
_REPLACE_RETRY_DELAY_S = 0.02

_CORRUPT_CACHE_ERRORS = (
    OSError,
    zipfile.BadZipFile,
    zlib.error,
    ValueError,
    KeyError,
    EOFError,
)


class CachedFeaturizer:
    """Decorator bọc một `FrameFeaturizer`, lưu cache `.npz` trên đĩa (US-02).

    Khóa cache là SHA-256 của bộ ba `(sha256_nội_dung_video, model_name, fps)`, không phụ
    thuộc tên hay đường dẫn file video. File `.npz` chứa hai mảng `features` shape `(N, D)`
    và `timestamps` shape `(N,)` (đơn vị giây). Khi ghi, dữ liệu được ghi vào file tạm cùng
    thư mục rồi đổi tên nguyên tử để an toàn khi nhiều tiến trình ghi đồng thời. Nếu file
    cache thiếu hoặc bị hỏng, bộ bọc tự tính lại và ghi đè mà không ném lỗi ra ngoài.
    Nếu không thể ghi cache (`OSError` như đầy đĩa hoặc thiếu quyền), bộ bọc chỉ ghi cảnh
    báo và vẫn trả về kết quả đã tính.
    """

    def __init__(
        self,
        inner: FrameFeaturizer,
        cache_dir: Path = DEFAULT_CACHE_DIR,
    ) -> None:
        """Khởi tạo Decorator cache quanh `inner` với thư mục lưu `cache_dir`."""
        if not inner.model_name or not inner.model_name.strip():
            raise ValueError("inner.model_name không được rỗng; hãy kiểm tra bộ trích đặc trưng")
        if not isfinite(inner.fps) or inner.fps <= 0.0:
            raise ValueError(f"inner.fps phải là số dương hữu hạn (khung/giây); nhận {inner.fps!r}")
        self._inner = inner
        self._cache_dir = Path(cache_dir)
        self.model_name: str = inner.model_name
        self.fps: float = float(inner.fps)

    def featurize(self, path: Path) -> VideoFrames:
        """Trả về `VideoFrames` từ cache nếu hợp lệ; ngược lại trích mới và cố ghi cache.

        Lỗi `OSError` khi ghi cache chỉ được ghi cảnh báo, không làm hỏng kết quả trả về.
        """
        source = str(path)
        video_path = Path(path)
        cache_path = self._cache_path_for(video_path)

        cached = self._try_load(cache_path, source=source)
        if cached is not None:
            return cached

        computed = self._inner.featurize(video_path)
        result = (
            computed
            if computed.source == source
            else VideoFrames(source=source, frames=computed.frames, features=computed.features)
        )
        try:
            self._save_atomic(cache_path, result)
        except OSError as exc:
            logger.warning(
                "Không thể ghi cache tại %s (%s); bỏ qua lưu cache và trả kết quả đã tính",
                cache_path,
                exc,
            )
        return result

    def _cache_path_for(self, video_path: Path) -> Path:
        video_digest = _hash_video_file(video_path)
        payload = json.dumps(
            [video_digest, self.model_name, self.fps.hex()],
            separators=(",", ":"),
        )
        cache_key = hashlib.sha256(payload.encode("utf-8")).hexdigest()
        return self._cache_dir / f"{cache_key}.npz"

    def _try_load(self, cache_path: Path, *, source: str) -> VideoFrames | None:
        if not cache_path.is_file():
            return None
        try:
            with np.load(cache_path, allow_pickle=False) as archive:
                raw_features = np.asarray(archive[_FEATURES_KEY], dtype=np.float64)
                raw_timestamps = np.asarray(archive[_TIMESTAMPS_KEY], dtype=np.float64)
            return _reconstruct_video_frames(source, raw_features, raw_timestamps)
        except _CORRUPT_CACHE_ERRORS as exc:
            logger.warning("Cache hỏng tại %s (%s); sẽ trích lại và ghi đè", cache_path, exc)
            return None

    def _save_atomic(self, cache_path: Path, video: VideoFrames) -> None:
        if video.features is None:
            raise ValueError("FrameFeaturizer bên trong trả về VideoFrames không có features")
        features = np.asarray(video.features, dtype=np.float64)
        timestamps = np.array([frame.timestamp for frame in video.frames], dtype=np.float64)

        self._cache_dir.mkdir(parents=True, exist_ok=True)
        staging_path: Path | None = None
        try:
            with tempfile.NamedTemporaryFile(
                mode="wb",
                dir=self._cache_dir,
                prefix=f".{cache_path.stem}_",
                suffix=".tmp",
                delete=False,
            ) as staging_file:
                staging_path = Path(staging_file.name)
                np.savez(
                    staging_file,
                    features=features,
                    timestamps=timestamps,
                )
                staging_file.flush()
                os.fsync(staging_file.fileno())
            _atomic_replace(staging_path, cache_path)
            staging_path = None
        finally:
            if staging_path is not None:
                staging_path.unlink(missing_ok=True)


def _hash_video_file(video_path: Path) -> str:
    if not video_path.is_file():
        raise VideoDecodeError(
            f"Không tìm thấy file video {video_path}; hãy kiểm tra lại đường dẫn"
        )
    with video_path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def _reconstruct_video_frames(
    source: str,
    raw_features: FloatArray,
    raw_timestamps: FloatArray,
) -> VideoFrames:
    if raw_timestamps.ndim != 1 or not np.all(np.isfinite(raw_timestamps)):
        raise ValueError("Mảng timestamps trong cache không hợp lệ")
    if raw_features.ndim != 2 or raw_features.shape[0] != raw_timestamps.shape[0]:
        raise ValueError("Số dòng features và timestamps trong cache không khớp")
    if raw_features.shape[0] == 0:
        if raw_features.shape[1] != 0:
            raise ValueError("Cache rỗng phải có features shape (0, 0)")
        return VideoFrames(
            source=source,
            frames=(),
            features=np.empty((0, 0), dtype=np.float64),
        )
    features = normalize_l2_rows(raw_features)
    frames = tuple(
        Frame(index=idx, timestamp=float(timestamp_s))
        for idx, timestamp_s in enumerate(raw_timestamps.tolist())
    )
    return VideoFrames(source=source, frames=frames, features=features)


def _atomic_replace(staging_path: Path, target_path: Path) -> None:
    """Đổi tên nguyên tử file tạm sang đích; thử lại ngắn nếu Windows đang khóa file đích."""
    for attempt in range(_REPLACE_RETRIES):
        try:
            staging_path.replace(target_path)
            return
        except PermissionError:
            if attempt + 1 < _REPLACE_RETRIES:
                time.sleep(_REPLACE_RETRY_DELAY_S)
                continue
            if target_path.is_file():
                staging_path.unlink(missing_ok=True)
                return
            raise
