# Use case

## 1. Tác nhân

| Tác nhân | Là ai | Mục đích |
|---|---|---|
| Người soạn bài | Người phụ trách đào tạo hoặc senior | Có bài học mà không phải dựng từ đầu |
| Người duyệt | Người giỏi chuyên môn của phòng ban | Kiểm nhanh nội dung đúng hay sai |
| Ứng dụng công ty ảo | Hệ thống của bạn cùng nhóm | Lấy gói bài học ổn định |

Một người có thể vừa soạn vừa duyệt ở bản đầu; có bắt buộc tách hai người hay không là Q6. Người học không vào xưởng.

## 2. Sơ đồ

```mermaid
flowchart LR
  A["Người soạn bài"]
  subgraph X["Xưởng tạo bài học"]
    U1(["UC1. Tạo bài từ video"])
    U2(["UC2. Theo dõi, chạy lại"])
    U3(["UC3. Chỉnh nội dung"])
    U4(["UC4. Gửi duyệt"])
    U7(["UC7. Quản lý thuật ngữ"])
    U5(["UC5. Đối chiếu và duyệt"])
    U6(["UC6. Lấy gói bài học"])
  end
  A --- U1
  A --- U2
  A --- U3
  A --- U4
  A --- U7
  U5 --- B["Người duyệt"]
  U6 --- C["Ứng dụng công ty ảo"]
```

## 3. Đặc tả

### UC1. Tạo bài từ video

| | |
|---|---|
| Tác nhân | Người soạn bài |
| Điều kiện trước | Có file MP4 và quyền sử dụng |
| Kết quả | Bài ở trạng thái `processing` |
| Chức năng | FR-01, 02, 03, 04 |

**Luồng chính**
1. Chọn file video; hệ thống kiểm định dạng và dung lượng.
2. Nhập tên, nguồn, quyền sử dụng, ngôn ngữ của video.
3. Chọn phòng ban, vai trò, thời lượng video mới.
4. Bấm "Tạo bài"; hệ thống lưu và chuyển sang màn hình tiến độ.

**Luồng khác**
- 1a. File không hợp lệ: nêu lý do cạnh ô tải file, giữ nguyên các ô đã nhập.
- 1b. Video đã từng tải: dùng lại file cũ và lời thoại đã có, vẫn tạo bài mới.
- 2a. Chưa chọn quyền sử dụng: không cho tạo bài.
- 1c. Mất mạng khi tải lên: báo lỗi, không lưu file dở.

### UC2. Theo dõi, chạy lại

| | |
|---|---|
| Tác nhân | Người soạn bài |
| Điều kiện trước | Bài ở `processing` hoặc `failed` |
| Kết quả | Bài thành `draft`, hoặc biết lý do lỗi |
| Chức năng | FR-06, 07, 08 |

**Luồng chính**
1. Xem bước đang chạy và các bước đã xong.
2. Khi xong, hệ thống chuyển bài sang `draft` và mở trang bài học.

**Luồng khác**
- 1a. Video không có lời nói: bài `failed`; gợi ý thêm phụ đề hoặc chọn video khác.
- 1b. Dịch vụ AI lỗi tạm thời: tự thử lại; hết số lần thì `failed`, người soạn bấm "Chạy lại".
- 1c. Rời trang: việc xử lý vẫn tiếp tục.

### UC3. Chỉnh nội dung

| | |
|---|---|
| Tác nhân | Người soạn bài |
| Điều kiện trước | Bài ở `draft` hoặc `published` |
| Kết quả | Nội dung mới được lưu |
| Chức năng | FR-10 đến 16, 21 |

**Luồng chính**
1. Mở một thẻ: Mục tiêu, Kịch bản, Video, Câu hỏi hoặc Tài liệu.
2. Sửa tại chỗ và lưu.
3. Nếu sửa kịch bản, hệ thống báo video đã cũ; người soạn bấm "Dựng lại video".

**Luồng khác**
- 2a. Sửa mục tiêu: hệ thống đề nghị chọn lại ý và viết lại kịch bản, báo rõ phần nào sẽ bị thay.
- 2b. Người khác vừa sửa: không ghi đè; báo tải lại để xem bản mới.
- 2c. Bài đang `published`: sửa xong bài về `draft`, gói cũ vẫn phát.

### UC4. Gửi duyệt

| | |
|---|---|
| Tác nhân | Người soạn bài |
| Điều kiện trước | Bài ở `draft` |
| Kết quả | Bài ở `in_review`, khóa sửa |
| Chức năng | FR-19, 26 |

**Luồng chính**
1. Bấm "Gửi duyệt".
2. Hệ thống kiểm: mọi nội dung có nguồn, video khớp kịch bản, mục tiêu nào cũng có câu hỏi.
3. Hệ thống so nội dung vừa sửa với nguồn rồi chuyển bài sang `in_review`.

**Luồng khác**
- 2a. Chưa đạt: hiện danh sách việc cần làm, mỗi dòng dẫn thẳng tới chỗ cần sửa.

### UC5. Đối chiếu và duyệt

| | |
|---|---|
| Tác nhân | Người duyệt |
| Điều kiện trước | Bài ở `in_review` |
| Kết quả | Bài `published` kèm gói mới, hoặc về `draft` kèm ghi chú |
| Chức năng | FR-19, 20, 23, 24 |

**Luồng chính**
1. Mở bài; các mục bị đánh dấu "không khớp nguồn" hiện trước.
2. Chọn một mục: thấy câu tiếng Việt, câu gốc và video gốc đúng mốc giây.
3. Xác nhận từng mục bị đánh dấu.
4. Bấm "Duyệt"; hệ thống tạo gói với số phiên bản mới.

**Luồng khác**
- 3a. Có chỗ sai: ghi chú vào mục đó và bấm "Trả lại".
- 4a. Đóng gói lỗi: bài giữ ở `in_review`, không có gói dở.

### UC6. Lấy gói bài học

| | |
|---|---|
| Tác nhân | Ứng dụng công ty ảo |
| Điều kiện trước | Bài có ít nhất một gói |
| Kết quả | Nhận `lesson.json` và các file |
| Chức năng | FR-23, 24, 25 |

**Luồng chính**
1. Tìm bài theo phòng ban, vai trò, hoặc dùng `lesson_id` đã biết.
2. Lấy `lesson.json` của phiên bản mới nhất hoặc phiên bản chỉ định.
3. Tải video, phụ đề, tài liệu theo tên file trong gói.

**Luồng khác**
- 2a. Chưa có gói: nhận lỗi 409, không nhận nội dung nháp.

### UC7. Quản lý thuật ngữ (Should)

| | |
|---|---|
| Tác nhân | Người soạn bài |
| Kết quả | Bài tạo **sau đó** dùng thuật ngữ mới; bài cũ không tự đổi |
| Chức năng | FR-13 |

**Luồng chính:** chọn phòng ban → thêm hoặc sửa từ gốc, cách viết, cách đọc → lưu.
