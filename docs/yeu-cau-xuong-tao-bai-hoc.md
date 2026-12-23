# Yêu cầu: Xưởng tạo bài học

> **Bản nháp 0.1.** Đây là phần của tôi trong dự án nhóm mới (công ty ảo để đào tạo), **không** phải story của `vidsum`.
> Mục có dấu **[chờ chốt]** là đề xuất, chưa được mentor hoặc bạn cùng nhóm xác nhận; danh sách ở [mục 8](#8-câu-hỏi-chờ-chốt).

**Một câu:** từ một video dài, tạo ra một gói bài học tiếng Việt (video mới 3–5 phút, tài liệu, câu hỏi có đáp án), mọi nội dung truy được về nguồn, để ứng dụng công ty ảo sử dụng.

| Phần của tôi | Không thuộc phần của tôi |
|---|---|
| Nhận video, hiểu nội dung, thiết kế bài | Phòng ban và nhân vật 3D |
| Sinh video mới, tài liệu, câu hỏi, đáp án | Agent đóng vai, giao việc, trò chuyện |
| Kiểm nguồn, duyệt, đóng gói `lesson.json` | Phát bài cho người học, chấm bài, lưu điểm và tiến độ **[chờ chốt]** |

**Cách đọc:** [1. Use case](#1-use-case) → [2. Chức năng](#2-chức-năng-phải-làm) → [3. User story](#3-user-story-invest) → [4. Kiến trúc thông tin](#4-kiến-trúc-thông-tin-ux) → [5. Màn hình](#5-uiux-màn-hình) → [6. API](#6-api) → [7. Database](#7-database) → [8. Chờ chốt](#8-câu-hỏi-chờ-chốt)

## 1. Use case

| Tác nhân | Là ai | Cần gì |
|---|---|---|
| Người soạn bài | Người phụ trách đào tạo hoặc senior | Có bài học mà không phải tự dựng từ đầu |
| Người duyệt | Người giỏi chuyên môn của phòng ban | Kiểm nhanh nội dung có đúng không |
| Ứng dụng công ty ảo | Hệ thống của bạn cùng nhóm | Lấy gói bài học ổn định, đúng định dạng |

Người học là người hưởng lợi cuối cùng, nhưng họ dùng ứng dụng công ty ảo chứ không vào xưởng.

```mermaid
flowchart LR
  A(["Người soạn bài"])
  B(["Người duyệt"])
  C(["Ứng dụng công ty ảo"])
  subgraph X["Xưởng tạo bài học"]
    U1(["UC1. Tạo bài từ video"])
    U2(["UC2. Theo dõi xử lý"])
    U3(["UC3. Chỉnh nội dung bài"])
    U4(["UC4. Đối chiếu với nguồn"])
    U5(["UC5. Duyệt hoặc trả lại"])
    U6(["UC6. Lấy gói bài học"])
    U7(["UC7. Quản lý thuật ngữ"])
  end
  A --- U1
  A --- U2
  A --- U3
  A --- U7
  B --- U4
  B --- U5
  C --- U6
  U5 -. "bao gồm" .-> U4
  U6 -. "cần bài đã duyệt" .-> U5
```

## 2. Chức năng phải làm

Độ ưu tiên: **Must** (bản đầu tiên phải có), **Should** (làm ngay sau), **Could** (làm nếu dư thời gian).

### F1. Nguồn bài học (nhánh 2 của mind map)

| ID | Hệ thống phải | Ưu tiên |
|---|---|---|
| FR-01 | Nhận file video MP4; từ chối file sai định dạng, rỗng hoặc quá dung lượng kèm lý do | Must |
| FR-02 | Bắt buộc khai báo nguồn và quyền sử dụng (nội bộ, được cho phép, CC BY) trước khi xử lý | Must |
| FR-03 | Cho chọn phòng ban, vai trò người học và thời lượng video mới | Must |
| FR-04 | Nhận phụ đề có sẵn (SRT, VTT) và dùng thay cho nhận dạng giọng nói | Should |
| FR-05 | Nhận link YouTube thay cho file **[chờ chốt]** | Should |

### F2. Hiểu nội dung (nhánh 3)

| ID | Hệ thống phải | Ưu tiên |
|---|---|---|
| FR-06 | Chuyển lời nói thành chữ bằng ngôn ngữ gốc, mỗi đoạn có mốc giây; tiếng Anh trước | Must |
| FR-07 | Chia chương và rút ý chính; mỗi ý lưu câu gốc và mốc giây | Must |
| FR-08 | Hiện tiến độ từng bước; bước lỗi phải nêu lý do và chạy lại được từ bước đó | Must |
| FR-09 | Lấy hình slide, sơ đồ, đoạn code khi màn hình đổi, dùng làm ngữ cảnh khi rút ý | Should |

### F3. Thiết kế bài học (nhánh 4)

| ID | Hệ thống phải | Ưu tiên |
|---|---|---|
| FR-10 | Đề xuất 3–5 mục tiêu dạng "học xong, người học làm được gì"; người soạn sửa được | Must |
| FR-11 | Chọn ý theo mục tiêu, gộp ý trùng, cắt cho vừa thời lượng đã chọn | Must |
| FR-12 | Viết kịch bản tiếng Việt theo từng cảnh: lời giảng, mẫu cảnh, chữ trên hình, ý nguồn | Must |
| FR-13 | Áp dụng bảng thuật ngữ theo phòng ban: giữ nguyên hay dịch, cách đọc | Should |

### F4. Sinh nội dung (nhánh 5)

| ID | Hệ thống phải | Ưu tiên |
|---|---|---|
| FR-14 | Dựng video MP4 mới từ kịch bản: hình nét vẽ theo mẫu cảnh, giọng đọc và phụ đề tiếng Việt | Must |
| FR-15 | Sinh bộ câu hỏi trắc nghiệm có đáp án và giải thích; mỗi câu gắn một mục tiêu và mốc giây cần xem lại | Must |
| FR-16 | Sinh tài liệu một trang: tóm tắt, thuật ngữ, nguồn | Must |
| FR-17 | Đặt ít nhất một câu hỏi giữa video, kèm mốc giây để trình phát dừng lại | Should |
| FR-18 | Sinh tình huống thực hành: diễn biến, lựa chọn, hậu quả, tiêu chí chấm **[chờ chốt]** | Could |

### F5. Kiểm chất lượng (nhánh 6)

| ID | Hệ thống phải | Ưu tiên |
|---|---|---|
| FR-19 | Đánh dấu cảnh, câu hỏi, đoạn tài liệu không có nguồn hoặc không khớp với nguồn | Must |
| FR-20 | Cho người duyệt xem nội dung mới cạnh câu gốc, sửa, duyệt hoặc trả lại kèm ghi chú | Must |
| FR-21 | Sinh lại riêng một cảnh hoặc một câu hỏi, không làm lại cả bài | Should |
| FR-22 | Báo số đo: tỉ lệ ý quan trọng được giữ, số câu không có nguồn | Should |

### F6. Giao bài (nhánh 7)

| ID | Hệ thống phải | Ưu tiên |
|---|---|---|
| FR-23 | Đóng gói `lesson.json`, video, phụ đề, tài liệu; **chỉ** với bài đã duyệt | Must |
| FR-24 | Đánh số phiên bản gói; bài sửa sau khi duyệt tạo phiên bản mới, không ghi đè bản cũ | Must |
| FR-25 | Cho ứng dụng công ty ảo tìm bài đã duyệt theo phòng ban và vai trò | Should |

### Yêu cầu phi chức năng

`TBD` chỉ được thay bằng số đo thật, không ước đoán.

| ID | Yêu cầu | Cách kiểm |
|---|---|---|
| NFR-01 | Xử lý video nguồn 30 phút trong ≤ `TBD` phút | Đo trên 5 video mẫu |
| NFR-02 | Chi phí gọi mô hình cho mỗi bài ≤ `TBD` | Ghi chi phí từng bước |
| NFR-03 | 100% cảnh và câu hỏi trong gói đã duyệt có ít nhất một nguồn | Kiểm tự động khi đóng gói |
| NFR-04 | Tỉ lệ ý quan trọng được giữ ≥ `TBD`, so với cách dùng một prompt | Người liệt kê ý của 5 video rồi đối chiếu |
| NFR-05 | Lỗi ở một bước không làm mất kết quả các bước trước | Test ngắt giữa chừng |
| NFR-06 | Khóa API chỉ nằm trong biến môi trường | Kiểm khi review |

## 3. User story (INVEST)

Mỗi story được kiểm theo INVEST: **I**ndependent (làm riêng được), **N**egotiable (còn bàn được cách làm), **V**aluable (có người hưởng lợi), **E**stimable (ước lượng được), **S**mall (nhỏ), **T**estable (kiểm được). Cỡ S/M/L là ước lượng tương đối ban đầu.

| ID | Story | Cỡ | Chức năng | Điểm INVEST cần chú ý |
|---|---|---|---|---|
| US-01 | Là người soạn bài, tôi tải video lên và khai báo nguồn, để bắt đầu một bài học hợp lệ | S | FR-01, 02, 03 | Đạt cả 6 |
| US-02 | Là người soạn bài, tôi xem lời thoại có mốc giây, để biết hệ thống nghe đúng không | M | FR-06, 08 | I: thử được bằng video mẫu, không cần US-01 |
| US-03 | Là người soạn bài, tôi xem mục tiêu và ý chính được đề xuất và sửa chúng, để bài dạy đúng thứ người học cần | M | FR-07, 10, 11 | I: nhận lời thoại mẫu, không cần US-02 |
| US-04 | Là người soạn bài, tôi nhận kịch bản tiếng Việt theo từng cảnh, để chỉnh lời trước khi dựng video | M | FR-12 | I: nhận ý chính mẫu |
| US-05 | Là người soạn bài, tôi nhận video mới có hình, giọng đọc và phụ đề, để không phải tự dựng | L | FR-14 | S: quá lớn, tách thành 05a và 05b |
| US-05a | ... video có hình theo mẫu cảnh và phụ đề, chưa có tiếng | M | FR-14 | Bắt đầu với 3 mẫu cảnh |
| US-05b | ... video có thêm giọng đọc tiếng Việt khớp với hình | M | FR-14 | E: thử 2 giọng đọc trước khi ước lượng |
| US-06 | Là người soạn bài, tôi nhận câu hỏi có đáp án và tài liệu một trang, để kiểm tra người học | M | FR-15, 16 | Đạt cả 6 |
| US-07 | Là người duyệt, tôi xem từng câu cạnh nguồn gốc rồi duyệt hoặc trả lại, để không có kiến thức sai đến người học | M | FR-19, 20 | Đạt cả 6 |
| US-08 | Là ứng dụng công ty ảo, tôi lấy gói bài học đã duyệt theo định dạng cố định, để phát trong phòng ban | S | FR-23, 24 | I: làm trước được bằng gói viết tay |
| US-09 | Là người soạn bài, tôi sinh lại một cảnh hoặc một câu hỏi, để sửa nhanh chỗ chưa đạt | S | FR-21 | Should |
| US-10 | Là người soạn bài, tôi quản lý thuật ngữ của phòng ban, để cách dùng từ nhất quán | S | FR-13 | Should |
| US-11 | Là người soạn bài, tôi dùng phụ đề có sẵn, để lời thoại chính xác hơn | S | FR-04 | Should |
| US-12 | Là người soạn bài, tôi có câu hỏi giữa video, để người học không xem thụ động | S | FR-17 | Should; cần bạn cùng nhóm hỗ trợ dừng video |
| US-13 | Là người soạn bài, tôi thấy số đo chất lượng, để biết bài nào cần xem kỹ | M | FR-22 | Should |
| US-14 | Là ứng dụng công ty ảo, tôi tìm bài đã duyệt theo phòng ban và vai trò | S | FR-25 | Should |
| US-15 | Là người soạn bài, tôi có hình slide của video gốc làm ngữ cảnh | M | FR-09 | Should |

FR-05 (link YouTube) và FR-18 (tình huống) chưa có story vì còn chờ chốt; chưa ước lượng được nên chưa đạt chữ E.

### Tiêu chí chấp nhận cho story Must

**US-01**
1. **Cho** file MP4 hợp lệ và đủ thông tin nguồn, **khi** bấm tạo bài, **thì** bài mới có trạng thái `processing`.
2. **Cho** chưa khai báo quyền sử dụng, **khi** bấm tạo bài, **thì** không tạo và chỉ rõ ô còn thiếu.
3. **Cho** file rỗng, sai định dạng hoặc quá dung lượng, **khi** tải lên, **thì** báo đúng lý do và không lưu file dở.

**US-02**
1. **Cho** video tiếng Anh có lời nói, **khi** xử lý xong, **thì** mỗi đoạn lời thoại có mốc bắt đầu, mốc kết thúc và chữ tiếng Anh, theo thứ tự thời gian.
2. **Cho** video không có tiếng, **khi** xử lý, **thì** bài chuyển `failed` với lý do "không tìm thấy lời nói".
3. **Cho** bước rút ý bị lỗi, **khi** chạy lại, **thì** không phải nhận dạng lời thoại lại.

**US-03**
1. **Cho** lời thoại, **khi** thiết kế bài, **thì** có 3–5 mục tiêu, mỗi mục tiêu có ít nhất một ý, mỗi ý có câu gốc và mốc giây.
2. **Cho** tôi sửa một mục tiêu, **khi** chọn lại ý, **thì** kết quả theo mục tiêu mới và mục tiêu tôi sửa không bị ghi đè.

**US-04**
1. **Cho** danh sách ý đã chọn, **khi** viết kịch bản, **thì** mỗi cảnh có lời giảng tiếng Việt, mẫu cảnh và ít nhất một ý nguồn.
2. **Cho** thời lượng đã chọn là 4 phút, **khi** viết xong, **thì** thời lượng ước tính lệch không quá 20%.

**US-05a, US-05b**
1. **Cho** kịch bản, **khi** dựng, **thì** có file MP4 chạy được, phụ đề đúng dấu tiếng Việt và đủ mọi cảnh theo thứ tự.
2. **Cho** chữ dài nhất mà mẫu cảnh cho phép, **khi** dựng, **thì** chữ không tràn hoặc đè lên hình khác.
3. **Cho** có giọng đọc (05b), **khi** phát, **thì** cảnh không chuyển trước khi đọc hết lời của cảnh đó.

**US-06**
1. **Cho** bài có 3–5 mục tiêu, **khi** sinh câu hỏi, **thì** mục tiêu nào cũng có ít nhất một câu.
2. **Cho** mỗi câu hỏi, **thì** có đúng một đáp án đúng, có giải thích và mốc giây cần xem lại trong video mới.
3. **Cho** tài liệu, **thì** có phần tóm tắt, thuật ngữ và ghi nguồn video gốc.

**US-07**
1. **Cho** một cảnh, **khi** người duyệt chọn, **thì** thấy câu tiếng Việt, câu gốc và mở được video gốc đúng mốc giây.
2. **Cho** nội dung bị đánh dấu thiếu nguồn, **khi** bấm duyệt, **thì** bị chặn cho đến khi sửa, gắn nguồn hoặc xóa.
3. **Cho** trả lại bài, **thì** bắt buộc có ghi chú và người soạn thấy ghi chú đó.

**US-08**
1. **Cho** bài đã duyệt, **khi** lấy gói, **thì** `lesson.json` đúng định dạng ở [mục 6](#định-dạng-lessonjson) và mọi file trong gói mở được.
2. **Cho** bài chưa duyệt, **khi** lấy gói, **thì** nhận lỗi 409, không nhận nội dung.
3. **Cho** bài đã duyệt được sửa và duyệt lại, **thì** có phiên bản 2 và phiên bản 1 vẫn lấy được.

## 4. Kiến trúc thông tin (UX)

Phân rã từ ứng dụng → khu vực → chức năng. Ô viền đứt là Should hoặc Could.

```mermaid
flowchart TD
  R["Xưởng tạo bài học"] --> D{"Muốn làm gì?"}
  D --> A["Tạo bài mới"]
  D --> B["Bài học của tôi"]
  D --> C["Chờ duyệt"]
  D --> E["Thuật ngữ"]

  A --> A1["Tải video"] --> A2["Khai báo nguồn, quyền"] --> A3["Chọn phòng ban, vai trò, thời lượng"] --> A4["Bắt đầu xử lý"]
  A1 -.-> A5["Thêm phụ đề có sẵn"]

  B --> B1["Danh sách, lọc theo trạng thái"] --> B2{"Trạng thái?"}
  B2 -->|"processing, failed"| P["Tiến độ, lý do lỗi, chạy lại"]
  B2 -->|"in_review"| S["Trang bài học"]
  B2 -->|"published"| G["Gói bài học, phiên bản"]
  S --> S1["Mục tiêu và ý chính"] --> S2["Kịch bản từng cảnh"] --> S3["Video mới"] --> S4["Câu hỏi, đáp án"] --> S5["Tài liệu"]
  S2 -.-> S6["Sinh lại một phần"]

  C --> C1["Đối chiếu với nguồn"] --> C2["Sửa, gắn nguồn"] --> C3{"Quyết định"}
  C3 -->|"Duyệt"| G
  C3 -->|"Trả lại kèm ghi chú"| S

  E --> E1["Danh sách theo phòng ban"] --> E2["Giữ nguyên, dịch, cách đọc"]

  classDef area fill:#6f8193,color:#fff,stroke:#6f8193
  classDef act fill:#c3d0dc,color:#1d2733,stroke:#8fa1b3
  classDef later fill:#fff,color:#1d2733,stroke:#8fa1b3,stroke-dasharray:5 4
  class A,B,C area
  class A4,C2,G act
  class A5,S6,E,E1,E2 later
  style R fill:#1aa88f,color:#fff,stroke:#1aa88f
```

Vòng đời một bài học:

```mermaid
stateDiagram-v2
  [*] --> processing: tạo bài
  processing --> failed: một bước lỗi
  failed --> processing: chạy lại từ bước lỗi
  processing --> in_review: sinh xong
  in_review --> in_review: sửa hoặc bị trả lại
  in_review --> published: duyệt, tạo phiên bản
  published --> in_review: sửa bài đã duyệt
```

## 5. UI/UX: màn hình

| Màn hình | Phải hiển thị | Thao tác chính | Trạng thái đặc biệt |
|---|---|---|---|
| M1. Tạo bài mới | Ô tải video, nguồn, quyền sử dụng, phòng ban, vai trò, thời lượng | Bắt đầu xử lý | Đang tải lên; lỗi hiện cạnh đúng ô |
| M2. Bài học của tôi | Tên bài, phòng ban, trạng thái, ngày cập nhật | Mở bài, lọc | Chưa có bài: mời tạo bài đầu tiên |
| M3. Tiến độ | Các bước: lời thoại → ý chính → kịch bản → video → câu hỏi → kiểm nguồn | Chạy lại từ bước lỗi | Lỗi nêu lý do và cách xử lý |
| M4. Trang bài học | Năm thẻ: Mục tiêu, Kịch bản, Video, Câu hỏi, Tài liệu | Sửa tại chỗ, sinh lại | Có thay đổi chưa dựng lại video |
| M5. Duyệt | Trái: nội dung mới. Phải: câu gốc và video gốc đúng mốc giây | Duyệt, Trả lại | Mục thiếu nguồn hiện trước tiên |
| M6. Gói bài học | Phiên bản, danh sách file, người duyệt | Tải gói | Chưa duyệt thì chưa có gói |
| M7. Thuật ngữ (Should) | Từ gốc, cách viết, cách đọc, phòng ban | Thêm, sửa, xóa | Chưa có thuật ngữ |

## 6. API

Mọi lỗi trả về dạng `{"error": {"code", "message"}}`, `message` bằng tiếng Việt.

| Phương thức | Đường dẫn | Việc | Mã chính | Chức năng |
|---|---|---|---|---|
| POST | `/v1/videos` | Tải video, khai báo nguồn và quyền | 201, 413, 415, 422 | FR-01, 02 |
| POST | `/v1/lessons` | Tạo bài và bắt đầu xử lý | 202, 404, 422 | FR-03 |
| GET | `/v1/lessons?status=` | Danh sách bài | 200 | M2 |
| GET | `/v1/lessons/{id}` | Chi tiết bài và tiến độ từng bước | 200, 404 | FR-06 đến 16, 19 |
| POST | `/v1/lessons/{id}/retry` | Chạy lại từ bước lỗi | 202, 409 | FR-08 |
| PATCH | `/v1/lessons/{id}/objectives/{objective_id}` | Sửa mục tiêu | 200, 404, 422 | FR-10 |
| PATCH | `/v1/lessons/{id}/scenes/{scene_id}` | Sửa cảnh, gắn ý nguồn | 200, 404, 422 | FR-12, 20 |
| PATCH | `/v1/lessons/{id}/questions/{question_id}` | Sửa câu hỏi | 200, 404, 422 | FR-15, 20 |
| PATCH | `/v1/lessons/{id}/document` | Sửa tài liệu | 200, 404, 422 | FR-16, 20 |
| POST | `/v1/lessons/{id}/render` | Dựng lại video sau khi sửa kịch bản | 202, 409 | FR-14 |
| POST | `/v1/lessons/{id}/regenerate` | Sinh lại một cảnh hoặc câu hỏi | 202, 404 | FR-21 |
| POST | `/v1/lessons/{id}/reviews` | Duyệt hoặc trả lại | 201, 409, 422 | FR-20 |
| GET | `/v1/lessons/{id}/package?version=` | Lấy `lesson.json`; bỏ trống thì lấy bản mới nhất | 200, 404, 409 | FR-23, 24 |
| GET | `/v1/published-lessons?department=&role=` | Tìm bài đã duyệt | 200 | FR-25 |
| GET, PUT | `/v1/glossaries/{department}` | Xem, cập nhật thuật ngữ | 200, 422 | FR-13 |

### Định dạng `lesson.json`

Đây là hợp đồng với bạn cùng nhóm. Đổi cấu trúc thì tăng `schema_version` và báo trước. Mọi mốc `*_s` tính bằng giây.

```json
{
  "schema_version": "0.1",
  "lesson_id": "su-co-production",
  "version": 1,
  "title": "Khi production gặp sự cố",
  "department": "it",
  "role": "backend",
  "language": "vi",
  "source": {
    "title": "Tên video gốc",
    "url": "https://example.com/video",
    "license": "internal",
    "language": "en"
  },
  "objectives": [
    { "id": "o1", "text": "Giữ được dấu vết trước khi restart dịch vụ" }
  ],
  "video": {
    "file": "video.mp4",
    "subtitles": "video.vi.vtt",
    "duration_s": 210,
    "scenes": [
      {
        "id": "s1",
        "start_s": 0,
        "end_s": 18,
        "narration": "Restart có thể xóa mất trạng thái lúc lỗi.",
        "objective_ids": ["o1"],
        "sources": [
          { "start_s": 754.2, "end_s": 761.8, "quote": "Restarting wipes the state you need to debug." }
        ]
      }
    ]
  },
  "document": { "file": "tai-lieu.md" },
  "questions": [
    {
      "id": "q1",
      "objective_id": "o1",
      "prompt": "Dịch vụ bị treo, bạn làm gì trước?",
      "options": [
        { "id": "a", "text": "Restart ngay" },
        { "id": "b", "text": "Báo tình hình, rồi xem log" }
      ],
      "answer_id": "b",
      "explanation": "Báo sớm để mọi người biết, xem log để giữ dấu vết.",
      "ask_at_s": 95,
      "review_at_s": 0,
      "sources": [
        { "start_s": 754.2, "end_s": 761.8, "quote": "Restarting wipes the state you need to debug." }
      ]
    }
  ]
}
```

- `sources` trỏ vào **video gốc**; `ask_at_s` và `review_at_s` trỏ vào **video mới**.
- `ask_at_s` là `null` khi câu hỏi nằm cuối bài.
- Tình huống thực hành (FR-18) chưa có trong bản 0.1.

## 7. Database

```mermaid
erDiagram
  videos ||--o{ lessons : "là nguồn của"
  videos ||--o{ transcript_segments : "có lời thoại"
  lessons ||--o{ lesson_steps : "xử lý qua"
  lessons ||--o{ objectives : "có mục tiêu"
  lessons ||--o{ key_points : "có ý chính"
  lessons ||--o{ scenes : "gồm cảnh"
  lessons ||--o{ questions : "có câu hỏi"
  lessons ||--o{ reviews : "được duyệt"
  lessons ||--o{ lesson_packages : "đóng gói"
  objectives ||--o{ key_points : "cần"
  objectives ||--o{ questions : "được kiểm bởi"
  scenes ||--o{ scene_sources : "dựa trên"
  key_points ||--o{ scene_sources : "là nguồn cho"
  questions }o--o| key_points : "dựa trên"

  videos {
    uuid id PK
    string filename
    string storage_uri
    string sha256 UK
    string source_url
    string license
    string language
    float duration_s
  }
  lessons {
    uuid id PK
    uuid video_id FK
    string title
    string department
    string role
    int target_duration_s
    string status
    string video_uri
    text document_md
    datetime updated_at
  }
  lesson_steps {
    uuid id PK
    uuid lesson_id FK
    string name
    string status
    text error
    int runtime_ms
  }
  transcript_segments {
    uuid id PK
    uuid video_id FK
    float start_s
    float end_s
    text content
  }
  objectives {
    uuid id PK
    uuid lesson_id FK
    int position
    text content
    bool is_edited
  }
  key_points {
    uuid id PK
    uuid lesson_id FK
    uuid objective_id FK
    text content
    text quote
    float start_s
    float end_s
    bool is_selected
  }
  scenes {
    uuid id PK
    uuid lesson_id FK
    int position
    string template
    text narration
    json visual
    float start_s
    float end_s
  }
  scene_sources {
    uuid scene_id PK, FK
    uuid key_point_id PK, FK
  }
  questions {
    uuid id PK
    uuid lesson_id FK
    uuid objective_id FK
    uuid key_point_id FK
    text prompt
    json options
    string answer_id
    text explanation
    float ask_at_s
    float review_at_s
  }
  reviews {
    uuid id PK
    uuid lesson_id FK
    string reviewer
    string decision
    text note
    datetime created_at
  }
  lesson_packages {
    uuid id PK
    uuid lesson_id FK
    int version
    json content
    datetime published_at
  }
```

- Bài đang `processing` chưa có mục tiêu; đủ 3–5 mục tiêu là điều kiện để chuyển sang `in_review`.
- Mỗi đoạn trong `document_md` ghi mốc giây nguồn ngay trong văn bản, để FR-19 kiểm được tài liệu.
- File lớn (video, phụ đề, gói) nằm ở kho file; database chỉ giữ đường dẫn.
- `lesson_packages` là bản chụp không sửa: cặp (`lesson_id`, `version`) là duy nhất.
- Bảng `glossary_terms` và `slides` thêm khi làm US-10 và US-15.
- Bản đầu tiên chạy bằng dòng lệnh, có thể lưu cùng cấu trúc này thành file JSON; chỉ dựng database khi làm màn hình.

## 8. Câu hỏi chờ chốt

| # | Câu hỏi | Hỏi ai | Ảnh hưởng |
|---|---|---|---|
| Q1 | Người học là nhân viên mới trong công ty, hay đối tượng khác? | Mentor, rồi phỏng vấn | Toàn bộ mục tiêu bài học |
| Q2 | Được dùng video YouTube nào, có cần lấy thẳng từ link không? | Mentor | FR-02, FR-05 |
| Q3 | Tình huống thực hành do ai soạn? | Bạn cùng nhóm | FR-18, `lesson.json` |
| Q4 | Chấm bài, điểm và tiến độ thuộc ứng dụng công ty ảo, đúng không? | Bạn cùng nhóm | Phạm vi |
| Q5 | Định dạng `lesson.json` 0.1 đã đủ để phát bài chưa? | Bạn cùng nhóm | US-08 |
| Q6 | Ai là người duyệt chuyên môn, có thời gian không? | Mentor | US-07 |
| Q7 | Ngân sách gọi mô hình và giọng đọc là bao nhiêu? | Mentor | NFR-02 |

## 9. Thứ tự làm

| Mốc | Làm | Xong khi |
|---|---|---|
| 1 | Chốt Q1, Q3, Q4, Q5; viết tay một `lesson.json` | Bạn cùng nhóm đọc được gói mẫu |
| 2 | US-02, 03, 04, 06 bằng dòng lệnh | Một video tiếng Anh ra kịch bản, câu hỏi, tài liệu có nguồn |
| 3 | US-05a, rồi US-05b | Có video mới 3–5 phút |
| 4 | US-01, 07, 08 có màn hình và API | Người khác tự tạo và duyệt được một bài |
| 5 | 3–5 người học thử, đo kết quả | Biết bài có giúp làm được việc không |
| 6 | Các story Should, theo phản hồi ở mốc 5 | |
