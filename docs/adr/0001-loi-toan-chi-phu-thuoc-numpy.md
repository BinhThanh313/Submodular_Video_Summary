# 0001. Lõi toán chỉ phụ thuộc numpy

- **Ngày:** 2026-12-21
- **Trạng thái:** Chấp nhận

## Bối cảnh

Hàm mục tiêu và Greedy là phần cần kiểm chứng kỹ nhất (property test, so với nghiệm vét cạn),
nhưng phần trích đặc trưng cần torch, open_clip và GPU, cài rất nặng và chậm trên CI.

## Các phương án

1. Một package phẳng, import torch ở mọi nơi.
2. Tách lõi (`domain`, `objectives`, `optimizers`) chỉ dùng numpy; thư viện nặng là extra tùy chọn.

## Quyết định

Chọn phương án 2. Dùng src layout (`src/vidsum`), thư viện nặng khai báo trong
`[project.optional-dependencies]` và chỉ import bên trong module cài đặt cụ thể.

## Hệ quả

- CI chỉ cài numpy + công cụ dev, chạy toàn bộ test lõi trong vài giây, không cần GPU.
- Lõi có thể tái dùng cho bài toán khác (chọn ảnh, chọn dữ liệu) mà không kéo theo torch.
- Phải giữ kỷ luật import; quy tắc này ghi trong `AGENTS.md` mục 3.
