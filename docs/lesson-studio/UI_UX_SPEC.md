# Đặc tả giao diện

Nguyên tắc: mỗi màn hình có **một** nút chính; lỗi hiện cạnh chỗ gây lỗi và nói cách sửa; không mất nội dung đang gõ; mọi trạng thái có chữ, không chỉ có màu.

## M1. Tạo bài mới

```
┌ Tạo bài mới ───────────────────────────────┐
│ Video        [ Kéo file vào đây | Chọn file ]│
│ Tên video    [___________________________]  │
│ Nguồn        [ link hoặc tên người giữ   ]  │
│ Quyền dùng   ( ) Nội bộ ( ) Được phép ( ) CC BY│
│ Ngôn ngữ     [ Tiếng Anh v ]                │
│ Phòng ban    [ IT v ]   Vai trò [ Backend ] │
│ Video mới    ( ) 3  (•) 4  ( ) 5 phút       │
│                                [ Tạo bài ]  │
└─────────────────────────────────────────────┘
```

| Ô | Kiểm | Thông báo |
|---|---|---|
| Video | MP4, không rỗng, ≤ giới hạn | "File này không phải MP4. Hãy chọn file .mp4." |
| Quyền dùng | Bắt buộc | "Chọn quyền sử dụng để tiếp tục." |
| Nguồn | Bắt buộc | "Ghi link hoặc tên người giữ video." |
| Phòng ban, vai trò | Bắt buộc | "Chọn phòng ban và vai trò người học." |

Đang tải lên: thanh phần trăm và nút Hủy. Tải lỗi: giữ nguyên các ô đã nhập.

## M2. Danh sách bài học

| Phần | Nội dung |
|---|---|
| Mỗi dòng | Tên bài, trạng thái, việc cần làm tiếp, phòng ban, cập nhật lúc nào |
| Lọc | Trạng thái, phòng ban; tìm theo tên |
| Chưa có bài | "Chưa có bài học nào. Tạo bài đầu tiên từ một video." + nút Tạo bài |
| Lọc không ra | "Không có bài nào khớp." + nút Bỏ lọc |

## M3. Tiến độ

| Bước (mã) | Tên hiển thị |
|---|---|
| `transcribe` | Nghe và ghi lời thoại |
| `extract` | Rút ý chính |
| `design` | Đặt mục tiêu, chọn ý |
| `script` | Viết kịch bản |
| `render` | Dựng video |
| `assess` | Soạn câu hỏi, tài liệu |
| `verify` | Đối chiếu với nguồn |

- Bước xong có dấu và thời gian chạy; bước đang chạy có chữ "Đang làm". Không hiện phần trăm giả.
- Lỗi: tên bước, lý do dễ hiểu, nút "Chạy lại từ bước này".
- Ghi rõ: "Bạn có thể rời trang, bài vẫn được xử lý."

## M4. Trang bài học

```
┌ Khi production gặp sự cố   Bản nháp  [Gửi duyệt]┐
│ Mục tiêu | Kịch bản | Video | Câu hỏi | Tài liệu │
├──────────────────────────────────────────────────┤
│ ! Video cũ hơn kịch bản.        [Dựng lại video] │
│ Cảnh 2 · So sánh · ~14 giây                      │
│ Lời giảng [____________________________________] │
│ Nguồn     12:34 "Restarting wipes the state..."  │
│                                 [Lưu] [Sinh lại] │
└──────────────────────────────────────────────────┘
```

| Thẻ | Hiện | Sửa được |
|---|---|---|
| Mục tiêu | Từng mục tiêu và các ý thuộc nó; ý không chọn nằm nhóm riêng | Chữ của mục tiêu, chọn hay bỏ ý |
| Kịch bản | Từng cảnh theo thứ tự, thời lượng ước tính, nguồn | Lời giảng, mẫu cảnh, chữ trên hình, nguồn |
| Video | Trình phát, danh sách cảnh để nhảy tới | Dựng lại |
| Câu hỏi | Câu, lựa chọn, đáp án, giải thích, mục tiêu | Tất cả; cảnh xem lại |
| Tài liệu | Từng mục và nguồn | Tiêu đề, nội dung, nguồn |

- Chỗ bị trả lại hiện ghi chú của người duyệt ngay tại mục đó.
- Gửi duyệt chưa đạt: danh sách việc cần làm, mỗi dòng bấm được để tới đúng chỗ.
- Có thay đổi chưa lưu mà rời trang: hỏi trước.
- Xung đột: "Bài vừa được sửa ở nơi khác. Chép phần bạn đang gõ rồi tải lại." Không tự xóa phần đang gõ.

## M5. Duyệt

```
┌ Duyệt: Khi production gặp sự cố   2 mục cần xem ┐
├── Nội dung mới ─────────┬── Nguồn ──────────────┤
│ ! Cảnh 4  Không khớp    │ [ video gốc tại 12:34 ]│
│ "Restart có thể xóa..." │ "Restarting wipes the  │
│ [Đã xem, vẫn đúng]      │  state you need..."    │
│ [Ghi chú]               │                        │
├─────────────────────────┴────────────────────────┤
│                      [Trả lại]  [Duyệt bài]      │
└──────────────────────────────────────────────────┘
```

- Thứ tự: mục "không khớp" trước, sau đó cảnh → câu hỏi → tài liệu.
- "Duyệt bài" bị khóa khi còn mục "không khớp" chưa xác nhận; ghi rõ còn mấy mục.
- "Trả lại" cần ít nhất một ghi chú.
- Màn hình hẹp: nguồn nằm ngay dưới nội dung.

## M6. Gói bài học

Danh sách phiên bản: số, người duyệt, thời điểm, các file, nút "Tải `lesson.json`". Phiên bản mới nhất được đánh dấu. Chưa có gói: "Bài chưa được duyệt nên chưa có gói."

## M7. Thuật ngữ (Should)

Bảng: từ gốc, cách viết trong bài, cách đọc, ghi chú. Ghi rõ: "Chỉ áp dụng cho bài tạo từ bây giờ."

## Kiểm khả dụng

- [ ] Làm trọn UC1, UC3, UC5 chỉ bằng bàn phím
- [ ] Ô nhập nào cũng có nhãn; lỗi được trình đọc màn hình đọc lên
- [ ] Dùng được ở chiều rộng 390px, không cuộn ngang
- [ ] Trạng thái có chữ đi kèm màu
- [ ] Nút bấm cao ít nhất 44px
