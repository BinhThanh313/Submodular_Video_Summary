# Hệ thống thiết kế

Dùng cho cả giao diện xưởng và video mới. Các giá trị là đề xuất, lấy từ bản demo tương tác đã làm.

## 1. Màu

| Tên | Sáng | Dùng cho |
|---|---|---|
| `ink` | `#1d1930` | Chữ, nét vẽ |
| `paper` | `#fbfaf6` | Nền video |
| `surface` | `#ffffff` | Nền bảng |
| `action` | `#3d2f8f` | Nút chính, liên kết |
| `danger` | `#c42b22` | Lỗi, cảnh báo, ý "đừng làm" |
| `success` | `#17694a` | Đạt, ý "nên làm" |
| `highlight` | `#f4b73b` | Điểm nhấn, không dùng cho chữ |

Màu luôn đi kèm chữ hoặc biểu tượng.

## 2. Chữ

Be Vietnam Pro, vì đủ dấu tiếng Việt. Đậm 700 cho tiêu đề, 500 cho nhãn, 400 cho nội dung.

| Nơi dùng | Cỡ |
|---|---|
| Giao diện | Nội dung 16px, tiêu đề 23–36px, không nhỏ hơn 13px |
| Video 1920×1080 | Tiêu đề 60px, nhãn 48px, phụ đề 44px |

## 3. Quy cách video mới

| Mục | Giá trị đề xuất |
|---|---|
| Khung hình | 1920×1080, 30 fps, MP4 H.264 + AAC |
| Phụ đề | File VTT riêng **và** chữ trong hình; tối đa 2 dòng |
| Vùng an toàn | Cách mép 96px; phụ đề ở đáy, hình không lấn vào |
| Chuyển động | Hiện dần 0,45 giây; không nhấp nháy |
| Nhịp | Hình xuất hiện khi lời nhắc tới nó, không hiện hết một lúc |

## 4. Mẫu cảnh

LLM chỉ được chọn mẫu và điền ô; không tự vẽ hình tự do. Giới hạn chữ là giá trị khởi điểm, chỉnh sau khi thử dựng.

| Mã | Khi nào dùng | Ô nội dung (giới hạn ký tự) | Đợt |
|---|---|---|---|
| `compare` | So hai thứ | `left_title`, `right_title` (24); `left_items`, `right_items` (3 mục × 32) | 1 |
| `process` | Các bước theo thứ tự | `steps` (2–5 bước × 24) | 1 |
| `warning` | Việc không nên làm và hậu quả | `action` (28), `consequence` (48), `instead` (48) | 1 |
| `title` | Mở bài, chuyển tiếp | `heading` (48), `subheading` (72) | 2 |
| `definition` | Giải thích một thuật ngữ | `term` (24), `meaning` (96), `icon` | 2 |
| `cause_effect` | Nguyên nhân dẫn tới kết quả | `causes` (1–3 × 32), `effect` (48) | 2 |
| `capacity` | Giới hạn, đầy, thiếu | `label` (32), `used`, `total` | 2 |
| `recap` | Kết bài | `points` (2–4 × 48) | 2 |

Ví dụ ô `visual` của một cảnh:

```json
{ "steps": ["Báo tình hình", "Giữ dấu vết", "Tìm nguyên nhân", "Khắc phục"] }
```

## 5. Thư viện hình

- Nét 4px (theo khung 960×540), đầu nét tròn, nền trắng, tối đa hai màu nhấn mỗi cảnh.
- Bộ chung: người, máy tính, máy chủ, tài liệu, đồng hồ, dấu đúng, dấu sai, mũi tên.
- Mỗi phòng ban thêm bộ riêng. Làm phòng IT trước.
- Chỉ dùng hình tự vẽ hoặc có giấy phép cho phép; ghi nguồn trong thư mục hình.

## 6. Giọng văn

| Nên | Tránh |
|---|---|
| Câu ngắn, một ý | Câu ghép dài khó nghe |
| "Bạn", động từ cụ thể | "Chúng ta hãy cùng nhau tìm hiểu về..." |
| Ví dụ gần với công việc của vai trò | Ví dụ chung chung |
| Giữ từ chuyên môn mà cả phòng đang dùng | Dịch gượng "production" thành "sản xuất" |
