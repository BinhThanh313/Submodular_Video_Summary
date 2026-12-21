# Yêu cầu phi chức năng (NFR)

Các mục `TBD` được chốt bằng **số đo thật** (ngày 1–2), không ước đoán.
Khi chốt, ghi rõ máy đo (CPU/GPU, RAM) và video dùng để đo.

Số đo một phần (chỉ bước mã hóa CLIP ViT-B-32, batch 32, 270 khung 480x320, chưa tính giải mã video và bước chọn; chi tiết ở [ADR 0005](../adr/0005-worker-gpu-tuy-chon.md)): CPU 22,9 khung/giây; GPU RTX 3050 Laptop 6 GB 190 khung/giây. Chưa đủ để chốt NFR-01.

| ID | Hạng mục | Yêu cầu | Đo / kiểm bằng | Trạng thái |
|---|---|---|---|---|
| NFR-01 | Hiệu năng | Thời gian xử lý mỗi giờ video, chế độ nhanh: ≤ `TBD` phút | Benchmark trên video camera dài, ghi vào `benchmarks/results/` | TBD (ngày 1–2) |
| NFR-02 | Hiệu năng | Chạy lại cùng video (đã cache đặc trưng) với K hoặc truy vấn khác: ≤ `TBD` giây | Như trên | TBD |
| NFR-03 | Giới hạn | Độ dài video tối đa: `TBD` giờ (bị chặn bởi RAM của ma trận N×N; vượt thì làm thưa bằng kNN) | Thử với video dài dần | TBD (ngày 1) |
| NFR-04 | Giới hạn | Dung lượng upload tối đa: tạm 2048 MB (`VIDSUM_MAX_UPLOAD_MB`) | Test API trả 413 khi vượt | tạm |
| NFR-05 | Giới hạn | K từ 1 đến `TBD`; K > N thì trả về N khung | Test hợp đồng `FrameSelector` | một phần (lõi đã có test) |
| NFR-06 | Định dạng | Bắt buộc MP4 (H.264). MKV, AVI, MOV: Could | Test integration với video mẫu | todo |
| NFR-07 | Đúng đắn | Cùng video, cùng tham số thì cùng kết quả (deterministic) | Test chạy hai lần so sánh | todo |
| NFR-08 | Tin cậy | Job lỗi được ghi `failed` kèm lý do, không treo ở `running`; worker restart không mất job đã xếp hàng | Test worker | todo |
| NFR-09 | Bảo mật | API yêu cầu API key; secret chỉ đọc từ môi trường; key blob chặn path traversal | Test API, test blob | một phần |
| NFR-10 | Riêng tư | Video người dùng có thể chứa người: thời gian giữ video `TBD`; có cách xóa | Theo câu hỏi Q4 trong PRD | TBD |
| NFR-11 | Chi phí | Chế độ nhanh không gọi API trả phí; chế độ chất lượng ghi rõ chi phí mỗi video | Log chi phí | todo |
| NFR-12 | Triển khai | Toàn hệ thống chạy bằng `docker compose up` trên một máy | CI chạy `docker compose config` | một phần |
| NFR-13 | Bảo trì | Cổng chất lượng trong AGENTS.md mục 5.2; coverage lõi ≥ 90% | CI | đạt |
| NFR-14 | Quan sát | Log có job_id; đo thời gian từng bước pipeline (cắt khung, đặc trưng, chọn) | Log + trường `runtime_ms` | todo |
