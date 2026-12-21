# PRD: vidsum, tóm tắt video dài thành bảng khung hình

- **Phiên bản:** 0.1 (khung, 2026-12-21)
- **Trạng thái:** Nháp. Các mục `TBD` được chốt sau khi nghiên cứu đối thủ ở ngày 1.
- **Tài liệu liên quan:** [README](../../README.md) (nghiên cứu và lý do chọn đề tài),
  [user-stories.md](user-stories.md), [nfr.md](nfr.md), [api-contract.md](api-contract.md)

## 1. Vấn đề

Video dài, quay liền, không có điểm cắt cảnh và không có lời nói (camera giám sát, công trường,
camera hành trình, livestream, ghi hình cuộc họp) mất hàng giờ để xem. Công cụ hiện có không giải
quyết tốt:

- Công cụ lấy khung theo quy tắc (FFmpeg, PySceneDetect, PyMovieprint) lấy đều theo thời gian
  hoặc theo điểm cắt cảnh: bỏ sót sự kiện ngắn, cho ra nhiều khung trùng khi cảnh lặp lại, và gần
  như không ra khung nào khi video không có điểm cắt.
- Công cụ AI hiểu video (NotebookLM, Eightify, Recall, ...) chủ yếu dựa vào lời nói hoặc phụ đề,
  nên bất lực với video không lời; đầu ra là văn bản, không phải bảng khung hình.

## 2. Mục tiêu

| # | Mục tiêu | Đo bằng |
|---|---|---|
| G1 | Người xem nắm nội dung một video dài trong vài giây qua K khung | Demo trên video camera dài; so mù với người xem (nếu kịp) |
| G2 | Đúng K khung, ít trùng, bắt được sự kiện ngắn | F1 trên SumMe, TVSum và QFVS, độ chính xác và độ bao phủ khi ghép khung trên VSUMM, tỉ lệ sự kiện bắt được trên tập con ActivityNet Captions |
| G3 | Chứng minh giá trị so với công cụ thật, trên cùng dữ liệu | Bảng so sánh với FFmpeg, PySceneDetect, PyMovieprint, uniform, random (cùng video, cùng K) |
| G4 | Người khác dùng được | Web app + API + thư viện Python; chạy toàn hệ thống bằng một lệnh `docker compose up` |
| G5 | Code đạt chuẩn chất lượng | Cổng CI xanh; quy tắc trong [AGENTS.md](../../AGENTS.md) mục 5 |

**Không phải mục tiêu** (non-goals):
- Thắng các phương pháp có giám sát trên SumMe / TVSum.
- Xử lý luồng camera trực tiếp (real-time).
- Chứng minh định lý mới.
- Giao diện React đầy đủ, hệ thống tài khoản người dùng, thanh toán.

## 3. Người dùng

| Persona | Nhu cầu chính | Kênh dùng |
|---|---|---|
| Nhân viên an ninh / vận hành tòa nhà | Xem nhanh cả ngày camera dưới dạng vài chục khung | Web app |
| Kỹ sư giám sát công trình | Tổng hợp tiến độ từ video hiện trường | Web app |
| Đội sản phẩm video / AI | Lấy khung đại diện như một dịch vụ dùng chung; tiền xử lý cho video LLM | API, thư viện Python |
| Người dùng phổ thông | Tải video lên, nhận bảng khung hình, tải về | Web app |

## 4. Phạm vi (2 tuần)

**TRONG phạm vi**
- Lấy mẫu khung, trích đặc trưng CLIP / SigLIP có cache.
- Chọn K khung bằng submodular (độ phủ + độ liên quan), Greedy / Lazy Greedy.
- Truy vấn bằng chữ; giải thích vì sao mỗi khung được chọn.
- Bọc các đối thủ và chạy benchmark trên các bộ dữ liệu công khai.
- API bất đồng bộ (job), web app Streamlit, thư viện Python, docker compose.

**NGOÀI phạm vi** (để sau): luồng camera trực tiếp, React, nhiều người dùng có phân quyền,
triển khai cloud thật, tìm kiếm khung xuyên nhiều video (pgvector), bao phủ bão hòa của MRSC-D
(giả thuyết H2 trong nghiên cứu gốc không được ủng hộ: facility location vẫn ít trùng hơn,
xem README mục 2.2).

**Tùy chọn nếu kịp** (Could): chế độ chất lượng dùng điểm LLM, chú thích khung bằng VLM, thước đo
hỏi đáp bằng VLM, điểm chất lượng ảnh, ablation bao phủ theo cụm của MRSC-D (US-25).

Chi tiết từng tính năng và độ ưu tiên: [user-stories.md](user-stories.md).

## 5. Chỉ số thành công

| Chỉ số | Ngưỡng |
|---|---|
| Benchmark | Có bảng so sánh đủ các đối thủ ở mục G3 trên ít nhất QFVS + TVSum; báo trung thực cả trường hợp thua |
| Hiệu năng | Thời gian xử lý mỗi giờ video ≤ `TBD` (xem [nfr.md](nfr.md)) |
| Sản phẩm | Tất cả story mức **Must** đạt tiêu chí chấp nhận |
| Chất lượng | CI xanh; coverage lõi ≥ 90% |
| Demo | Chạy trọn luồng trên ít nhất một video camera dài thật |

## 6. Giả định và rủi ro

Chi tiết ở [README mục 9](../../README.md). Tóm tắt:
- Có thể không thắng cách lấy đều theo thời gian: vẫn báo cáo trung thực kèm lý do.
- Ma trận N×N tốn bộ nhớ với video rất dài: cần làm thưa bằng kNN.
- Giấy phép dữ liệu: chỉ dùng cho nghiên cứu nội bộ, không phân phối lại (xem [data/README.md](../../data/README.md)).
- GPU là tùy chọn (ADR 0005): trích đặc trưng nhanh hơn khoảng 8,3 lần trên RTX 3050 Laptop, nhưng máy không có GPU vẫn chạy được bằng CPU; số đo NFR phải ghi rõ chế độ.

## 7. Câu hỏi mở

| # | Câu hỏi | Chốt khi |
|---|---|---|
| Q1 | Độ dài video tối đa hỗ trợ? | Ngày 1, sau khi đo thời gian trích đặc trưng |
| Q2 | Worker chạy CPU hay GPU? | **Đã chốt** ([ADR 0003](../adr/0003-worker-dung-torch-cpu.md), [0005](../adr/0005-worker-gpu-tuy-chon.md)): mặc định CPU, GPU tùy chọn qua `docker-compose.gpu.yml` |
| Q3 | Dữ liệu "phi thương mại" có dùng được khi làm trong thời gian thực tập không? | Hỏi mentor, ngày 1 |
| Q4 | Video người dùng tải lên được giữ bao lâu? | Trước ngày 8 |
| Q5 | Giá trị mặc định của K và λ? | Sau ablation, ngày 7 |
| Q6 | Công thức chính xác của bao phủ theo cụm trong MRSC-D (không có mã nguồn gốc)? | Trích từ báo cáo trước ngày 7 (US-25) |

## 8. Mốc

| Ngày | Mốc |
|---|---|
| 1 | Nghiên cứu đối thủ; chốt PRD, danh sách story, NFR |
| 2 | Pipeline đặc trưng |
| 3–4 | Lõi chọn khung đã kiểm chứng |
| 5–7 | Benchmark và ablation |
| 8 | API + web app |
| 9 | Đóng gói, chế độ chất lượng (nếu kịp) |
| 10 | Demo và bàn giao |
