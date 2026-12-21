"""Kiểm thử ClipExtractor và SiglipExtractor: kiểm tra đầu vào, backend giả và model thật (slow)."""

from __future__ import annotations

import importlib
from collections.abc import Callable, Iterator, Sequence
from contextlib import contextmanager
from dataclasses import dataclass
from types import SimpleNamespace

import numpy as np
import pytest

from vidsum.domain import FloatArray, Image
from vidsum.features import ClipExtractor, FeatureExtractor, SiglipExtractor
from vidsum.settings import PipelineSettings


@dataclass
class _StubTensor:
    array: FloatArray
    device: str = "cpu"

    def to(self, device: str) -> _StubTensor:
        return _StubTensor(self.array, device=device)

    def detach(self) -> _StubTensor:
        return self

    def cpu(self) -> _StubTensor:
        return self

    def numpy(self) -> FloatArray:
        return self.array


class _StubOpenClipRuntime:
    """Mô phỏng tối thiểu torch + open_clip + PIL.Image để kiểm thử nhanh không cần GPU/weights."""

    def __init__(self, dim: int = 8) -> None:
        self.dim = dim
        self.create_calls = 0
        self.tokenizer_calls = 0

    def install(self, monkeypatch: pytest.MonkeyPatch) -> None:
        real_import = importlib.import_module
        modules = {
            "torch": self._make_torch(),
            "open_clip": self._make_open_clip(),
            "PIL.Image": SimpleNamespace(fromarray=lambda img: np.asarray(img, dtype=np.uint8)),
        }

        def fake_import(name: str, package: str | None = None) -> object:
            if name in modules:
                return modules[name]
            return real_import(name, package)

        monkeypatch.setattr(importlib, "import_module", fake_import)

    def _make_torch(self) -> object:
        @contextmanager
        def no_grad() -> Iterator[None]:
            yield

        def stack(tensors: Sequence[_StubTensor], dim: int = 0) -> _StubTensor:
            _ = dim
            stacked = np.stack([tensor.array for tensor in tensors], axis=0)
            return _StubTensor(stacked)

        return SimpleNamespace(
            cuda=SimpleNamespace(is_available=lambda: False),
            stack=stack,
            no_grad=no_grad,
        )

    def _make_open_clip(self) -> object:
        runtime = self

        class StubModel:
            def eval(self) -> StubModel:
                return self

            def encode_image(self, batch: _StubTensor) -> _StubTensor:
                means = batch.array.mean(axis=(1, 2))  # (N, 3)
                cols = [means[:, col % 3] + float(col + 1) for col in range(runtime.dim)]
                return _StubTensor(np.stack(cols, axis=1))

            def encode_text(self, tokens: _StubTensor) -> _StubTensor:
                base = float(tokens.array.sum())
                vec = np.array(
                    [[base + float(col + 1) * 2.0 for col in range(runtime.dim)]],
                    dtype=np.float64,
                )
                return _StubTensor(vec)

        def create_model_and_transforms(
            model_name: str,
            *,
            pretrained: str | None = None,
            device: str = "cpu",
        ) -> tuple[StubModel, None, object]:
            _ = (model_name, pretrained, device)
            runtime.create_calls += 1

            def preprocess(pil_arr: object) -> _StubTensor:
                return _StubTensor(np.asarray(pil_arr, dtype=np.float64) + 1.0)

            return StubModel(), None, preprocess

        def get_tokenizer(model_name: str) -> object:
            _ = model_name
            runtime.tokenizer_calls += 1
            return lambda texts: _StubTensor(
                np.array([[float(len(t) + 1) for t in texts]], dtype=np.float64)
            )

        return SimpleNamespace(
            create_model_and_transforms=create_model_and_transforms,
            get_tokenizer=get_tokenizer,
        )


@pytest.mark.parametrize(
    "extractor_factory",
    [
        ClipExtractor,
        SiglipExtractor,
    ],
)
def test_extractors_encode_images_and_text_in_same_l2_space_with_lazy_single_load(
    monkeypatch: pytest.MonkeyPatch,
    extractor_factory: Callable[[], FeatureExtractor],
) -> None:
    stub = _StubOpenClipRuntime(dim=8)
    stub.install(monkeypatch)
    extractor = extractor_factory()
    images: list[Image] = [
        np.full((12, 16, 3), 20, dtype=np.uint8),
        np.full((12, 16, 3), 180, dtype=np.uint8),
    ]

    assert stub.create_calls == 0
    empty_features = extractor.encode_images([])
    image_features = extractor.encode_images(images)
    text_vector = extractor.encode_text("xe tải công trường")

    assert stub.create_calls == 1
    assert image_features.shape == (2, 8)
    assert text_vector.shape == (8,)
    assert empty_features.shape == (0, 8)
    np.testing.assert_allclose(np.linalg.norm(image_features, axis=1), np.ones(2), atol=1e-6)
    np.testing.assert_allclose(np.linalg.norm(text_vector), 1.0, atol=1e-6)


def test_encode_images_does_not_load_tokenizer(monkeypatch: pytest.MonkeyPatch) -> None:
    # SigLIP cần `transformers` cho tokenizer; mã hóa ảnh không được kéo phụ thuộc đó vào.
    stub = _StubOpenClipRuntime(dim=8)
    stub.install(monkeypatch)
    extractor = SiglipExtractor()

    extractor.encode_images([np.full((12, 16, 3), 20, dtype=np.uint8)])
    assert stub.tokenizer_calls == 0

    extractor.encode_text("xe tải")
    extractor.encode_text("người")
    assert stub.tokenizer_calls == 1


def test_siglip_hf_hub_model_omits_pretrained_suffix_in_name() -> None:
    extractor = SiglipExtractor(model_name="hf-hub:timm/ViT-B-16-SigLIP")
    assert extractor.pretrained is None
    assert extractor.name == "siglip:hf-hub:timm/ViT-B-16-SigLIP"


def test_extractor_raises_helpful_import_error_when_extra_features_missing(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def missing_import(name: str, package: str | None = None) -> object:
        _ = package
        raise ModuleNotFoundError(f"No module named {name!r}")

    monkeypatch.setattr(importlib, "import_module", missing_import)
    extractor = ClipExtractor()
    frame = np.zeros((8, 8, 3), dtype=np.uint8)

    with pytest.raises(ImportError, match="extra 'features'"):
        extractor.encode_images([frame])


@pytest.mark.parametrize(
    "bad_image",
    [
        np.zeros((8, 8), dtype=np.uint8),
        np.zeros((8, 8, 4), dtype=np.uint8),
        np.zeros((8, 8, 3), dtype=np.float32),
        np.zeros((0, 8, 3), dtype=np.uint8),
    ],
)
def test_extractor_validates_rgb_uint8_image_contract(bad_image: Image) -> None:
    extractor = ClipExtractor()
    with pytest.raises(ValueError, match="Ảnh thứ 0"):
        extractor.encode_images([bad_image])


@pytest.mark.parametrize("bad_text", ["", "   "])
def test_extractor_rejects_blank_text_query(bad_text: str) -> None:
    extractor = SiglipExtractor()
    with pytest.raises(ValueError, match="text"):
        extractor.encode_text(bad_text)


@pytest.mark.parametrize(
    ("model_name", "pretrained", "device"),
    [
        ("", "openai", None),
        ("ViT-B-32", "   ", None),
        ("ViT-B-32", "openai", "  "),
    ],
)
def test_extractor_rejects_blank_configuration(
    model_name: str,
    pretrained: str | None,
    device: str | None,
) -> None:
    with pytest.raises(ValueError, match="không được"):
        ClipExtractor(model_name=model_name, pretrained=pretrained, device=device)


def test_clip_extractor_default_uses_quickgelu_matching_openai_weights() -> None:
    extractor = ClipExtractor()
    settings = PipelineSettings()

    assert extractor.model_name == "ViT-B-32-quickgelu"
    assert extractor.pretrained == "openai"
    assert extractor.name == "clip:ViT-B-32-quickgelu/openai"
    assert extractor.model_name == settings.model_name


@pytest.mark.slow
@pytest.mark.parametrize(
    "extractor_cls",
    [ClipExtractor, SiglipExtractor],
)
def test_real_open_clip_extractors_produce_l2_normalized_embeddings(
    extractor_cls: type[ClipExtractor] | type[SiglipExtractor],
) -> None:
    """Tiêu chí 8 (slow): chạy model thật khi có extra `features` và weights."""
    pytest.importorskip("torch")
    pytest.importorskip("open_clip")

    extractor = extractor_cls(device="cpu")
    red_frame = np.zeros((64, 64, 3), dtype=np.uint8)
    red_frame[:, :, 0] = 255
    blue_frame = np.zeros((64, 64, 3), dtype=np.uint8)
    blue_frame[:, :, 2] = 255

    image_features = extractor.encode_images([red_frame, blue_frame])
    text_feature = extractor.encode_text("a solid red image")

    assert image_features.ndim == 2
    assert image_features.shape[0] == 2
    assert text_feature.shape == (image_features.shape[1],)
    np.testing.assert_allclose(np.linalg.norm(image_features, axis=1), np.ones(2), atol=1e-6)
    np.testing.assert_allclose(np.linalg.norm(text_feature), 1.0, atol=1e-6)
