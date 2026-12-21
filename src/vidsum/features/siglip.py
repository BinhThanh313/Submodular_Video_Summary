"""Bộ trích đặc trưng SigLIP qua open_clip (thuộc extra `features`)."""

from __future__ import annotations

from collections.abc import Sequence

from vidsum.domain import FloatArray, Image
from vidsum.features._open_clip import OpenClipEncoder

DEFAULT_SIGLIP_MODEL = "ViT-B-16-SigLIP"
DEFAULT_SIGLIP_PRETRAINED = "webli"


class SiglipExtractor:
    """Trích đặc trưng ảnh và chữ bằng mô hình SigLIP qua `open_clip`.

    Thư viện nặng (`torch`, `open_clip`) chỉ được nạp ở lần gọi `encode_images` hoặc
    `encode_text` đầu tiên. Đầu ra luôn được chuẩn hóa L2 (`v / ||v||_2`) ở độ chính xác
    `float64`: `encode_images` trả ma trận `(N, D)`, `encode_text` trả vector `(D,)` trong
    cùng không gian nhúng.
    """

    def __init__(
        self,
        model_name: str = DEFAULT_SIGLIP_MODEL,
        *,
        pretrained: str | None = DEFAULT_SIGLIP_PRETRAINED,
        device: str | None = None,
    ) -> None:
        """Cấu hình kiến trúc SigLIP (`model_name`), bộ trọng số (`pretrained`) và thiết bị."""
        self._encoder = OpenClipEncoder(
            model_name=model_name,
            pretrained=pretrained,
            device=device,
        )
        self.name: str = self._encoder.format_name("siglip")

    @property
    def model_name(self) -> str:
        """Tên kiến trúc SigLIP trong `open_clip` (ví dụ `ViT-B-16-SigLIP`)."""
        return self._encoder.model_name

    @property
    def pretrained(self) -> str | None:
        """Nhãn trọng số huấn luyện sẵn (ví dụ `webli`)."""
        return self._encoder.pretrained

    @property
    def device(self) -> str | None:
        """Thiết bị chỉ định (`'cpu'`, `'cuda'`) hoặc `None` để tự phát hiện khi nạp."""
        return self._encoder.device

    def encode_images(self, images: Sequence[Image]) -> FloatArray:
        """Mã hóa `N` ảnh RGB `uint8` shape `(H, W, 3)` thành ma trận `(N, D)` chuẩn hóa L2."""
        return self._encoder.encode_images(images)

    def encode_text(self, text: str) -> FloatArray:
        """Mã hóa câu truy vấn `text` thành vector `(D,)` chuẩn hóa L2 cùng không gian với ảnh."""
        return self._encoder.encode_text(text)
