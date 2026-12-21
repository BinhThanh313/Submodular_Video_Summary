"""Chạy công cụ dòng lệnh với thời gian chờ hữu hạn."""

import subprocess
from math import isfinite

from vidsum.errors import VideoDecodeError, VidsumError

DEFAULT_TIMEOUT_S = 300.0


def run_tool(args: list[str], *, timeout_s: float, tool: str) -> str:
    """Chạy danh sách tham số, trả stderr để đọc mốc giây từ showinfo."""
    if not isfinite(timeout_s) or timeout_s <= 0:
        raise ValueError("Hãy đặt timeout_s hữu hạn và lớn hơn 0 giây")
    try:
        result = subprocess.run(  # noqa: S603  # Danh sách tham số tách biệt, không qua shell.
            args,
            stdin=subprocess.DEVNULL,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.PIPE,
            encoding="utf-8",
            errors="replace",
            timeout=timeout_s,
            check=True,
        )
    except subprocess.TimeoutExpired as error:
        raise VidsumError(
            f"{tool} quá hạn {timeout_s} giây, hãy kiểm tra video hoặc tăng timeout_s"
        ) from error
    except subprocess.CalledProcessError as error:
        raise VideoDecodeError(
            f"{tool} lỗi, hãy kiểm tra video và codec: {(error.stderr or '')[-500:]}"
        ) from error
    except OSError as error:
        raise VidsumError(
            f"Không chạy được {tool}, hãy kiểm tra cài đặt và quyền thực thi"
        ) from error
    return result.stderr
