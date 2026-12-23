# Kiến trúc thông tin

## 1. Bản đồ ứng dụng

Từ ứng dụng → khu vực → chức năng. Ô viền đứt là Should hoặc Could.

```mermaid
flowchart TD
  R["Xưởng tạo bài học"] --> D{"Muốn làm gì?"}
  D --> A["Tạo bài mới"]
  D --> B["Bài học"]
  D --> C["Chờ duyệt"]
  D --> E["Thuật ngữ"]
  A --> A1["Tải video"] --> A2["Nguồn, quyền sử dụng"] --> A3["Phòng ban, vai trò, thời lượng"] --> A4["Tạo bài"]
  A1 -.-> A5["Phụ đề có sẵn"]
  B --> B1["Danh sách"] --> B2{"Trạng thái?"}
  B2 -->|"processing, failed"| P["Tiến độ, chạy lại"]
  B2 -->|"draft"| S["Trang bài học"]
  B2 -->|"published"| G["Gói bài học"]
  C --> C1["Đối chiếu với nguồn"] --> C3{"Quyết định"}
  C3 -->|"Duyệt"| G
  C3 -->|"Trả lại"| S
  E --> E1["Theo phòng ban"] --> E2["Từ gốc, cách viết, cách đọc"]
  classDef area fill:#5d6f82,color:#fff,stroke:#5d6f82
  classDef act fill:#c3d0dc,color:#1d2733,stroke:#8fa1b3
  classDef later fill:#fff,color:#1d2733,stroke:#8fa1b3,stroke-dasharray:5 4
  class A,B,C area
  class A4,G act
  class A5,E,E1,E2 later
  style R fill:#0f7a66,color:#fff,stroke:#0f7a66
```

Bên trong Trang bài học:

```mermaid
flowchart LR
  S["Trang bài học"] --> T1["Mục tiêu"]
  S --> T2["Kịch bản"]
  S --> T3["Video"]
  S --> T4["Câu hỏi"]
  S --> T5["Tài liệu"]
  T1 --> F1["Sửa mục tiêu, bỏ hoặc thêm ý"]
  T2 --> F2["Sửa lời, mẫu cảnh, nguồn"]
  T2 -.-> F6["Sinh lại một cảnh"]
  T3 --> F3["Xem, dựng lại"]
  T4 --> F4["Sửa câu, đáp án, giải thích"]
  T5 --> F5["Sửa từng mục"]
  S --> Z["Gửi duyệt"]
```

## 2. Điều hướng và đường dẫn

| Khu vực | Đường dẫn | Màn hình | Ghi chú |
|---|---|---|---|
| Bài học (trang chủ) | `/bai-hoc` | M2 | Mở đầu tiên vì đây là nơi quay lại nhiều nhất |
| Tạo bài mới | `/bai-hoc/moi` | M1 | Nút chính trên mọi trang |
| Tiến độ | `/bai-hoc/{id}/tien-do` | M3 | Tự chuyển sang M4 khi xong |
| Trang bài học | `/bai-hoc/{id}` | M4 | Thẻ đang mở nằm trong đường dẫn: `?the=kich-ban` |
| Gói bài học | `/bai-hoc/{id}/goi` | M6 | |
| Chờ duyệt | `/duyet` | M2 đã lọc | Có số bài đang chờ |
| Duyệt một bài | `/duyet/{id}` | M5 | |
| Thuật ngữ | `/thuat-ngu/{phong-ban}` | M7 | Should |

## 3. Vòng đời bài học

```mermaid
stateDiagram-v2
  [*] --> processing: tạo bài
  processing --> failed: một bước lỗi
  failed --> processing: chạy lại
  processing --> draft: sinh xong
  draft --> processing: dựng hoặc sinh lại
  draft --> in_review: gửi duyệt
  in_review --> draft: trả lại
  in_review --> published: duyệt
  published --> draft: sửa
```

| Trạng thái | Tên hiển thị | Ai làm gì tiếp |
|---|---|---|
| `processing` | Đang xử lý | Chờ |
| `failed` | Bị lỗi | Người soạn chạy lại |
| `draft` | Bản nháp | Người soạn sửa, gửi duyệt |
| `in_review` | Chờ duyệt | Người duyệt quyết định; không ai sửa được |
| `published` | Đã phát hành | Ứng dụng công ty ảo lấy gói |

Bài `draft` có thể vẫn có gói cũ đang phát. Danh sách phải hiện rõ: "Bản nháp, đang phát phiên bản 1".

## 4. Thứ bậc thông tin trên danh sách

1. Tên bài. 2. Trạng thái và việc cần làm tiếp. 3. Phòng ban, vai trò. 4. Lần cập nhật cuối.

Sắp xếp mặc định: bài cần người dùng xử lý (`failed`, `draft` bị trả lại) lên đầu, rồi theo lần cập nhật.

## 5. Phân rã chi tiết từng khu vực

Đọc từ trái sang: khu vực → chức năng → nội dung bên trong. Màu xám đậm là chức năng, xám nhạt là hành động, viền đứt là Should.

### Tạo bài mới

```mermaid
flowchart LR
  A["Tạo bài mới"] --> A1["Tải video<br/>FR-01"] --> A1a["1. Chọn hoặc kéo file MP4<br/>2. Kiểm định dạng, dung lượng<br/>3. Phần trăm tải, Hủy"]
  A --> A2["Nguồn, quyền<br/>FR-02"] --> A2a["1. Tên video<br/>2. Link hoặc tên người giữ<br/>3. Nội bộ, được phép, CC BY<br/>4. Ngôn ngữ gốc"]
  A --> A3["Người học<br/>FR-03"] --> A3a["1. Phòng ban<br/>2. Vai trò<br/>3. Video mới 3, 4, 5 phút"]
  A -.-> A4["Phụ đề có sẵn<br/>FR-04"] -.-> A4a["1. File SRT, VTT<br/>2. Báo dòng lỗi"]
  A --> A5["Tạo bài"]
  classDef area fill:#0f7a66,color:#fff,stroke:#0f7a66
  classDef fn fill:#5d6f82,color:#fff,stroke:#5d6f82
  classDef box fill:#fff,color:#1d2733,stroke:#8fa1b3,text-align:left
  classDef act fill:#c3d0dc,color:#1d2733,stroke:#8fa1b3
  classDef later fill:#fff,color:#1d2733,stroke:#8fa1b3,stroke-dasharray:5 4
  class A area
  class A1,A2,A3 fn
  class A1a,A2a,A3a box
  class A5 act
  class A4,A4a later
```

### Bài học

```mermaid
flowchart LR
  B["Bài học"] --> L["Danh sách"] --> La["1. Lọc trạng thái, phòng ban<br/>2. Tìm theo tên<br/>3. Việc cần làm tiếp"]
  B --> P["Tiến độ<br/>FR-06, 07, 08"] --> Pa["1. Bảy bước xử lý<br/>2. Lý do lỗi<br/>3. Chạy lại từ bước lỗi"]
  B --> O["Mục tiêu<br/>FR-10, 11"] --> Oa["1. Sửa mục tiêu<br/>2. Chọn, bỏ ý chính<br/>3. Câu gốc, mốc giây"]
  B --> S["Kịch bản<br/>FR-12"] --> Sa["1. Lời giảng<br/>2. Mẫu cảnh, chữ trên hình<br/>3. Nguồn của cảnh"]
  B --> V["Video<br/>FR-14"] --> Va["1. Xem, nhảy tới cảnh<br/>2. Phụ đề<br/>3. Dựng lại khi kịch bản đổi"]
  B --> Q["Câu hỏi<br/>FR-15"] --> Qa["1. Câu, lựa chọn, đáp án<br/>2. Giải thích<br/>3. Cảnh để xem lại"]
  B --> T["Tài liệu<br/>FR-16"] --> Ta["1. Tóm tắt<br/>2. Thuật ngữ<br/>3. Ghi nguồn"]
  B --> G["Gói bài học<br/>FR-23, 24"] --> Ga["1. Các phiên bản<br/>2. Người duyệt, thời điểm<br/>3. Tải lesson.json"]
  B -.-> X["Bổ sung"] -.-> Xa["1. Sinh lại một mục, FR-21<br/>2. Câu hỏi giữa video, FR-17<br/>3. Số đo chất lượng, FR-22<br/>4. Ý từ slide, FR-09"]
  B --> Z["Gửi duyệt<br/>FR-19, 26"]
  classDef area fill:#0f7a66,color:#fff,stroke:#0f7a66
  classDef fn fill:#5d6f82,color:#fff,stroke:#5d6f82
  classDef box fill:#fff,color:#1d2733,stroke:#8fa1b3,text-align:left
  classDef act fill:#c3d0dc,color:#1d2733,stroke:#8fa1b3
  classDef later fill:#fff,color:#1d2733,stroke:#8fa1b3,stroke-dasharray:5 4
  class B area
  class L,P,O,S,V,Q,T,G fn
  class La,Pa,Oa,Sa,Va,Qa,Ta,Ga box
  class Z act
  class X,Xa later
```

### Chờ duyệt và Thuật ngữ

```mermaid
flowchart LR
  C["Chờ duyệt"] --> C1["Mục cần xem trước<br/>FR-19"] --> C1a["1. Mục không khớp nguồn<br/>2. Lý do bị đánh dấu<br/>3. Xác nhận đã xem"]
  C --> C2["Đối chiếu<br/>FR-20"] --> C2a["1. Câu tiếng Việt<br/>2. Câu gốc<br/>3. Video gốc đúng mốc giây"]
  C --> C3["Ghi chú<br/>FR-20"] --> C3a["1. Theo từng mục<br/>2. Chung cho cả bài"]
  C --> C4{"Quyết định"} --> C5["Duyệt: tạo phiên bản mới"]
  C4 --> C6["Trả lại: về bản nháp"]
  E["Thuật ngữ"] -.-> E1["Theo phòng ban<br/>FR-13"] -.-> E1a["1. Từ gốc<br/>2. Cách viết<br/>3. Cách đọc<br/>4. Ghi chú"]
  classDef area fill:#0f7a66,color:#fff,stroke:#0f7a66
  classDef fn fill:#5d6f82,color:#fff,stroke:#5d6f82
  classDef box fill:#fff,color:#1d2733,stroke:#8fa1b3,text-align:left
  classDef act fill:#c3d0dc,color:#1d2733,stroke:#8fa1b3
  classDef later fill:#fff,color:#1d2733,stroke:#8fa1b3,stroke-dasharray:5 4
  class C area
  class C1,C2,C3 fn
  class C1a,C2a,C3a box
  class C5,C6 act
  class E,E1,E1a later
```

Không nằm trên giao diện: FR-25 (chỉ có API cho ứng dụng công ty ảo). Chưa vẽ vì chờ chốt: FR-05, FR-18.
