"""Exception riêng của miền. Mọi lỗi nghiệp vụ kế thừa `VidsumError`."""

from __future__ import annotations


class VidsumError(Exception):
    """Gốc của mọi lỗi do vidsum chủ động ném."""


class VideoDecodeError(VidsumError):
    """File video không tồn tại, hỏng hoặc không giải mã được."""
