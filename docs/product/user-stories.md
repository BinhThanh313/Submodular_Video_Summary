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
| US-01 | Là hệ thống, tôi lấy mẫu video thành N khung theo fps cấu hình được, kèm mốc thời gian | Must | 2 | done |
| US-02 | Là hệ thống, tôi trích đặc trưng CLIP cho N khung và cache theo (hash video, model, fps) để chạy lại không phải trích lại | Must | 2 | done |

### E2. Lõi chọn khung

| ID | Story | Ưu tiên | Ngày | Trạng thái |
|---|---|---|---|---|
| US-03 | Là người xem, tôi nhận đúng K khung phủ toàn bộ nội dung video, không có hai khung gần như giống nhau | Must | 3–4 | doing (đã nối pipeline, chưa đánh giá khung gần trùng) |
| US-04 | Là người xem, tôi gõ truy vấn bằng chữ (ví dụ "xe tải") để ưu tiên các khung liên quan | Should | 4 | doing (đã hỗ trợ qua Python) |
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
| US-17 | Là lập trình viên Python, tôi gọi `vidsum.summarize(path, k, query)` không cần chạy server | Must | 8 | done |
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

### US-01. Lấy mẫu video thành N khung kèm mốc thời gian

**Ưu tiên:** Must | **Ngày:** 2 | **Trạng thái:** done

**Hợp đồng chung với US-02:** `vidsum.video.base.FrameSampler` và `vidsum.domain.SampledFrame`
(đã có trong code, không đổi nếu chưa bàn lại).

**Tiêu chí chấp nhận**
1. **Cho** video 10 giây, 30 fps gốc, **khi** lấy mẫu với `fps=2`, **thì** có đúng 20 khung,
   `index` là 0..19 liên tục, `timestamp` là 0.0, 0.5, ..., 9.5 (sai số ≤ 1/fps_gốc).
2. **Cho** mọi video hợp lệ, **khi** lấy mẫu, **thì** mỗi ảnh là `uint8`, shape `(H, W, 3)`, thứ tự kênh RGB
   (khung đỏ thuần phải ra `[255, 0, 0]`, không phải BGR).
3. **Cho** video dài, **khi** duyệt iterator, **thì** không nạp cả video vào RAM (generator, mỗi lúc giữ O(1) khung).
4. **Cho** `fps` lớn hơn fps gốc, **khi** lấy mẫu, **thì** trả mọi khung gốc, không nhân bản khung.
5. **Cho** file không tồn tại hoặc không phải video, **khi** gọi `sample`, **thì** ném `VideoDecodeError`
   nêu rõ đường dẫn và cách sửa.
6. **Cho** `fps <= 0`, **khi** tạo sampler, **thì** ném `ValueError` ngay ở constructor.

**Trường hợp biên**
- Video 1 khung; video 0 khung (hỏng phần thân); file cắt cụt giữa chừng (trả phần đọc được hoặc ném
  `VideoDecodeError`, chọn một và ghi vào docstring).
- Video có rotation metadata (điện thoại quay dọc).
- Metadata fps của file bằng 0 hoặc NaN.

**Ngoài phạm vi story này**
- Trích đặc trưng (US-02), lưu khung xuống blob store, cắt cảnh, resize cho CLIP (thuộc extractor).

**Test tương ứng:** `tests/unit/video/test_opencv_sampler.py` (video tổng hợp tạo bằng `cv2.VideoWriter`
trong `tmp_path`, dùng `pytest.importorskip("cv2")`).

### US-02. Trích đặc trưng CLIP cho N khung, cache theo (hash video, model, fps)

**Ưu tiên:** Must | **Ngày:** 2 | **Trạng thái:** done

**Hợp đồng chung với US-01:** `vidsum.features.base.FrameFeaturizer` (đã có trong code). Story này
**không import** cài đặt của US-01, chỉ dùng Protocol `FrameSampler`; test dùng sampler giả.

**Tiêu chí chấp nhận**
1. **Cho** sampler trả N khung và extractor trả D chiều, **khi** `featurize(path)`, **thì** nhận `VideoFrames`
   có `len == N`, `features.shape == (N, D)`, mỗi dòng chuẩn hóa L2 (sai số 1e-6), `source == str(path)`,
   `frames` khớp `index/timestamp` của sampler.
2. **Cho** video lớn hơn một batch, **khi** featurize, **thì** extractor được gọi theo batch
   (`batch_size` cấu hình được) và ảnh của batch trước được giải phóng (không giữ N ảnh cùng lúc).
3. **Cho** cùng (nội dung video, `model_name`, `fps`), **khi** gọi `CachedFeaturizer.featurize` lần hai,
   **thì** kết quả bằng lần một và extractor/sampler **không** được gọi lại (đếm lời gọi).
4. **Cho** cùng nội dung video nhưng đổi tên/đường dẫn file, **khi** featurize, **thì** vẫn trúng cache
   (khóa theo hash nội dung SHA-256, không theo đường dẫn).
5. **Cho** đổi `model_name` hoặc `fps`, **khi** featurize, **thì** không trúng cache.
6. **Cho** file cache bị hỏng hoặc thiếu, **khi** featurize, **thì** tính lại và ghi đè, không ném lỗi ra ngoài.
7. **Cho** tên mô hình trong cấu hình, **khi** gọi `build_extractor(name)` (Factory), **thì** trả đúng lớp
   cụ thể; tên lạ ném `ValueError` liệt kê các tên hợp lệ.
8. **Cho** `encode_images` của CLIP/SigLIP, **khi** gọi, **thì** đầu ra `(N, D)` chuẩn hóa L2 và
   `encode_text` ra `(D,)` cùng không gian (test `@pytest.mark.slow`, cần weights, bỏ qua khi thiếu extra `features`).

**Trường hợp biên**
- Video 0 khung (sampler rỗng): trả `VideoFrames` rỗng hay ném lỗi, chọn một và ghi vào docstring.
- Batch cuối ngắn hơn `batch_size`; `batch_size = 1`.
- Hai tiến trình ghi cache cùng lúc (ghi vào file tạm rồi đổi tên nguyên tử).

**Ngoài phạm vi story này**
- Lấy mẫu khung thật (US-01), truy vấn chữ (US-04), lưu cache lên MinIO (chỉ cache đĩa `data/cache/`).

**Test tương ứng:** `tests/unit/features/test_featurizer.py`, `test_cache.py`, `test_factory.py`
(extractor giả trả vector xác định, sampler giả); `tests/integration/test_clip_extractor.py` (slow).

### US-17. Tóm tắt video bằng Python trên máy cục bộ

**Ưu tiên:** Must | **Ngày:** 8 | **Trạng thái:** done

**Tiêu chí chấp nhận**
1. **Cho** video hợp lệ có N khung mẫu, **khi** gọi `summarize(path, k)` không cần server,
   **thì** nhận `Selection` gồm min(k, N) chỉ số khác nhau cùng lợi ích biên theo thứ tự chọn.
2. **Cho** truy vấn chữ, **khi** gọi cùng API, **thì** điểm CLIP của truy vấn ảnh hưởng
   đến lựa chọn. Truy vấn trắng tương đương bỏ trống.
3. **Cho** k âm hoặc đường dẫn sai, **khi** gọi API, **thì** lần lượt báo `ValueError`
   hoặc `VideoDecodeError`. Với k bằng 0, trả kết quả rỗng mà không tải mô hình.
4. **Cho** tốc độ lấy mẫu khác 1 fps, **khi** gọi `summarize_with_timestamps`,
   **thì** từng khung có mốc giây gốc theo thứ tự chọn, kể cả khi đọc lại từ cache.
5. **Cho** cấu hình `VIDSUM_*`, **khi** gọi API Python, **thì** pipeline áp dụng
   tốc độ lấy mẫu, mô hình, thư mục cache và trọng số truy vấn từ cấu hình.

**Test tương ứng:** `tests/unit/test_summarize.py`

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
