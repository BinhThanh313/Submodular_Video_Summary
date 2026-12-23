# Hợp đồng API

Dùng ở giai đoạn 2. Tiền tố `/v1`, dữ liệu JSON, thời gian ISO 8601 theo UTC, mốc trong video tính bằng giây.

## 1. Danh sách

| Mã | Phương thức và đường dẫn | Việc | Thành công |
|---|---|---|---|
| E01 | `POST /v1/videos` | Tải video, khai báo nguồn | 201, hoặc 200 nếu đã có |
| E02 | `GET /v1/videos/{id}/file` | Phát video gốc khi duyệt, hỗ trợ `Range` | 200, 206 |
| E03 | `POST /v1/lessons` | Tạo bài, bắt đầu xử lý | 202 |
| E04 | `GET /v1/lessons` | Danh sách bài | 200 |
| E05 | `GET /v1/lessons/{id}` | Toàn bộ nội dung bài và tiến độ | 200 |
| E06 | `GET /v1/lessons/{id}/transcript` | Lời thoại có mốc giây | 200 |
| E07 | `POST /v1/lessons/{id}/runs` | Chạy lại một phần quy trình | 202 |
| E08 | `PATCH /v1/lessons/{id}/objectives/{item_id}` | Sửa mục tiêu | 200 |
| E09 | `PATCH /v1/lessons/{id}/key-points/{item_id}` | Chọn hoặc bỏ ý | 200 |
| E10 | `PATCH /v1/lessons/{id}/scenes/{item_id}` | Sửa cảnh | 200 |
| E11 | `PATCH /v1/lessons/{id}/questions/{item_id}` | Sửa câu hỏi | 200 |
| E12 | `PATCH /v1/lessons/{id}/document-sections/{item_id}` | Sửa mục tài liệu | 200 |
| E13 | `POST /v1/lessons/{id}/regenerate` | Sinh lại một cảnh hoặc câu hỏi (Should) | 202 |
| E14 | `POST /v1/lessons/{id}/submit` | Gửi duyệt | 202 |
| E15 | `POST /v1/lessons/{id}/reviews` | Duyệt hoặc trả lại | 201 |
| E16 | `GET /v1/lessons/{id}/package` | Lấy `lesson.json` | 200 |
| E17 | `GET /v1/lessons/{id}/packages/{version}/files/{name}` | Tải file trong gói | 200, 206 |
| E18 | `GET /v1/published-lessons` | Tìm bài đã duyệt (Should) | 200 |
| E19 | `GET`, `PUT /v1/glossaries/{department}` | Thuật ngữ (Should) | 200 |

E16, E17, E18 dành cho ứng dụng công ty ảo; các endpoint còn lại dành cho giao diện xưởng.

## 2. Lỗi

```json
{ "error": { "code": "missing_sources", "message": "Còn 2 mục chưa có nguồn.", "details": [{ "item_type": "scene", "item_id": "…" }] } }
```

| HTTP | `code` | Khi nào |
|---|---|---|
| 404 | `not_found` | Mã không tồn tại |
| 409 | `revision_conflict` | Bài đã được sửa ở nơi khác |
| 409 | `invalid_status` | Thao tác không hợp với trạng thái hiện tại |
| 409 | `would_overwrite_edits` | Chạy lại sẽ bỏ phần người đã sửa |
| 409 | `missing_sources` | Gửi duyệt khi còn nội dung thiếu nguồn |
| 409 | `video_stale` | Gửi duyệt khi video cũ hơn kịch bản |
| 409 | `objective_without_question` | Gửi duyệt khi có mục tiêu chưa có câu hỏi |
| 409 | `unacknowledged_mismatch` | Duyệt khi còn mục "không khớp" chưa xác nhận |
| 409 | `not_published` | Lấy gói của bài chưa từng duyệt |
| 413 | `video_too_large` | Vượt dung lượng |
| 415 | `unsupported_video` | Không phải MP4 |
| 422 | `validation_error` | Thiếu hoặc sai trường; `details` nêu từng trường |

## 3. Chi tiết

### E01. Tải video

`multipart/form-data`: `file`, `title`, `source_ref` (link hoặc tên người giữ), `license` (`internal`, `permitted`, `cc_by`), `language` (`en`, `vi`…), `subtitles` (SRT hoặc VTT, tùy chọn, Should).

```json
{ "video_id": "0b7e…", "duration_s": 1834.2 }
```

### E03. Tạo bài

```json
{ "video_id": "0b7e…", "title": "Khi production gặp sự cố", "department": "it", "role": "backend", "target_minutes": 4 }
```

Trả `{ "lesson_id": "…", "status": "processing" }`. `target_minutes` là 3, 4 hoặc 5.

### E04. Danh sách

Tham số: `status`, `department`, `q`, `limit` (mặc định 20, tối đa 100), `cursor`.

```json
{ "items": [{ "lesson_id": "…", "title": "…", "status": "draft", "department": "it", "role": "backend", "latest_version": 1, "was_returned": true, "updated_at": "2026-01-05T08:00:00Z" }], "next_cursor": null }
```

### E05. Chi tiết bài

```json
{
  "lesson_id": "…", "title": "…", "status": "draft", "revision": 7, "is_video_stale": false, "latest_version": null,
  "steps": [{ "name": "transcribe", "status": "done", "runtime_ms": 81234, "error": null }],
  "objectives": [{ "id": "…", "position": 1, "content": "…", "is_edited": false }],
  "key_points": [{ "id": "…", "objective_id": "…", "chapter": "…", "content": "…", "quote": "…", "start_s": 754.2, "end_s": 761.8, "is_selected": true }],
  "scenes": [{ "id": "…", "position": 1, "kind": "content", "template": "warning", "visual": {}, "narration": "…", "key_point_ids": ["…"], "source_status": "ok", "source_note": null }],
  "questions": [], "document_sections": [],
  "last_review": null
}
```

`source_status`: `unchecked`, `ok`, `missing`, `mismatch`.

### E07. Chạy lại

```json
{ "from_step": "script", "to_step": "verify", "discard_edits": false }
```

- `to_step` bỏ trống là chạy tới hết. Dựng lại video: `render` → `render`.
- Chỉ dùng khi bài ở `draft` hoặc `failed`.
- Nếu sẽ mất phần đã sửa mà `discard_edits` là `false`: 409 `would_overwrite_edits`, `details` liệt kê các mục.
- Mục tiêu đã sửa luôn được giữ, kể cả khi `discard_edits` là `true`.

### E08–E12. Sửa nội dung

Gửi `revision` đang có và các trường cần đổi:

```json
{ "revision": 7, "narration": "Restart có thể làm mất dấu vết của lỗi.", "key_point_ids": ["…"] }
```

- Trả mục đã sửa và `revision` mới. `revision` cũ: 409 `revision_conflict`.
- Mục vừa sửa về `unchecked`, hoặc `missing` nếu không còn nguồn.
- Sửa cảnh làm `is_video_stale` thành `true`.
- Bài `published` chuyển về `draft`. Bài `processing`, `in_review`: 409 `invalid_status`.

### E13. Sinh lại một mục

`{ "item_type": "scene", "item_id": "…", "instruction": "Dùng ví dụ về kho hàng" }`. `instruction` tùy chọn, tối đa 300 ký tự.

### E14. Gửi duyệt

`{ "revision": 9 }`. Kiểm ngay các điều kiện 409 ở mục 2; đạt thì bài vào `processing`, chạy `verify` cho các mục `unchecked`, rồi sang `in_review`.

### E15. Duyệt hoặc trả lại

```json
{ "reviewer": "Tên người duyệt", "decision": "approved", "acknowledged": [{ "item_type": "scene", "item_id": "…" }] }
```

```json
{ "reviewer": "Tên người duyệt", "decision": "changes_requested", "note": "Xem lại cảnh 4", "item_notes": [{ "item_type": "scene", "item_id": "…", "note": "Chỉ đúng với lỗi hết kết nối" }] }
```

Duyệt trả `{ "version": 1 }`. Trả lại cần `note` hoặc ít nhất một `item_notes`.

### E16. Lấy gói

Tham số `version` tùy chọn, bỏ trống là bản mới nhất. Nội dung theo [lesson.schema.json](contracts/lesson.schema.json). Tên file trong gói tải qua E17.

### E18. Tìm bài đã duyệt

Tham số `department`, `role`. Trả `lesson_id`, `title`, `department`, `role`, `version`, `duration_s`, `published_at`.

### E19. Thuật ngữ

```json
{ "terms": [{ "source": "production", "display": "production", "spoken": "prờ-đắc-sần", "note": "Giữ nguyên" }] }
```

`PUT` thay toàn bộ danh sách của phòng ban.

## 4. Quyền truy cập

Bản đầu chưa có đăng nhập, chỉ chạy nội bộ; `reviewer` là chữ tự khai. Trước khi mở ra ngoài phải có đăng nhập cho người dùng và khóa riêng cho ứng dụng công ty ảo.
