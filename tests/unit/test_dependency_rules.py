"""Kiểm tra tự động quy tắc phụ thuộc trong AGENTS.md mục 3: lõi chỉ được dùng numpy."""

from __future__ import annotations

import subprocess
import sys
import tomllib
from pathlib import Path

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


def test_optional_dependency_extras_layout() -> None:
    """Extra `video` chỉ chứa thư viện đọc video; `pipeline` gộp `video`, `features` và settings."""
    pyproject_path = Path(__file__).resolve().parents[2] / "pyproject.toml"
    data = tomllib.loads(pyproject_path.read_text(encoding="utf-8"))
    optional: dict[str, list[str]] = data["project"]["optional-dependencies"]

    video_deps = [dep.lower() for dep in optional["video"]]
    assert not any("pydantic-settings" in dep for dep in video_deps)
    assert any("opencv-python-headless" in dep for dep in video_deps)

    assert "pipeline" in optional
    pipeline_deps = [dep.lower() for dep in optional["pipeline"]]
    assert any("pydantic-settings" in dep for dep in pipeline_deps)
    assert any("vidsum[" in dep and "video" in dep and "features" in dep for dep in pipeline_deps)

    server_deps = [dep.lower() for dep in optional["server"]]
    assert any("pydantic-settings" in dep for dep in server_deps)
    assert not any("opencv" in dep or "torch" in dep for dep in server_deps)


def test_baselines_uses_headless_opencv_without_gui_opencv() -> None:
    """Extra `baselines` dùng `opencv-python-headless` qua `video`, không kéo `opencv-python`."""
    root = Path(__file__).resolve().parents[2]
    pyproject_data = tomllib.loads((root / "pyproject.toml").read_text(encoding="utf-8"))
    optional: dict[str, list[str]] = pyproject_data["project"]["optional-dependencies"]
    baselines_deps = [dep.lower() for dep in optional["baselines"]]
    assert any(dep.startswith("scenedetect>=0.7") for dep in baselines_deps)
    assert any("vidsum[" in dep and "video" in dep for dep in baselines_deps)

    lock_data = tomllib.loads((root / "uv.lock").read_text(encoding="utf-8"))
    packages = lock_data["package"]
    package_names = {pkg["name"] for pkg in packages}
    assert "opencv-python-headless" in package_names

    # uv vẫn giữ mục metadata [[package]] cho opencv-python trong uv.lock,
    # nhưng mọi cạnh phụ thuộc và override phải khóa marker sys_platform == 'never'
    # để không bao giờ được cài đặt.
    overrides = lock_data.get("manifest", {}).get("overrides", [])
    assert any(
        entry.get("name") == "opencv-python" and entry.get("marker") == "sys_platform == 'never'"
        for entry in overrides
    )
    for pkg in packages:
        for dep in pkg.get("dependencies", []):
            if dep.get("name") == "opencv-python":
                assert dep.get("marker") == "sys_platform == 'never'", (
                    f"{pkg['name']} vẫn kéo opencv-python không bị khóa marker: {dep}"
                )
