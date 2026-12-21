# Hợp đồng API (khung)

Mức hiện tại: **danh sách endpoint**. Schema request/response chi tiết viết ngay trước khi làm
story tương ứng (ngày 8). Sau khi cài, OpenAPI do FastAPI sinh tại `/docs` là nguồn chính xác nhất;
file này giữ phần quyết định thiết kế.

## Quy ước chung

- Tiền tố phiên bản: `/v1`. Thay đổi phá tương thích thì tăng lên `/v2`.
- Xác thực: header `X-API-Key` (US-18). Riêng `/health` không cần.
- Định danh dạng UUID.
- Lỗi trả về cùng một dạng (chi tiết `TBD`), ví dụ:
  `{"error": {"code": "video_too_large", "message": "..."}}`.
- Xử lý video là **bất đồng bộ**: tạo job xong trả về ngay, không chờ xử lý trong request
  (xem [ADR 0002](../adr/0002-stack-san-pham-postgres-docker-compose.md)).

**Khác với README:** README mô tả một lệnh `POST /v1/summarize {video, k, query}`. Ở đây tách thành
hai bước (upload, rồi tạo job) để: upload lớn không phải gửi lại khi đổi K hoặc truy vấn (US-19),
và tận dụng cache đặc trưng theo video.

## Endpoint

| Method | Đường dẫn | Mục đích | Story | Trạng thái |
|---|---|---|---|---|
| GET | `/health` | Kiểm tra API và kết nối DB | US-23 | done |
| POST | `/v1/videos` | Upload video (multipart), trả `video_id`. Video trùng hash thì trả lại `video_id` cũ | US-12 | todo |
| GET | `/v1/videos/{video_id}` | Thông tin video (thời lượng, số khung đã lấy mẫu) | US-12 | todo |
| DELETE | `/v1/videos/{video_id}` | Xóa video và dữ liệu liên quan | NFR-10 | Could |
| POST | `/v1/summarize` | Tạo job `{video_id, k, query?, lam?, method?}`, trả `job_id` với trạng thái `queued` | US-13 | todo |
| GET | `/v1/jobs/{job_id}` | Trạng thái, tiến độ; khi `done` thì kèm danh sách khung (rank, mốc thời gian, ảnh thu nhỏ, lợi ích biên, giải thích) | US-13, US-05 | todo |
| GET | `/v1/jobs/{job_id}/events` | Tiến độ thời gian thực qua SSE | US-15 | todo |
| GET | `/v1/jobs/{job_id}/download?format=zip\|json` | Tải kết quả | US-16 | todo |

## Mã lỗi dự kiến

| HTTP | Khi nào |
|---|---|
| 401 | Thiếu hoặc sai API key |
| 404 | Không tìm thấy video hoặc job |
| 413 | File vượt giới hạn dung lượng (NFR-04) |
| 415 | Định dạng video không hỗ trợ (NFR-06) |
| 422 | Tham số không hợp lệ (k ≤ 0, λ ngoài [0, 1], ...) |
| 409 | Lấy kết quả khi job chưa xong |
