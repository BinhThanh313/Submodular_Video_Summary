"""Bộ mã hóa dùng chung qua composition cho các mô hình open_clip (CLIP, SigLIP)."""

from __future__ import annotations

import importlib
from collections.abc import Callable, Sequence
from contextlib import AbstractContextManager
from dataclasses import dataclass
from typing import Any, Protocol, cast

import numpy as np
from numpy.typing import NDArray

from vidsum.domain import FloatArray, Image
from vidsum.features._l2 import normalize_l2_rows, normalize_l2_vector

_RGB_CHANNELS = 3
_PROBE_TEXT = "frame"


class _CpuBuffer(Protocol):
    def numpy(self) -> NDArray[np.floating[Any]]: ...


class _TensorLike(Protocol):
    def to(self, device: str) -> _TensorLike: ...

    def detach(self) -> _TensorLike: ...

    def cpu(self) -> _CpuBuffer: ...


class _CudaNamespace(Protocol):
    def is_available(self) -> bool: ...


class _TorchModule(Protocol):
    cuda: _CudaNamespace

    def stack(self, tensors: Sequence[_TensorLike], dim: int = 0) -> _TensorLike: ...

    def no_grad(self) -> AbstractContextManager[object]: ...


class _OpenClipModel(Protocol):
    def eval(self) -> object: ...

    def encode_image(self, image: _TensorLike) -> _TensorLike: ...

    def encode_text(self, text: _TensorLike) -> _TensorLike: ...


class _OpenClipModule(Protocol):
    def create_model_and_transforms(
        self,
        model_name: str,
        *,
        pretrained: str | None = None,
        device: str = "cpu",
    ) -> tuple[_OpenClipModel, object, Callable[[object], _TensorLike]]: ...

    def get_tokenizer(self, model_name: str) -> Callable[[Sequence[str]], _TensorLike]: ...


class _PilImageModule(Protocol):
    def fromarray(self, obj: Image) -> object: ...


@dataclass(frozen=True)
class _LoadedRuntime:
    torch_mod: _TorchModule
    pil_image_mod: _PilImageModule
    model: _OpenClipModel
    preprocess: Callable[[object], _TensorLike]
    open_clip_mod: _OpenClipModule
    device: str


class OpenClipEncoder:
    """Thành phần nội bộ đóng gói nạp lười `torch` + `open_clip` và mã hóa ảnh/chữ chuẩn hóa L2."""

    def __init__(
        self,
        *,
        model_name: str,
        pretrained: str | None,
        device: str | None,
    ) -> None:
        if not model_name or not model_name.strip():
            raise ValueError("model_name không được rỗng; hãy truyền tên kiến trúc open_clip")
        if pretrained is not None and not pretrained.strip():
            raise ValueError(
                "pretrained không được là chuỗi rỗng; hãy truyền tên weights hoặc None"
            )
        if device is not None and not device.strip():
            raise ValueError("device không được là chuỗi rỗng; hãy truyền 'cpu', 'cuda' hoặc None")
        self.model_name = model_name.strip()
        cleaned_pretrained = pretrained.strip() if pretrained is not None else None
        self.pretrained = None if self.model_name.startswith("hf-hub:") else cleaned_pretrained
        self.device = device.strip() if device is not None else None
        self._runtime: _LoadedRuntime | None = None
        # Nạp lười: tokenizer của SigLIP cần `transformers`, mà mã hóa ảnh thì không.
        self._tokenizer: Callable[[Sequence[str]], _TensorLike] | None = None
        self._embedding_dim: int | None = None

    def format_name(self, backend_prefix: str) -> str:
        """Tạo định danh đầy đủ `<backend>:<model>[/<pretrained>]` dùng cho khóa cache."""
        if self.pretrained is None:
            return f"{backend_prefix}:{self.model_name}"
        return f"{backend_prefix}:{self.model_name}/{self.pretrained}"

    def encode_images(self, images: Sequence[Image]) -> FloatArray:
        """Mã hóa dãy ảnh RGB uint8 `(H, W, 3)` thành ma trận `(N, D)` chuẩn hóa L2."""
        for idx, image in enumerate(images):
            _validate_rgb_image(image, idx)

        runtime = self._ensure_loaded()
        if not images:
            dim = self._resolve_embedding_dim()
            return np.empty((0, dim), dtype=np.float64)

        tensors = [runtime.preprocess(runtime.pil_image_mod.fromarray(image)) for image in images]
        batch = runtime.torch_mod.stack(tensors, dim=0).to(runtime.device)
        with runtime.torch_mod.no_grad():
            encoded = runtime.model.encode_image(batch)
        raw = np.asarray(encoded.detach().cpu().numpy(), dtype=np.float64)
        normalized = normalize_l2_rows(raw)
        self._embedding_dim = int(normalized.shape[1])
        return normalized

    def encode_text(self, text: str) -> FloatArray:
        """Mã hóa câu truy vấn thành vector `(D,)` chuẩn hóa L2 cùng không gian với ảnh."""
        if not isinstance(text, str) or not text.strip():
            raise ValueError("text truy vấn không được rỗng; hãy truyền chuỗi có nội dung")
        runtime = self._ensure_loaded()
        tokens = self._ensure_tokenizer(runtime)([text]).to(runtime.device)
        with runtime.torch_mod.no_grad():
            encoded = runtime.model.encode_text(tokens)
        raw = np.asarray(encoded.detach().cpu().numpy(), dtype=np.float64).reshape(-1)
        normalized = normalize_l2_vector(raw)
        self._embedding_dim = int(normalized.shape[0])
        return normalized

    def _resolve_embedding_dim(self) -> int:
        if self._embedding_dim is None:
            probe = self.encode_text(_PROBE_TEXT)
            self._embedding_dim = int(probe.shape[0])
        return self._embedding_dim

    def _ensure_tokenizer(self, runtime: _LoadedRuntime) -> Callable[[Sequence[str]], _TensorLike]:
        if self._tokenizer is None:
            self._tokenizer = runtime.open_clip_mod.get_tokenizer(self.model_name)
        return self._tokenizer

    def _ensure_loaded(self) -> _LoadedRuntime:
        if self._runtime is not None:
            return self._runtime

        torch_mod, open_clip_mod, pil_image_mod = _import_dependencies()
        resolved_device = (
            self.device
            if self.device is not None
            else ("cuda" if torch_mod.cuda.is_available() else "cpu")
        )
        effective_pretrained = None if self.model_name.startswith("hf-hub:") else self.pretrained
        model, _, preprocess = open_clip_mod.create_model_and_transforms(
            self.model_name,
            pretrained=effective_pretrained,
            device=resolved_device,
        )
        model.eval()
        self._runtime = _LoadedRuntime(
            torch_mod=torch_mod,
            pil_image_mod=pil_image_mod,
            model=model,
            preprocess=preprocess,
            open_clip_mod=open_clip_mod,
            device=resolved_device,
        )
        return self._runtime


def _import_dependencies() -> tuple[_TorchModule, _OpenClipModule, _PilImageModule]:
    try:
        torch_mod = cast("_TorchModule", importlib.import_module("torch"))
        open_clip_mod = cast("_OpenClipModule", importlib.import_module("open_clip"))
        pil_image_mod = cast("_PilImageModule", importlib.import_module("PIL.Image"))
    except ModuleNotFoundError as exc:
        raise ImportError(
            "Thiếu thư viện của extra 'features' (torch, open_clip_torch, pillow); "
            "hãy cài bằng lệnh: uv sync --extra features"
        ) from exc
    return torch_mod, open_clip_mod, pil_image_mod


def _validate_rgb_image(image: Image, index: int) -> None:
    if not isinstance(image, np.ndarray) or image.dtype != np.uint8:
        raise ValueError(
            f"Ảnh thứ {index} phải là numpy.ndarray kiểu uint8; nhận {type(image).__name__}"
        )
    if image.ndim != 3 or image.shape[2] != _RGB_CHANNELS:
        raise ValueError(
            f"Ảnh thứ {index} phải có shape (H, W, 3) thứ tự kênh RGB; nhận {image.shape}"
        )
    if image.shape[0] == 0 or image.shape[1] == 0:
        raise ValueError(f"Ảnh thứ {index} có kích thước rỗng {image.shape}; cần H > 0 và W > 0")
