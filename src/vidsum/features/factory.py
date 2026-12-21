"""Factory duy nhất ánh xạ tên bộ trích đặc trưng trong cấu hình sang lớp cụ thể."""

from __future__ import annotations

from collections.abc import Callable, Mapping
from types import MappingProxyType

from vidsum.features.base import FeatureExtractor
from vidsum.features.clip import DEFAULT_CLIP_MODEL, DEFAULT_CLIP_PRETRAINED, ClipExtractor
from vidsum.features.siglip import (
    DEFAULT_SIGLIP_MODEL,
    DEFAULT_SIGLIP_PRETRAINED,
    SiglipExtractor,
)

_Builder = Callable[[str | None, str | None, str | None], FeatureExtractor]


def _build_clip(
    model_name: str | None,
    pretrained: str | None,
    device: str | None,
) -> FeatureExtractor:
    return ClipExtractor(
        model_name=model_name if model_name is not None else DEFAULT_CLIP_MODEL,
        pretrained=pretrained if pretrained is not None else DEFAULT_CLIP_PRETRAINED,
        device=device,
    )


def _build_siglip(
    model_name: str | None,
    pretrained: str | None,
    device: str | None,
) -> FeatureExtractor:
    return SiglipExtractor(
        model_name=model_name if model_name is not None else DEFAULT_SIGLIP_MODEL,
        pretrained=pretrained if pretrained is not None else DEFAULT_SIGLIP_PRETRAINED,
        device=device,
    )


_BUILDERS: Mapping[str, _Builder] = MappingProxyType(
    {
        "clip": _build_clip,
        "siglip": _build_siglip,
    }
)

SUPPORTED_EXTRACTORS: tuple[str, ...] = tuple(sorted(_BUILDERS))


def build_extractor(
    name: str,
    *,
    model_name: str | None = None,
    pretrained: str | None = None,
    device: str | None = None,
) -> FeatureExtractor:
    """Tạo `FeatureExtractor` theo tên backend trong cấu hình (`'clip'` hoặc `'siglip'`).

    Nếu `model_name` hoặc `pretrained` là `None`, dùng cấu hình mặc định của từng backend.
    Ném `ValueError` kèm danh sách đầy đủ các tên hợp lệ nếu `name` không được hỗ trợ.
    """
    key = name.strip().lower()
    builder = _BUILDERS.get(key)
    if builder is None:
        valid = ", ".join(SUPPORTED_EXTRACTORS)
        raise ValueError(f"Bộ trích đặc trưng {name!r} không hợp lệ; các tên hợp lệ: {valid}")
    return builder(model_name, pretrained, device)
