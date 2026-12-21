"""Bộ giả lập FrameSampler và FeatureExtractor xác định cho kiểm thử đơn vị US-02."""

from __future__ import annotations

import weakref
from collections.abc import Callable, Iterator, Sequence
from pathlib import Path

import numpy as np

from vidsum.domain import FloatArray, Frame, Image, SampledFrame


class FakeFrameSampler:
    """Sampler giả sinh `frame_count` khung theo `fps` mà không đọc codec video thật."""

    def __init__(
        self,
        frame_count: int,
        *,
        fps: float = 2.0,
        image_shape: tuple[int, int, int] = (8, 10, 3),
    ) -> None:
        self.frame_count = frame_count
        self.fps = fps
        self.image_shape = image_shape
        self.call_count = 0
        self.weak_images: list[weakref.ReferenceType[Image]] = []

    def sample(self, path: Path) -> Iterator[SampledFrame]:
        self.call_count += 1
        _ = path
        return self._generate()

    def _generate(self) -> Iterator[SampledFrame]:
        for idx in range(self.frame_count):
            image = np.full(self.image_shape, idx % 251 + 1, dtype=np.uint8)
            self.weak_images.append(weakref.ref(image))
            sampled = SampledFrame(
                frame=Frame(index=idx, timestamp=idx / self.fps),
                image=image,
            )
            del image
            yield sampled
            del sampled


class FakeFeatureExtractor:
    """Extractor giả trả vector xác định từ nội dung ảnh, chưa chuẩn hóa L2 để kiểm đầu ra."""

    def __init__(
        self,
        *,
        dim: int = 4,
        name: str = "fake:vit-tiny",
        on_batch: Callable[[int, Sequence[Image]], None] | None = None,
    ) -> None:
        self.dim = dim
        self.name = name
        self._on_batch = on_batch
        self.batch_sizes: list[int] = []
        self.encode_calls = 0

    def encode_images(self, images: Sequence[Image]) -> FloatArray:
        batch_index = self.encode_calls
        self.encode_calls += 1
        self.batch_sizes.append(len(images))
        if self._on_batch is not None:
            self._on_batch(batch_index, images)

        rows: list[FloatArray] = []
        for image in images:
            base = float(image[0, 0, 0])
            vector = np.array(
                [base + float(col + 1) * 0.5 for col in range(self.dim)],
                dtype=np.float64,
            )
            rows.append(vector)
        if not rows:
            return np.empty((0, self.dim), dtype=np.float64)
        return np.vstack(rows)

    def encode_text(self, text: str) -> FloatArray:
        seed = sum(ord(ch) for ch in text) + 1
        vector = np.array(
            [float((seed * (col + 1)) % 17 + 1) for col in range(self.dim)],
            dtype=np.float64,
        )
        norm = float(np.linalg.norm(vector))
        normalized: FloatArray = vector / norm
        return normalized
