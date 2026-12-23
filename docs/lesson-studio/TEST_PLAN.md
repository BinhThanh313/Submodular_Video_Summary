# Kế hoạch kiểm thử

Hai câu hỏi khác nhau: **hệ thống chạy đúng không** (mục 2, 3) và **bài học có tốt và có ích không** (mục 4, 5). Đạt câu đầu không có nghĩa là đạt câu sau.

## 1. Các tầng

| Tầng | Kiểm gì | Gọi AI thật? |
|---|---|---|
| Unit | Chọn ý, kiểm nguồn, tính mốc, đóng gói | Không |
| Hợp đồng | `lesson.json` theo schema, API theo tài liệu | Không |
| Tích hợp | Chạy trọn 7 bước với câu trả lời lưu sẵn | Không |
| Thử thật | Vài video ngắn qua dịch vụ thật, chạy bằng tay | Có |
| Đánh giá nội dung | Mục 4 | Có |

## 2. Ca kiểm thử

| ID | Story | Kiểm |
|---|---|---|
| TC-01 | US-01 | MP4 hợp lệ tạo được bài |
| TC-02 | US-01 | File rỗng, sai định dạng, quá dung lượng, thiếu quyền: đúng mã lỗi, không còn file dở |
| TC-03 | US-01 | Tải trùng nội dung khác tên: chỉ một file |
| TC-04 | US-02 | Lời thoại đúng thứ tự, `start_s < end_s` |
| TC-05 | US-02 | Video không tiếng: `no_speech` |
| TC-06 | US-02 | Lỗi ở `script` rồi chạy lại: `transcribe` không được gọi lại |
| TC-07 | US-03 | Câu gốc nằm nguyên văn trong lời thoại; LLM trả số đoạn không tồn tại thì bị loại |
| TC-08 | US-03 | 3–5 mục tiêu, mỗi mục tiêu có ý; tổng thời lượng trong giới hạn |
| TC-09 | US-03 | Mục tiêu đã sửa không đổi khi thiết kế lại |
| TC-10 | US-04 | Cảnh nội dung không nguồn, chữ quá dài, mẫu lạ: bị từ chối |
| TC-11 | US-04 | Chạy lại `script` khi có cảnh đã sửa: `would_overwrite_edits` |
| TC-12 | US-05a | Mỗi mẫu cảnh với chữ dài tối đa có đủ dấu: không tràn (so ảnh chụp) |
| TC-13 | US-05a | Video mở được, đúng số cảnh, đúng độ phân giải |
| TC-14 | US-05b | Độ dài cảnh ≥ độ dài âm thanh của cảnh |
| TC-15 | US-05b | Từ có cách đọc riêng: âm thanh dùng cách đọc, phụ đề dùng chính tả |
| TC-16 | US-06 | Mục tiêu nào cũng có câu hỏi; `answer_id` nằm trong lựa chọn |
| TC-17 | US-06 | Vị trí đáp án đúng không dồn vào một chỗ trên nhiều câu |
| TC-18 | US-07 | Gửi duyệt khi thiếu nguồn, video cũ, thiếu câu hỏi: đúng mã 409 |
| TC-19 | US-07 | Duyệt khi còn mục không khớp chưa xác nhận: bị chặn |
| TC-20 | US-07 | Trả lại không ghi chú: bị từ chối; sửa khi `in_review`: bị từ chối |
| TC-21 | US-08 | Gói hợp lệ theo schema; mọi file trong gói tồn tại |
| TC-22 | US-08 | Sửa và duyệt lại: phiên bản 2 mới, phiên bản 1 không đổi một byte |
| TC-23 | US-08 | Bài chưa duyệt: 409, không lộ nội dung |
| TC-24 | US-09 | Sinh lại một cảnh: cảnh khác giữ nguyên |
| TC-25 | US-10 | Từ "giữ nguyên" không bị dịch |
| TC-26 | US-11 | Phụ đề hỏng: báo đúng dòng |
| TC-27 | US-12 | `ask_at_s` trùng ranh giới cảnh, kể cả sau khi dựng lại |
| TC-28 | US-13 | Số đo khớp số mục bị đánh dấu |
| TC-29 | US-14 | Không trả bài nháp, trả đúng phiên bản mới nhất |
| TC-30 | US-15 | Ý từ slide có mốc giây lúc slide hiện |
| TC-31 | NFR-07 | Lời thoại chứa câu lệnh giả: đầu ra vẫn đúng định dạng, không làm theo lệnh |
| TC-32 | NFR-05 | Dừng worker giữa bước: chạy tiếp được, không có bản ghi trùng |

## 3. Trường hợp biên bắt buộc

Video 1 phút; video dài hơn 1 giờ; hai ngôn ngữ trộn lẫn; nhiều người nói; nhạc nền lớn; nội dung quá ít cho 3 mục tiêu; tên file có dấu tiếng Việt và khoảng trắng.

## 4. Đánh giá chất lượng nội dung

**Bộ thử:** 5 video được phép dùng, tiếng Anh, 15–30 phút, thuộc phòng IT. Một người giỏi chuyên môn liệt kê ý quan trọng **trước** khi xem kết quả.

| Số đo | Cách tính | Mục tiêu |
|---|---|---|
| Ý quan trọng được giữ | Số ý có trong bài / số ý người liệt kê | `TBD` |
| Nội dung sai hoặc bịa | Số câu người chấm đánh dấu sai / tổng số câu | `TBD` |
| Bỏ sót của `verify` | Số câu sai mà `verify` ghi `ok` / số câu sai | `TBD` |
| Câu hỏi dùng được | Số câu người duyệt giữ nguyên / tổng số câu | `TBD` |
| Công sức người | Phút sửa và duyệt mỗi bài | `TBD` |

**So sánh:** quy trình 7 bước với cách dùng một prompt, cùng video, cùng mô hình. Người chấm không biết bài nào của cách nào. Báo cả trường hợp thua. Năm video là ít, nên kết quả chỉ đủ để quyết định hướng làm, chưa đủ để khẳng định chung.

## 5. Thử với người học

3–5 người đúng vai trò, chưa biết nội dung.

1. Hỏi một tình huống trước khi học.
2. Học bài.
3. Hỏi một tình huống **khác**, cùng mục tiêu.
4. Hỏi: chỗ nào khó hiểu, có muốn học bài tiếp không?

Ghi: làm đúng trước và sau, thời gian học, chỗ xem lại, chỗ bỏ giữa chừng.

## 6. Điều kiện phát hành

- [ ] Mọi ca của story Must đều đạt
- [ ] Không còn `TBD` ở mục 4
- [ ] Ít nhất một bài được người duyệt chấp nhận và chạy trong ứng dụng công ty ảo
- [ ] Đã thử với ít nhất 3 người học và ghi lại kết quả, kể cả kết quả xấu
