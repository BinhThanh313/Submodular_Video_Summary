# 0004. Compose dùng fork pgsty/minio thay cho image MinIO chính thức

- **Ngày:** 2026-12-21
- **Trạng thái:** Chấp nhận

## Bối cảnh

ADR 0002 chọn MinIO làm S3 cục bộ. Khi chạy `docker compose up` ngày 2026-12-21, `minio/minio` và
`minio/mc` trên Docker Hub trả "pull access denied", còn `quay.io/minio/*` trả 401: image chính thức
không còn kéo được. Phần mềm MinIO vẫn dùng bình thường qua giao thức S3; chỉ nguồn image thay đổi.

## Các phương án

1. **Fork cộng đồng `pgsty/minio`** (có sẵn `minio`, `mc`, `curl`), ghim theo `RELEASE.*`.
2. `bitnamilegacy/minio`: image "legacy", không còn cập nhật bảo mật.
3. Bỏ MinIO, dùng ổ đĩa chung (`LocalBlobStore`): không kiểm chứng được đường S3 và lệch ADR 0002.

## Quyết định

Chọn phương án 1, ghim bản `RELEASE.2026-08-04T00-00-00Z`, không dùng `latest`. Code vẫn nói chuyện
với S3 qua `boto3` và `S3BlobStore`, nên đổi sang dịch vụ S3 khác chỉ cần đổi `docker-compose.yml`.

## Hệ quả

- Chạy được `docker compose up` đầy đủ, kể cả đường S3.
- Phụ thuộc vào một fork do bên thứ ba duy trì; chỉ dùng cho môi trường phát triển và demo.
  Triển khai thật nên dùng S3 hoặc dịch vụ tương đương và đọc cấu hình từ `VIDSUM_S3_*`.
- Khi nhà phát triển MinIO phát hành lại image chính thức, cân nhắc quay về và ghi ADR thay thế.
