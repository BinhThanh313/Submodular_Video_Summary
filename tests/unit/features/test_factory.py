"""Kiểm thử Factory build_extractor và tính chất nạp lười thư viện nặng (US-02)."""

from __future__ import annotations

import subprocess
import sys

import pytest

from vidsum.features import (
    SUPPORTED_EXTRACTORS,
    ClipExtractor,
    FeatureExtractor,
    SiglipExtractor,
    build_extractor,
)


def test_build_extractor_returns_clip_extractor_by_default() -> None:
    """Tiêu chí 7: 'clip' trả đúng ClipExtractor với cấu hình mặc định."""
    extractor: FeatureExtractor = build_extractor("clip")

    assert isinstance(extractor, ClipExtractor)
    assert extractor.name == "clip:ViT-B-32-quickgelu/openai"
    assert extractor.model_name == "ViT-B-32-quickgelu"
    assert extractor.pretrained == "openai"


def test_build_extractor_returns_siglip_extractor_and_normalizes_case() -> None:
    """Tiêu chí 7: 'siglip' (không phân biệt hoa thường) trả đúng SiglipExtractor."""
    extractor = build_extractor("  SigLIP ")

    assert isinstance(extractor, SiglipExtractor)
    assert extractor.name == "siglip:ViT-B-16-SigLIP/webli"
    assert extractor.model_name == "ViT-B-16-SigLIP"
    assert extractor.pretrained == "webli"


def test_build_extractor_forwards_custom_model_pretrained_and_device() -> None:
    extractor = build_extractor(
        "clip",
        model_name="ViT-B-16",
        pretrained="laion2b_s34b_b88k",
        device="cpu",
    )

    assert isinstance(extractor, ClipExtractor)
    assert extractor.name == "clip:ViT-B-16/laion2b_s34b_b88k"
    assert extractor.device == "cpu"


@pytest.mark.parametrize("unknown_name", ["resnet50", "dinov2", "", "   "])
def test_build_extractor_rejects_unknown_name_and_lists_valid_names(unknown_name: str) -> None:
    """Tiêu chí 7: tên lạ ném ValueError liệt kê đủ các tên hợp lệ."""
    with pytest.raises(ValueError, match="không hợp lệ") as exc_info:
        build_extractor(unknown_name)

    message = str(exc_info.value)
    for valid_name in SUPPORTED_EXTRACTORS:
        assert valid_name in message


def test_importing_features_and_building_extractors_does_not_import_torch() -> None:
    """Đảm bảo import vidsum.features và gọi Factory không kéo torch/open_clip vào bộ nhớ."""
    code = (
        "import sys\n"
        "from vidsum.features import build_extractor\n"
        "build_extractor('clip')\n"
        "build_extractor('siglip')\n"
        "heavy = [m for m in ('torch', 'open_clip') if m in sys.modules]\n"
        "print(','.join(heavy))\n"
    )
    completed = subprocess.run(
        [sys.executable, "-c", code],
        capture_output=True,
        text=True,
        check=True,
    )
    assert completed.stdout.strip() == ""
