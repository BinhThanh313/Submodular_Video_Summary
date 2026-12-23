# Xưởng tạo bài học (Lesson Studio)

Từ một video dài, tạo ra **gói bài học tiếng Việt**: video mới 3–5 phút, tài liệu một trang, câu hỏi có đáp án. Mọi nội dung truy được về video gốc. Ứng dụng công ty ảo của bạn cùng nhóm lấy gói này để dạy người học.

> **Trạng thái: bản nháp 0.2, chưa có code.** Đây là phần của tôi trong dự án nhóm mới, không phải story của `vidsum`.
> **[chờ chốt]** nghĩa là đề xuất chưa được mentor hoặc bạn cùng nhóm xác nhận. `TBD` chỉ được thay bằng số đo thật.

## Bộ tài liệu

| Tài liệu | Trả lời câu hỏi | Ai nên đọc |
|---|---|---|
| [REQUIREMENTS](REQUIREMENTS.md) | Phải làm chức năng nào, tới mức nào? | Mentor, cả nhóm |
| [USE_CASES](USE_CASES.md) | Ai dùng, dùng theo các bước nào? | Mentor, cả nhóm |
| [USER_STORIES](USER_STORIES.md) | Chia việc ra sao, khi nào là xong? | Người làm |
| [INFORMATION_ARCHITECTURE](INFORMATION_ARCHITECTURE.md) | Ứng dụng có khu vực nào, đi lại thế nào? | Người làm giao diện |
| [UI_UX_SPEC](UI_UX_SPEC.md) | Từng màn hình có gì, phản ứng thế nào? | Người làm giao diện |
| [DESIGN_SYSTEM](DESIGN_SYSTEM.md) | Màu, chữ, mẫu cảnh của video mới | Người làm giao diện và video |
| [ARCHITECTURE](ARCHITECTURE.md) | Hệ thống gồm phần nào, chạy ra sao? | Người làm |
| [AI_PIPELINE_DESIGN](AI_PIPELINE_DESIGN.md) | Mỗi bước AI nhận gì, trả gì, kiểm thế nào? | Người làm |
| [API_CONTRACTS](API_CONTRACTS.md) | Gọi API thế nào? | Người làm, bạn cùng nhóm |
| [DATABASE_DESIGN](DATABASE_DESIGN.md) | Lưu dữ liệu gì, ràng buộc gì? | Người làm |
| [INTEGRATION_GUIDE](INTEGRATION_GUIDE.md) | Dùng gói bài học thế nào? | **Bạn cùng nhóm** |
| [TEST_PLAN](TEST_PLAN.md) | Kiểm đúng và kiểm có ích thế nào? | Người làm |
| [FEATURE_MATRIX](FEATURE_MATRIX.md) | Chức năng nào nằm ở màn hình, API, bảng, test nào? | Người làm |
| [PLANNING](PLANNING.md) | Làm gì trước, rủi ro gì, còn gì chưa chốt? | Mentor, cả nhóm |

Hợp đồng máy đọc được: [lesson.schema.json](contracts/lesson.schema.json) và [lesson.example.json](contracts/lesson.example.json).

**Đọc nhanh:** mentor đọc REQUIREMENTS rồi PLANNING. Bạn cùng nhóm đọc INTEGRATION_GUIDE.

## Phạm vi

| Phần của tôi | Không thuộc phần của tôi |
|---|---|
| Nhận video, hiểu nội dung, thiết kế bài | Phòng ban và nhân vật 3D |
| Sinh video mới, tài liệu, câu hỏi, đáp án | Agent đóng vai, giao việc, trò chuyện |
| Kiểm nguồn, duyệt, đóng gói | Phát bài, chấm bài, lưu điểm và tiến độ **[chờ chốt]** |

## Từ dùng chung

| Từ | Nghĩa |
|---|---|
| Video gốc | Video dài đưa vào |
| Video mới | Video 3–5 phút do xưởng dựng, không cắt từ video gốc |
| Ý chính | Một điều video gốc có nói, kèm câu gốc và mốc giây |
| Mục tiêu | Việc người học làm được sau bài |
| Cảnh | Một đoạn của video mới: lời giảng + mẫu cảnh |
| Nguồn | Liên kết từ cảnh, câu hỏi, mục tài liệu về ý chính |
| Gói bài học | `lesson.json` và các file đi kèm, có số phiên bản |

## Khi thay đổi

Thứ tự: REQUIREMENTS → USER_STORIES → tài liệu thiết kế liên quan → FEATURE_MATRIX → code. Đổi `lesson.json` thì phải báo bạn cùng nhóm trước.
