# data/

Thư mục này **không được commit** (trừ file này). Cấu trúc dự kiến:

```
data/
  raw/        # dataset gốc: summe/, tvsum/, vsumm/, qfvs/, activitynet_captions/
  frames/     # khung đã lấy mẫu
  cache/      # đặc trưng CLIP/SigLIP (.npy), ma trận tương đồng
```

| Bộ dữ liệu | Giấy phép (cần xác minh khi tải) | Dùng |
|---|---|---|
| SumMe | Phi thương mại (theo nguồn thứ cấp) | Toàn bộ, 25 video |
| TVSum | Video CC BY 3.0, tải từ trang MIT CSAIL | Toàn bộ, 50 video |
| VSUMM | Chưa kiểm tra | Toàn bộ |
| QFVS (trên UT Egocentric) | Chưa thấy giấy phép ghi rõ | Toàn bộ, 4 video × 3–5 giờ |
| ActivityNet Captions | "Research use only" (chưa xác minh với nguồn chính thức) | Tập con ~200–300 video val |

Quy tắc: không phân phối lại video; demo công khai dùng video tự quay hoặc CC BY.
Khi tải về, đọc README/LICENSE đi kèm từng bộ và cập nhật bảng này.
