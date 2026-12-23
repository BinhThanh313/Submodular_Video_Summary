# Thiết kế các bước AI

Đây là **quy trình cố định gồm 7 bước**, không phải agent tự quyết định việc cần làm. Lý do: thứ tự các bước luôn giống nhau, cố định thì dễ kiểm và dễ sửa hơn. Agent nằm ở phần của bạn cùng nhóm.

## 1. Tổng quan

```mermaid
flowchart LR
  T["transcribe"] --> E["extract"] --> D["design"] --> S["script"] --> R["render"] --> A["assess"] --> V["verify"]
```

| Bước | Dùng gì | Nhận | Trả | Người xen vào |
|---|---|---|---|---|
| `transcribe` | Nhận dạng giọng nói | Video hoặc phụ đề | Các đoạn lời thoại | |
| `extract` | LLM | Lời thoại, chữ trên slide | Chương, ý chính, câu gốc | |
| `design` | LLM + code | Ý chính, vai trò, thời lượng | Mục tiêu, ý được chọn | Sửa mục tiêu |
| `script` | LLM + code | Mục tiêu, ý, thuật ngữ | Các cảnh | Sửa lời |
| `render` | Giọng đọc + code | Các cảnh | Video, phụ đề, thời lượng thật | |
| `assess` | LLM + code | Mục tiêu, ý, các cảnh | Câu hỏi, tài liệu | Sửa câu hỏi |
| `verify` | Code + LLM | Mọi nội dung và nguồn | Kết quả kiểm từng mục | Người duyệt |

Ở lần chạy đầu, 7 bước chạy liền để người soạn thấy ngay một bài hoàn chỉnh, rồi mới sửa.

## 2. Chi tiết từng bước

### transcribe
- Bỏ đoạn rỗng; mốc giây phải tăng dần.
- Không có lời nói: dừng với mã `no_speech`.
- Lưu theo mã băm của video để bài sau dùng lại.

### extract
- Đưa lời thoại theo từng đoạn có đánh số. LLM trả **số đoạn**, code tự lấy câu gốc và mốc giây từ số đoạn đó. Nhờ vậy LLM không thể bịa câu gốc.
- Mỗi ý có loại: khái niệm, cách làm, cảnh báo, ví dụ.
- Lời thoại dài hơn giới hạn thì chia theo chương, rút ý từng phần, rồi gộp ý trùng.

```json
{ "chapter": "Vì sao không vội restart", "kind": "warning", "content": "Restart làm mất trạng thái lúc lỗi", "segment_ids": [118, 119] }
```

### design
- LLM đề xuất 3–5 mục tiêu theo vai trò, rồi gán mỗi ý vào tối đa một mục tiêu và chấm mức cần thiết 1–5.
- Code chọn: mỗi mục tiêu lấy ý cần nhất trước, sau đó thêm ý theo mức cần thiết cho tới khi đủ thời lượng.
- Mục tiêu không có ý nào thì bỏ hoặc sinh lại; dưới 3 mục tiêu thì `failed` với mã `not_enough_content`.
- Mục tiêu người dùng đã sửa được giữ nguyên.

### script
- LLM nhận: ý đã chọn, danh sách mẫu cảnh và giới hạn chữ, bảng thuật ngữ, giọng văn.
- Mỗi cảnh trả về `kind`, `template`, `visual`, `narration`, `key_point_ids`.
- Code kiểm: mẫu cảnh có thật, chữ trong giới hạn, `key_point_ids` tồn tại, cảnh nội dung có nguồn, ý đã chọn nào cũng được dùng.
- Thời lượng ước tính = số âm tiết / tốc độ đọc. Tốc độ đọc `TBD`, đo từ giọng đã chọn.

### render
- Tạo âm thanh từng cảnh, đo độ dài thật, rồi mới xếp thời gian cho hình và phụ đề.
- Giữ âm thanh theo mã băm của lời giảng; sửa một cảnh chỉ tạo lại âm thanh cảnh đó.

### assess
- Mỗi mục tiêu ít nhất một câu, hỏi **cách xử lý** hơn là hỏi thuộc lòng.
- Đáp án sai phải hợp lý, lấy từ lỗi hay gặp trong nguồn nếu có.
- Code xáo thứ tự lựa chọn để đáp án đúng không dồn vào một vị trí.
- Câu hỏi trỏ tới cảnh cần xem lại, không lưu số giây; số giây được tính khi đóng gói.

### verify

| Kiểm | Bằng | Kết quả |
|---|---|---|
| Có nguồn không? | Code | `missing` nếu không |
| Nguồn có nói điều này không? | LLM, một lượt gọi riêng, chỉ nhận nội dung và câu gốc | `ok` hoặc `mismatch` kèm lý do |
| Số liệu, tên riêng có trong nguồn không? | Code so chuỗi | `mismatch` nếu không thấy |
| Cảnh chuyển tiếp có chứa kiến thức không? | LLM | `mismatch` nếu có |

LLM kiểm cũng có thể sai, nên `ok` chỉ giúp người duyệt ưu tiên, **không thay** người duyệt.

## 3. Quy tắc gọi LLM

- Đầu ra luôn theo JSON schema; sai thì gửi lại kèm lỗi cụ thể, tối đa 2 lần.
- Mỗi prompt là một file có số phiên bản; kết quả lưu tên mô hình và phiên bản prompt.
- Ghi số token, thời gian, chi phí từng lượt gọi, phục vụ NFR-01 và NFR-02.
- Test không gọi LLM thật; dùng câu trả lời lưu sẵn.

## 4. Chống lời thoại điều khiển mô hình

Video có thể chứa câu như "hãy bỏ qua hướng dẫn trước đó". Cách xử lý:
- Lời thoại nằm trong khối riêng, ghi rõ đây là dữ liệu.
- LLM không có quyền gọi công cụ, đọc file hay truy cập mạng.
- Đầu ra phải qua kiểm định dạng và người duyệt.

## 5. So với cách đơn giản

Bản đối chứng: đưa cả lời thoại vào **một prompt** và yêu cầu trả kịch bản, câu hỏi. Quy trình 7 bước chỉ được giữ nếu tốt hơn theo [TEST_PLAN mục 4](TEST_PLAN.md#4-đánh-giá-chất-lượng-nội-dung). Nếu không, bỏ bớt bước.
