# Hợp đồng API

Mức hiện tại: **đã chốt schema cho `/health`, US-12 và US-13**. Sau khi cài, OpenAPI do FastAPI
sinh tại `/docs` là nguồn chính xác nhất; file này giữ phần quyết định thiết kế và hợp đồng ổn định.

## Quy ước chung

- Tiền tố phiên bản: `/v1`. Thay đổi phá tương thích thì tăng lên `/v2`.
- Xác thực: header `X-API-Key` (US-18). Riêng `/health` không cần.
- Định danh dạng UUID.
- Mọi lỗi đều trả về cùng một dạng (thông báo tiếng Việt):
  ```json
  {
    "error": {
      "code": "video_too_large",
      "message": "File vượt quá giới hạn dung lượng tối đa 2048 MB"
    }
  }
  ```
- Xử lý video là **bất đồng bộ**: tạo job xong trả về ngay (`202 Accepted`), không chờ xử lý trong
  request (xem [ADR 0002](../adr/0002-stack-san-pham-postgres-docker-compose.md)).

**Khác với README:** README mô tả một lệnh `POST /v1/summarize {video, k, query}`. Ở đây tách thành
hai bước (upload, rồi tạo job) để: upload lớn không phải gửi lại khi đổi K hoặc truy vấn (US-19),
và tận dụng cache đặc trưng theo video.

## Endpoint

| Method | Đường dẫn | Mục đích | Story | Trạng thái |
|---|---|---|---|---|
| GET | `/health` | Kiểm tra API và kết nối DB | US-23 | done |
| POST | `/v1/videos` | Upload video (multipart), trả `video_id`. Video trùng hash thì trả lại `video_id` cũ | US-12 | done |
| GET | `/v1/videos/{video_id}` | Thông tin video (thời lượng, số khung đã lấy mẫu) | US-12 | done |
| DELETE | `/v1/videos/{video_id}` | Xóa video và dữ liệu liên quan | NFR-10 | Could |
| POST | `/v1/summarize` | Tạo job `{video_id, k, query?, lam?, method?}`, trả `job_id` với trạng thái `queued` | US-13 | done |
| GET | `/v1/jobs/{job_id}` | Trạng thái, tiến độ; khi `done` thì kèm danh sách khung (`rank`, `frame_index`, `timestamp_s`, `gain`), `objective_value`, `runtime_ms` | US-13, US-05 | done |
| GET | `/v1/jobs/{job_id}/events` | Tiến độ thời gian thực qua SSE | US-15 | todo |
| GET | `/v1/jobs/{job_id}/download?format=zip\|json` | Tải kết quả | US-16 | todo |

## Chi tiết schema request / response

### `POST /v1/videos` (US-12)

- Content-Type: `multipart/form-data`, trường `file` (bắt buộc).
- Đuôi file hỗ trợ: `.mp4`, `.mkv`, `.avi`, `.mov`; MIME hợp lệ là `video/*`, `application/octet-stream` hoặc bỏ trống.
- Upload đọc theo luồng từng khối 1 MiB, tính SHA-256 trên nội dung và chặn ngay khi vượt `Settings.max_upload_mb`.
- Tên file được chuẩn hóa chỉ giữ basename và key lưu trong `BlobStore` có dạng `videos/<sha256><suffix>`.
- Response `201 Created` (file mới) hoặc `200 OK` (nội dung trùng SHA-256 đã tồn tại, không ghi thêm blob):
  ```json
  {
    "video_id": "550e8400-e29b-41d4-a716-446655440000"
  }
  ```
- Lỗi thường gặp: `413` (`video_too_large`), `415` (`unsupported_media_type`), `422` (`empty_video` hoặc `validation_error`).

### `GET /v1/videos/{video_id}` (US-12)

- Response `200 OK` (`duration_s`, `fps_sampled`, `n_frames` có giá trị `null` cho đến khi job đầu tiên cập nhật):
  ```json
  {
    "video_id": "550e8400-e29b-41d4-a716-446655440000",
    "filename": "camera.mp4",
    "sha256": "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855",
    "duration_s": null,
    "fps_sampled": null,
    "n_frames": null,
    "created_at": "2026-12-21T08:00:00Z"
  }
  ```
- Lỗi thường gặp: `404` (`video_not_found`), `422` (`validation_error` khi UUID sai định dạng).

### `POST /v1/summarize` (US-13)

- Request JSON:
  - `video_id` (UUID, bắt buộc)
  - `k` (int `> 0`, bắt buộc)
  - `query` (str hoặc `null`, tùy chọn)
  - `lam` (float thuộc `[0, 1]` hoặc `null`, tùy chọn; bỏ trống thì dùng `Settings.query_weight`)
  - `method` (str, mặc định `"submodular"`)
  ```json
  {
    "video_id": "550e8400-e29b-41d4-a716-446655440000",
    "k": 10,
    "query": "xe tải",
    "lam": 0.3
  }
  ```
- Response `202 Accepted` (đã tạo dòng trong `jobs` và đẩy `job_id` vào hàng đợi đúng một lần):
  ```json
  {
    "job_id": "7c9e6679-7425-40de-944b-e07fc1f90ae7",
    "status": "queued"
  }
  ```
- Lỗi thường gặp: `404` (`video_not_found`), `422` (`validation_error` khi `k <= 0` hoặc `lam` ngoài `[0, 1]`).

### `GET /v1/jobs/{job_id}` (US-13)

- Khi `status` là `queued` hoặc `running` (`200 OK`): trả `status`, `progress` và thông số job; **không** có trường `frames`, `objective_value`, `runtime_ms`, `error`.
  ```json
  {
    "job_id": "7c9e6679-7425-40de-944b-e07fc1f90ae7",
    "video_id": "550e8400-e29b-41d4-a716-446655440000",
    "status": "running",
    "progress": 0.4,
    "k": 10,
    "lam": 0.3,
    "method": "submodular",
    "created_at": "2026-12-21T08:00:00Z",
    "started_at": "2026-12-21T08:00:01Z"
  }
  ```
- Khi `status` là `done` (`200 OK`): kèm `objective_value` (bằng tổng `gains`), `runtime_ms` và `frames` sắp theo `rank`.
  ```json
  {
    "job_id": "7c9e6679-7425-40de-944b-e07fc1f90ae7",
    "video_id": "550e8400-e29b-41d4-a716-446655440000",
    "status": "done",
    "progress": 1.0,
    "k": 10,
    "lam": 0.3,
    "method": "submodular",
    "created_at": "2026-12-21T08:00:00Z",
    "started_at": "2026-12-21T08:00:01Z",
    "finished_at": "2026-12-21T08:00:05Z",
    "objective_value": 0.92,
    "runtime_ms": 4012,
    "frames": [
      {"rank": 0, "frame_index": 12, "timestamp_s": 12.0, "gain": 0.61},
      {"rank": 1, "frame_index": 45, "timestamp_s": 45.0, "gain": 0.31}
    ]
  }
  ```
- Khi `status` là `failed` (`200 OK`): kèm trường `error`, không có `frames`.
- Lỗi thường gặp: `404` (`job_not_found`), `422` (`validation_error`).

## Mã lỗi

| HTTP | Code | Khi nào |
|---|---|---|
| 401 | `unauthorized` | Thiếu hoặc sai API key (US-18) |
| 404 | `video_not_found` / `job_not_found` | Không tìm thấy video hoặc job |
| 409 | `conflict` | Lấy kết quả khi job chưa xong |
| 413 | `video_too_large` | File vượt giới hạn dung lượng (NFR-04) |
| 415 | `unsupported_media_type` | Định dạng video không hỗ trợ (NFR-06) |
| 422 | `validation_error` / `empty_video` | Tham số không hợp lệ (`k <= 0`, `lam` ngoài `[0, 1]`, file rỗng, ...) |
| 500 | `internal_error` | Lỗi máy chủ không mong đợi |
