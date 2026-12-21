# 0002. Stack sản phẩm: Postgres + Redis/arq + MinIO, chạy bằng docker compose

- **Ngày:** 2026-12-21
- **Trạng thái:** Chấp nhận

## Bối cảnh

Mục tiêu là ra được sản phẩm dùng được (web app + API dùng chung), không chỉ notebook.
Xử lý một video dài mất vài phút (cắt khung, trích đặc trưng CLIP), nên không thể xử lý
trong vòng đời một HTTP request. Cần lưu metadata, trạng thái job, kết quả, và file lớn.

## Các phương án

1. SQLite + thư mục cục bộ + `BackgroundTasks` của FastAPI: nhanh dựng, nhưng không scale,
   mất job khi API restart, không tách được API nhẹ với worker nặng.
2. **Postgres + Redis/arq + MinIO, docker compose từ đầu.**
3. Postgres + Celery + RabbitMQ: mạnh nhưng quá nặng cho quy mô dự án.

## Quyết định

Chọn phương án 2:

| Thành phần | Công nghệ |
|---|---|
| Metadata, job, kết quả | PostgreSQL 16, SQLAlchemy 2, Alembic |
| File lớn (video, khung, `.npy`) | MinIO (API S3) qua `BlobStore`; lên cloud đổi sang S3 không sửa code |
| Hàng đợi job | Redis + arq (async, nhẹ, hợp FastAPI) |
| API / worker | Hai target của cùng một Dockerfile; worker cài thêm ffmpeg, opencv, (sau) torch |

Chưa dùng pgvector: đặc trưng chỉ dùng trong phạm vi một video, lưu `.npy` trên MinIO là đủ.
Xem lại khi có tính năng tìm khung xuyên nhiều video.

## Hệ quả

- `docker compose up --build` dựng đủ hệ thống; service `migrate` chạy `alembic upgrade head` trước API/worker.
- Model dùng kiểu trung lập (Uuid, JSON->JSONB) để test unit chạy trên SQLite; CI chạy migration
  lên/xuống/`alembic check` trên Postgres thật.
- Repository không commit; handler/worker quyết định transaction.
- Tốn khoảng 1–1,5 ngày hạ tầng trong kế hoạch 10 ngày. Lõi toán không bị ảnh hưởng (ADR 0001).
