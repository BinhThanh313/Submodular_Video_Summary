# User stories

**Cách dùng file này** (rolling wave):
- Danh sách dưới đây là **toàn bộ phạm vi**, mỗi story một dòng. Viết từ đầu, sửa khi phạm vi đổi.
- **Ngay trước khi làm** một story: chép mẫu ở cuối file vào mục "Chi tiết", viết tiêu chí chấp nhận
  (Cho / Khi / Thì) và trường hợp biên. Mỗi tiêu chí ứng với ít nhất một test.
- **Làm xong**: cập nhật cột Trạng thái, điền số đo thật thay cho `TBD`.

Độ ưu tiên: **Must** (thiếu thì không có sản phẩm) / **Should** (quan trọng, cắt được nếu trễ) /
**Could** (làm nếu dư thời gian). Khi trễ tiến độ, cắt Could trước, rồi đến Should.

Trạng thái: `todo` / `doing` / `done` / `cut`.

## Danh sách

### E1. Xử lý video

| ID | Story | Ưu tiên | Ngày | Trạng thái |
|---|---|---|---|---|
| US-01 | Là hệ thống, tôi lấy mẫu video thành N khung theo fps cấu hình được, kèm mốc thời gian | Must | 2 | todo |
| US-02 | Là hệ thống, tôi trích đặc trưng CLIP cho N khung và cache theo (hash video, model, fps) để chạy lại không phải trích lại | Must | 2 | todo |

### E2. Lõi chọn khung

| ID | Story | Ưu tiên | Ngày | Trạng thái |
|---|---|---|---|---|
| US-03 | Là người xem, tôi nhận đúng K khung phủ toàn bộ nội dung video, không có hai khung gần như giống nhau | Must | 3–4 | doing (lõi xong, chưa nối pipeline) |
| US-04 | Là người xem, tôi gõ truy vấn bằng chữ (ví dụ "xe tải") để ưu tiên các khung liên quan | Should | 4 | todo |
| US-05 | Là người xem, tôi thấy vì sao mỗi khung được chọn (ví dụ "đại diện cho 37 khung tương tự") | Should | 4, 8 | todo |
| US-06 | Là người xem, tôi được ưu tiên khung rõ nét, đủ sáng thay vì khung mờ | Could | 9 | todo |

### E3. Đánh giá

| ID | Story | Ưu tiên | Ngày | Trạng thái |
|---|---|---|---|---|
| US-07 | Là người đánh giá, tôi chạy được FFmpeg, PySceneDetect, PyMovieprint qua cùng interface và cùng K với phương pháp đề xuất | Must | 5 | todo |
| US-08 | Là người đánh giá, tôi chạy một lệnh để so sánh các phương pháp theo F1 trên SumMe, TVSum và QFVS, cùng độ chính xác và độ bao phủ khi ghép khung trên VSUMM | Must | 6–7 | todo |
| US-09 | Là người đánh giá, tôi đo được tỉ lệ sự kiện bắt được trên một tập con cố định của ActivityNet Captions | Should | 6–7 | todo |
| US-10 | Là người đánh giá, tôi chạy ablation (λ, CLIP vs SigLIP, nhanh vs chất lượng) | Should | 7 | todo |
| US-11 | Là người đánh giá, tôi đo độ chính xác hỏi đáp của VLM khi chỉ cho xem K khung | Could | 9 | todo |
| US-25 | Là người đánh giá, tôi so sánh hàm mục tiêu có thêm bao phủ theo cụm (từ MRSC-D, cài lại theo công thức trong báo cáo gốc; kênh SLIC bỏ vì CLIP đã thay) với chỉ facility location | Could | 7 | todo — chờ công thức chính xác từ báo cáo |

### E4. Sản phẩm

| ID | Story | Ưu tiên | Ngày | Trạng thái |
|---|---|---|---|---|
| US-12 | Là đội tích hợp, tôi tải video lên qua API và nhận `video_id` | Must | 8 | todo |
| US-13 | Là đội tích hợp, tôi tạo job tóm tắt (K, truy vấn) và lấy kết quả khi xong | Must | 8 | todo |
| US-14 | Là người dùng web, tôi tải video lên, chọn K, gõ truy vấn và xem bảng khung hình | Must | 8 | todo |
| US-15 | Là người dùng, tôi xem tiến độ xử lý theo thời gian thực | Should | 8 | todo |
| US-16 | Là người dùng, tôi tải kết quả về (ảnh dạng zip, hoặc JSON mốc thời gian) | Should | 8 | todo |
| US-17 | Là lập trình viên Python, tôi gọi `vidsum.summarize(path, k, query)` không cần chạy server | Must | 8 | todo |
| US-18 | Là quản trị, tôi cấp API key để giới hạn ai được gọi API | Should | 8 | todo |
| US-19 | Là người dùng, tôi chạy lại cùng video với K hoặc truy vấn khác và nhận kết quả trong vài giây | Should | 8 | todo |
| US-20 | Là người dùng dòng lệnh, tôi chạy `vidsum video.mp4 -k 20` | Could | 9 | todo |

### E5. Chế độ chất lượng

| ID | Story | Ưu tiên | Ngày | Trạng thái |
|---|---|---|---|---|
| US-21 | Là người dùng, tôi chọn chế độ chất lượng: điểm độ quan trọng do LLM chấm, submodular chống trùng | Could | 9 | todo |
| US-22 | Là người dùng, tôi thấy chú thích ngắn cho mỗi khung (do VLM viết) | Could | 9 | todo |

### E6. Đóng gói và bàn giao

| ID | Story | Ưu tiên | Ngày | Trạng thái |
|---|---|---|---|---|
| US-23 | Là người mới, tôi dựng toàn hệ thống bằng `docker compose up` | Must | 9 | doing (compose xong, chưa có pipeline) |
| US-24 | Là mentor, tôi xem demo trọn luồng trên một video camera dài thật | Must | 10 | todo |

## Chi tiết

<!-- Thêm chi tiết của từng story ở đây khi bắt đầu làm, theo mẫu bên dưới. -->

## Mẫu

```markdown
### US-XX. <tiêu đề>

**Ưu tiên:** Must | **Ngày:** N | **Trạng thái:** doing

**Tiêu chí chấp nhận**
1. **Cho** <bối cảnh>, **khi** <hành động>, **thì** <kết quả đo được>.
2. ...

**Trường hợp biên**
- <video 1 khung, k > N, file hỏng, ...>

**Ngoài phạm vi story này**
- ...

**Test tương ứng:** `tests/...::test_...`
```
