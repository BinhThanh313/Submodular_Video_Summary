# Kế hoạch

Chưa có ngày demo nên kế hoạch chia theo **mốc và điều kiện xong**, không ghi ngày. Có ngày rồi thì điền vào cột Hạn.

## 1. Các mốc

| Mốc | Mục tiêu | Xong khi | Hạn |
|---|---|---|---|
| 0 | Xác nhận vấn đề | Đã nói chuyện với 5 nhân viên mới và 2–3 senior; viết lại mục 1 của REQUIREMENTS theo bằng chứng | `TBD` |
| 1 | Chốt hợp đồng | Bạn cùng nhóm đọc được `lesson.example.json` trong ứng dụng của mình | `TBD` |
| 2 | Có nội dung | Một video tiếng Anh ra kịch bản, câu hỏi, tài liệu có nguồn, bằng dòng lệnh; đã so với cách một prompt | `TBD` |
| 3 | Có video | Video mới 3–5 phút có giọng đọc, đóng thành gói hợp lệ | `TBD` |
| 4 | Người khác dùng được | Có giao diện; một người khác tự tạo và duyệt được một bài | `TBD` |
| 5 | Chứng minh có ích | 3–5 người học thử, có số đo trước và sau | `TBD` |
| 6 | Mở rộng | Các story Should, xếp lại theo phản hồi ở mốc 5 | `TBD` |

**Demo tối thiểu là hết mốc 3**: một gói bài học chạy trong một phòng của công ty ảo. Nếu trễ, cắt giao diện ở mốc 4 trước; đừng cắt kiểm nguồn hoặc mốc 5. Mốc 5 làm được ngay sau mốc 3 vì không cần giao diện.

## 2. Việc theo mốc

**Mốc 1**
- [ ] Gửi INTEGRATION_GUIDE cho bạn cùng nhóm, chốt Q3, Q4, Q5
- [ ] Viết bộ kiểm `lesson.json`

**Mốc 2**
- [ ] Chọn 5 video được phép dùng; nhờ người chuyên môn liệt kê ý quan trọng
- [ ] Chạy cách một prompt trước để có mốc so sánh
- [ ] `transcribe` → `extract` → `design` → `script` → `assess` → `verify`, mỗi bước có test
- [ ] Chấm kết quả theo TEST_PLAN mục 4

`assess` cần cảnh để xem lại nên chỉ cần kịch bản, chưa cần video; mốc giây được điền ở mốc 3.

**Mốc 3**
- [ ] So hai cách dựng video và hai giọng đọc trên cùng một cảnh
- [ ] 3 mẫu cảnh đợt 1, bộ hình phòng IT
- [ ] Ghép giọng đọc, phụ đề, mốc giây; đóng gói
- [ ] Chạy thử trong ứng dụng công ty ảo

**Mốc 4**
- [ ] Database, API, hàng đợi
- [ ] M1 → M3 → M4 → M5 → M6, danh sách M2

## 3. Rủi ro

| Rủi ro | Dấu hiệu sớm | Cách xử lý |
|---|---|---|
| Người dùng không cần bài học kiểu này | Phỏng vấn không ai nhắc tới video đào tạo | Đổi vấn đề trước khi code |
| Không được phép dùng video | Mentor chưa trả lời Q2 | Dùng video nội bộ hoặc CC BY; tự quay |
| Nội dung sai mà không ai biết | `verify` bỏ sót nhiều | Người duyệt là bắt buộc; đo tỉ lệ bỏ sót |
| Video đơn điệu, hình không khớp lời | Người xem bỏ giữa chừng | Thêm mẫu cảnh; sửa ví dụ trước khi thêm hiệu ứng |
| Giọng đọc sai từ tiếng Anh | Nghe thử một cảnh | Bảng cách đọc; đổi giọng |
| Hai phần không ghép được | Chưa chốt `lesson.json` | Mốc 1 làm trước mọi thứ khác |
| Làm hạ tầng quá sớm | Có database mà chưa có bài nào tốt | Giai đoạn 1 chỉ dùng dòng lệnh |
| Trùng với công cụ có sẵn | NotebookLM cho kết quả tương đương | Dùng thử cùng video; giữ phần khác biệt là bám nguồn, theo vai trò, và thực hành trong công ty ảo |

## 4. Câu hỏi chờ chốt

| # | Câu hỏi | Hỏi ai | Chặn việc gì |
|---|---|---|---|
| Q1 | Người học là nhân viên mới trong công ty, hay đối tượng khác? | Mentor, người dùng | Toàn bộ mục tiêu bài học |
| Q2 | Được dùng video nào, có lấy thẳng từ link YouTube không? | Mentor | FR-05, chọn bộ thử |
| Q3 | Tình huống thực hành do ai soạn và ai chấm? | Bạn cùng nhóm | FR-18 |
| Q4 | Chấm bài, điểm, tiến độ thuộc công ty ảo đúng không? | Bạn cùng nhóm | Phạm vi |
| Q5 | `lesson.json` 0.1 đã đủ để phát bài chưa? | Bạn cùng nhóm | Mốc 1 |
| Q6 | Ai duyệt chuyên môn? Có bắt buộc khác người soạn không? | Mentor | US-07 |
| Q7 | Ngân sách gọi mô hình và giọng đọc? | Mentor | NFR-02, chọn công nghệ |
| Q8 | Có được gửi lời thoại video nội bộ ra dịch vụ AI bên ngoài không? | Mentor | Chọn LLM, NFR-09 |
| Q9 | Ngày demo là khi nào? | Mentor | Cột Hạn ở mục 1 |

## 5. Quyết định đã có

| Quyết định | Lý do |
|---|---|
| Không dùng submodular làm lõi | Cần viết nội dung mới theo mục tiêu học, không chỉ chọn đoạn có sẵn |
| Sinh video mới, không cắt video gốc | Yêu cầu của dự án |
| Hình dựng bằng code theo mẫu, không dùng AI sinh video | Chữ tiếng Việt đúng, sửa được từng cảnh, rẻ hơn |
| Quy trình cố định, không phải agent | Thứ tự các bước luôn giống nhau |
| Mọi nội dung phải có nguồn và có người duyệt | LLM có thể viết sai |
