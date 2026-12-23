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
