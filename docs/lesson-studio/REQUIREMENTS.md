# Yêu cầu

## 1. Vấn đề và giá trị

| Ai | Đang vướng gì | Xưởng giúp gì | Đo bằng |
|---|---|---|---|
| Nhân viên mới **[chờ chốt]** | Video đào tạo dài, nhiều khi bằng tiếng nước ngoài | Bài ngắn tiếng Việt, đúng vai trò | Tỉ lệ làm đúng tình huống sau khi học |
| Senior | Phải giảng lại những điều đã có trong video | Chỉ cần duyệt, không phải soạn | Phút người soạn và người duyệt bỏ ra cho một bài |
| Quản lý | Không biết bài đào tạo có đúng và có ích không | Nội dung có nguồn, có người duyệt | Tỉ lệ nội dung có nguồn |

Các vấn đề trên là **giả định**, phải phỏng vấn người dùng để xác nhận (xem [PLANNING](PLANNING.md)).

**Không làm:** cắt ghép lại hình của video gốc; quản lý người học; phát bài; dịch nguyên văn cả video.

## 2. Yêu cầu chức năng

Ưu tiên: **Must** (bản đầu phải có), **Should** (làm ngay sau), **Could** (nếu dư thời gian).
F1–F6 ứng với các nhánh 2–7 của mind map.

### F1. Nguồn bài học

| ID | Hệ thống phải | Ưu tiên | Quy tắc |
|---|---|---|---|
| FR-01 | Nhận file video MP4 | Must | Từ chối file rỗng, sai định dạng, vượt dung lượng; nêu đúng lý do; không giữ file dở |
| FR-02 | Ghi nguồn và quyền sử dụng | Must | Bắt buộc trước khi xử lý. Quyền là một trong: nội bộ, được cho phép, CC BY |
| FR-03 | Cho chọn phòng ban, vai trò, thời lượng | Must | Thời lượng 3, 4 hoặc 5 phút, mặc định 4 |
| FR-04 | Nhận phụ đề SRT hoặc VTT có sẵn | Should | Dùng thay cho nhận dạng giọng nói |
| FR-05 | Nhận link YouTube thay cho file **[chờ chốt]** | Should | Chỉ làm khi mentor xác nhận được phép |

### F2. Hiểu nội dung

| ID | Hệ thống phải | Ưu tiên | Quy tắc |
|---|---|---|---|
| FR-06 | Chuyển lời nói thành chữ bằng ngôn ngữ gốc | Must | Mỗi đoạn có mốc đầu, mốc cuối. Tiếng Anh trước |
| FR-07 | Chia chương và rút ý chính | Must | Mỗi ý có câu gốc lấy nguyên từ lời thoại và mốc giây |
| FR-08 | Hiện tiến độ và chạy lại từ bước lỗi | Must | Không làm lại các bước đã xong |
| FR-09 | Lấy hình slide, sơ đồ, code khi màn hình đổi | Should | Dùng làm ngữ cảnh rút ý, không đưa vào video mới |

### F3. Thiết kế bài học

| ID | Hệ thống phải | Ưu tiên | Quy tắc |
|---|---|---|---|
| FR-10 | Đề xuất 3–5 mục tiêu | Must | Bắt đầu bằng động từ quan sát được; người soạn sửa được |
| FR-11 | Chọn ý theo mục tiêu | Must | Gộp ý trùng; tổng thời lượng ước tính vừa mức đã chọn |
| FR-12 | Viết kịch bản tiếng Việt theo cảnh | Must | Cảnh nội dung phải có nguồn; cảnh chuyển tiếp thì không, và không được chứa kiến thức |
| FR-13 | Áp dụng bảng thuật ngữ theo phòng ban | Should | Mỗi từ: giữ nguyên hay dịch, cách đọc |

### F4. Sinh nội dung

| ID | Hệ thống phải | Ưu tiên | Quy tắc |
|---|---|---|---|
| FR-14 | Dựng video MP4 mới | Must | Hình theo mẫu cảnh, giọng đọc và phụ đề tiếng Việt |
| FR-15 | Sinh câu hỏi trắc nghiệm | Must | Một đáp án đúng, có giải thích, gắn một mục tiêu và một cảnh để xem lại |
| FR-16 | Sinh tài liệu một trang | Must | Tóm tắt, thuật ngữ, nguồn |
| FR-17 | Đặt câu hỏi giữa video | Should | Ít nhất một câu, nằm ở ranh giới giữa hai cảnh |
| FR-18 | Sinh tình huống thực hành **[chờ chốt]** | Could | Diễn biến, lựa chọn, hậu quả, tiêu chí chấm |

### F5. Kiểm chất lượng

| ID | Hệ thống phải | Ưu tiên | Quy tắc |
|---|---|---|---|
| FR-19 | Đánh dấu nội dung thiếu nguồn hoặc không khớp nguồn | Must | Thiếu nguồn: không gửi duyệt được. Không khớp: người duyệt phải xác nhận từng mục |
| FR-20 | Cho người duyệt đối chiếu, duyệt hoặc trả lại | Must | Trả lại phải có ghi chú; ghi chú gắn được vào từng mục |
| FR-21 | Sinh lại riêng một cảnh hoặc một câu hỏi | Should | Không đụng tới phần khác |
| FR-22 | Báo số đo chất lượng của bài | Should | Số mục thiếu nguồn, không khớp; tỉ lệ ý quan trọng được giữ |
| FR-26 | Gửi bài đi duyệt | Must | Khóa sửa trong lúc duyệt; video phải khớp kịch bản mới nhất |

### F6. Giao bài

| ID | Hệ thống phải | Ưu tiên | Quy tắc |
|---|---|---|---|
| FR-23 | Đóng gói bài đã duyệt | Must | `lesson.json`, video, phụ đề, tài liệu |
| FR-24 | Đánh số phiên bản gói | Must | Gói đã phát hành không bao giờ bị sửa |
| FR-25 | Cho tìm bài đã duyệt theo phòng ban, vai trò | Should | Chỉ trả phiên bản mới nhất |

## 3. Yêu cầu phi chức năng

| ID | Yêu cầu | Cách kiểm |
|---|---|---|
| NFR-01 | Xử lý video gốc 30 phút trong ≤ `TBD` phút | Đo trên 5 video mẫu, ghi rõ máy |
| NFR-02 | Chi phí mô hình cho mỗi bài ≤ `TBD` | Ghi chi phí từng bước |
| NFR-03 | 100% cảnh nội dung, câu hỏi, mục tài liệu trong gói có nguồn | Kiểm tự động lúc đóng gói |
| NFR-04 | Tỉ lệ ý quan trọng được giữ ≥ `TBD` và hơn cách dùng một prompt | [TEST_PLAN mục 4](TEST_PLAN.md#4-đánh-giá-chất-lượng-nội-dung) |
| NFR-05 | Lỗi ở một bước không làm mất kết quả các bước trước | Test ngắt giữa chừng |
| NFR-06 | Khóa API chỉ nằm trong biến môi trường, không ghi vào log | Review, quét secret |
| NFR-07 | Lời thoại và phụ đề là dữ liệu, không phải lệnh cho mô hình | Test với lời thoại chứa câu lệnh giả |
| NFR-08 | Dùng được bằng bàn phím; chữ và nền đạt tương phản WCAG AA | Kiểm bằng công cụ và bằng tay |
| NFR-09 | Xóa được video gốc và dữ liệu tạm; thời gian giữ `TBD` | Theo Q2, Q8 trong PLANNING |

## 4. Quy tắc nghiệp vụ

| ID | Quy tắc |
|---|---|
| BR-01 | Không có quyền sử dụng thì không xử lý |
| BR-02 | Không phát hành bài chưa được người duyệt |
| BR-03 | Không gửi duyệt khi còn nội dung thiếu nguồn hoặc video cũ hơn kịch bản |
| BR-04 | Sửa bài đã phát hành thì bài quay về bản nháp; gói cũ vẫn dùng được |
| BR-05 | Chạy lại một bước không được âm thầm ghi đè phần người đã sửa |
| BR-06 | Câu gốc phải trích nguyên văn, không được diễn giải |
