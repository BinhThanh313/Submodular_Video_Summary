# 0005. Worker GPU là tùy chọn, chọn bằng extra `cuda` và lớp phủ compose

- **Ngày:** 2026-12-21
- **Trạng thái:** Chấp nhận (bổ sung cho ADR 0003, không thay thế)

## Bối cảnh

ADR 0003 chọn torch CPU cho image worker và hẹn mở ADR mới khi có số đo cho thấy CPU không đủ.
Đã đo trích đặc trưng CLIP ViT-B-32-quickgelu (openai), batch 32, trên 270 khung thật (1 khung/giây
từ video UT Egocentric P03, 480x320), trung vị 3 lần, chỉ tính bước mã hóa (không tính nạp mô hình):

| Thiết bị | Thời gian 270 khung | Tốc độ | VRAM đỉnh |
|---|---|---|---|
| CPU (máy phát triển) | 11,77 giây | 22,9 khung/giây | không áp dụng |
| GPU RTX 3050 Laptop 6 GB | 1,42 giây | 190 khung/giây | 715 MB |

GPU nhanh hơn khoảng 8,3 lần. Đặc trưng CPU và GPU khớp nhau (cosine thấp nhất 0,99992), nên cache
đặc trưng dùng chung được giữa hai chế độ. Con số này mới là bước mã hóa; chưa đo giải mã video và
bước chọn khung (numpy, chạy CPU nên GPU không giúp được).

Đã kiểm chứng trong container `worker-gpu` (compose có lớp phủ GPU, cùng RTX 3050 Laptop): `torch
2.11.0+cu128`, `torch.cuda.is_available()` là `True`. Mã hóa 64 khung 320x240 ngẫu nhiên: GPU 0,39
giây (VRAM đỉnh 814 MB) so với CPU 2,91 giây, nhanh hơn khoảng 7,5 lần. Một job thật qua API (video
60 giây lấy mẫu 60 khung, k=5, cache đặc trưng trống) hoàn tất trạng thái `done` sau 13,9 giây, gồm cả nạp
mô hình.

## Các phương án

1. **Image `worker-gpu` riêng và lớp phủ compose**; torch chọn bằng extra `cpu` hoặc `cuda` (loại trừ
   nhau, khai báo bằng `[tool.uv] conflicts`). `docker compose up` mặc định vẫn chạy CPU.
2. Chỉ một image CUDA cho mọi máy: máy không có GPU vẫn phải tải hàng GB gói CUDA, mất tính "dựng bằng
   một lệnh trên mọi máy" của US-23.
3. Lệnh cài đè torch trong Dockerfile: dễ lệch với `uv.lock`, ADR 0003 đã loại.

## Quyết định

Chọn phương án 1. CUDA 12.8 (chỉ mục `cu128`) vì đã chạy được trên driver hiện có. Lớp phủ
`docker-compose.gpu.yml` đổi target của worker sang `worker-gpu` và xin một GPU NVIDIA. Trên máy phát
triển có GPU: `uv sync --extra pipeline --extra cuda`. `ClipExtractor` tự chọn `cuda` khi khả dụng.

## Hệ quả

- `uv.lock` có hai bản torch cho Linux: `2.16.0+cpu` (extra `cpu`) và `2.11.0+cu128` (extra `cuda`),
  vì chỉ mục `cu128` chưa có bản 2.16. Kết quả khớp trong dung sai nêu trên.
- Image `worker-gpu` nặng hơn nhiều so với bản CPU (gói `nvidia-*` đi kèm torch).
- Số đo NFR phải ghi rõ chế độ (CPU hay GPU và tên GPU), vì người dùng khác có thể không có GPU.
- Nếu sau này GPU không còn là nút thắt, bước giải mã video hoặc chọn khung mới là chỗ cần tối ưu.
