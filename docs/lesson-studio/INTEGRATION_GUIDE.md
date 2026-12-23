# Hướng dẫn cho ứng dụng công ty ảo

Tài liệu này dành cho bạn cùng nhóm. Bạn **không cần** biết xưởng hoạt động thế nào, chỉ cần đọc gói bài học.

## 1. Bắt đầu ngay, không cần chờ xưởng

1. Lấy [lesson.example.json](contracts/lesson.example.json) làm dữ liệu mẫu (nội dung viết tay để minh họa, chưa kèm file video).
2. Dùng một MP4 bất kỳ đặt tên `video.mp4` để thử trình phát.
3. Kiểm dữ liệu bằng [lesson.schema.json](contracts/lesson.schema.json).

## 2. Trong gói có gì

```
lesson.json       thông tin bài, cảnh, câu hỏi, đáp án
video.mp4         video mới, có tiếng và phụ đề trong hình
video.vi.vtt      phụ đề rời
tai-lieu.md       tài liệu một trang
```

| Trường | Ý nghĩa | Dùng để |
|---|---|---|
| `department`, `role` | Phòng ban, vai trò | Đặt bài vào đúng phòng, đúng nhân vật |
| `objectives` | Điều người học làm được | Agent giới thiệu bài, nhận xét |
| `video.scenes` | Từng cảnh, lời giảng, mốc giây | Nhảy tới cảnh; hoặc để nhân vật 3D tự đọc lời |
| `questions[].ask_at_s` | Lúc dừng video để hỏi | `null` thì hỏi cuối bài |
| `questions[].answer_id`, `explanation` | Đáp án, giải thích | Chấm và phản hồi |
| `questions[].review_at_s` | Chỗ cần xem lại trong video mới | Nút "Xem lại" khi trả lời sai |
| `sources` | Câu gốc và mốc trong **video gốc** | Agent trả lời "điều này lấy từ đâu?" |

`ask_at_s`, `review_at_s` là mốc của video **mới**. `sources` là mốc của video **gốc**. Đừng dùng lẫn.

## 3. Cách phát đề nghị

```mermaid
flowchart TD
  A["Người học tới phòng ban"] --> B["Agent giới thiệu mục tiêu"]
  B --> C["Phát video"]
  C --> D{"Tới ask_at_s?"}
  D -->|"có"| E["Dừng, hỏi, giải thích"] --> C
  D -->|"hết video"| F["Hỏi các câu còn lại"]
  F --> G{"Trả lời sai?"}
  G -->|"có"| H["Mời xem lại từ review_at_s"] --> F
  G -->|"không"| I["Hoàn thành, lưu kết quả"]
```

## 4. Quy tắc

- **Không gửi `answer_id` xuống trình duyệt** trước khi người học trả lời, nếu kết quả được tính điểm.
- Agent chỉ nên dạy theo nội dung trong gói. Câu hỏi ngoài bài thì nói là ngoài bài, đừng tự bịa.
- Lưu kết quả kèm `lesson_id` **và** `version`, vì câu hỏi có thể đổi ở phiên bản sau.
- Người đang học dở phiên bản 1 thì học tiếp phiên bản 1.
- Bỏ qua trường lạ thay vì báo lỗi.

## 5. Phiên bản

| Loại | Tăng khi | Bạn cần làm |
|---|---|---|
| `version` | Nội dung bài đổi | Không cần sửa code |
| `schema_version` 0.1 → 0.2 | Thêm trường | Thường không cần sửa |
| `schema_version` 0.x → 1.0 | Đổi hoặc bỏ trường | Sửa code; tôi báo trước khi đổi |

## 6. Khi có API

`GET /v1/published-lessons?department=it` → `GET /v1/lessons/{id}/package` → tải file qua `GET /v1/lessons/{id}/packages/{version}/files/{name}`. Chi tiết: [API_CONTRACTS](API_CONTRACTS.md). Trước đó, tôi gửi gói dưới dạng thư mục.

## 7. Ai làm gì

| Việc | Xưởng | Công ty ảo |
|---|---|---|
| Nội dung, câu hỏi, đáp án đúng | Làm | |
| Phát video, dừng để hỏi | | Làm |
| Chấm trắc nghiệm theo `answer_id` | | Làm **[chờ chốt]** |
| Lưu điểm, tiến độ | | Làm **[chờ chốt]** |
| Tình huống thực hành | **[chờ chốt]** | **[chờ chốt]** |
| Sửa nội dung sai do người học báo | Làm | Chuyển báo cáo |

## 8. Cần bạn trả lời

1. Các trường trên đã đủ để phát bài chưa, thiếu gì?
2. Phát MP4 trong phòng 3D, hay cho nhân vật đọc `narration` và chỉ cần hình từng cảnh?
3. Tình huống thực hành: ai viết diễn biến, ai chấm?
4. Mã phòng ban và vai trò dùng chung là gì? Đề xuất: `it`, `cs`, `hr`, `warehouse`.
