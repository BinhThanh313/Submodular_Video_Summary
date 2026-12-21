# 0003. Image worker dùng torch bản CPU

- **Ngày:** 2026-12-21
- **Trạng thái:** Chấp nhận (image `worker` mặc định vẫn CPU; GPU tùy chọn bổ sung ở [ADR 0005](0005-worker-gpu-tuy-chon.md))

## Bối cảnh

Worker cần `torch` và `open_clip` để trích đặc trưng CLIP (US-02, US-13). Trên Linux, bản `torch`
mặc định trên PyPI kéo theo các gói CUDA (`nvidia-*`), làm image nặng nhiều GB. Docker Desktop trên
máy phát triển không có GPU cho container nếu chưa cài NVIDIA Container Toolkit. Máy mục tiêu của
dự án (thực tập, demo) chủ yếu chạy CPU. Đã đo trên CPU: 270 khung trong 98,5 giây (một video,
gồm nạp mô hình), nên CPU dùng được cho video ngắn đến vừa.

## Các phương án

1. **torch CPU** từ chỉ mục `download.pytorch.org/whl/cpu`, chỉ áp dụng cho Linux (image Docker).
   Máy Windows của lập trình viên vẫn dùng PyPI như trước.
2. torch mặc định của PyPI (CUDA) trong image: nặng, không dùng được nếu máy không có GPU.
3. Hai image (CPU và GPU) ngay bây giờ: thêm việc bảo trì khi chưa có số đo GPU.

## Quyết định

Chọn phương án 1. Khai báo trong `pyproject.toml` (`[tool.uv.sources]`) để `uv.lock` ghi đúng
nguồn, không dùng lệnh cài đè trong Dockerfile. GPU để sau, khi có số đo cho thấy CPU không đủ
(NFR-01 trong `docs/product/nfr.md`).

## Hệ quả

- Image worker nhỏ hơn nhiều so với bản CUDA, build được ở mọi máy.
- Thời gian xử lý bị chặn bởi CPU. Nếu NFR-01 không đạt thì mở ADR mới cho image GPU.
- Trọng số CLIP tải từ HuggingFace ở job đầu tiên; compose giữ cache trong volume để các lần sau
  không tải lại.
