"""Kiểm tra tự động quy tắc phụ thuộc trong AGENTS.md mục 3: lõi chỉ được dùng numpy."""

from __future__ import annotations

import subprocess
import sys

CORE_MODULES = [
    "vidsum.domain",
    "vidsum.errors",
    "vidsum.video",
    "vidsum.objectives",
    "vidsum.optimizers",
    "vidsum.selectors",
]
FORBIDDEN = [
    "torch",
    "cv2",
    "open_clip",
    "sqlalchemy",
    "fastapi",
    "pydantic_settings",
    "arq",
    "boto3",
    "streamlit",
    "faiss",
    "scenedetect",
]


def test_core_does_not_import_heavy_dependencies() -> None:
    # Chạy trong process mới để không bị ảnh hưởng bởi module test khác đã import.
    code = (
        "import sys\n"
        + "".join(f"import {m}\n" for m in CORE_MODULES)
        + f"bad = [m for m in {FORBIDDEN!r} if m in sys.modules]\n"
        + "print(','.join(bad))\n"
    )
    out = subprocess.run(
        [sys.executable, "-c", code], capture_output=True, text=True, check=True
    ).stdout.strip()
    assert out == "", f"lõi đang import thư viện nặng: {out}"


def test_api_does_not_import_video_processing_stack() -> None:
    """Xử lý video chỉ chạy trong worker (AGENTS.md mục 3): import API không được nạp cv2."""
    code = (
        "import sys\n"
        "import vidsum.api.main\n"
        "bad = [m for m in ('cv2', 'torch', 'open_clip') if m in sys.modules]\n"
        "print(','.join(bad))\n"
    )
    out = subprocess.run(
        [sys.executable, "-c", code], capture_output=True, text=True, check=True
    ).stdout.strip()
    assert out == "", f"API đang import thư viện xử lý video: {out}"
