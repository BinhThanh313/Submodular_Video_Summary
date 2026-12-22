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
| US-07 | Là người đánh giá, tôi chạy được FFmpeg, PySceneDetect, PyMovieprint qua cùng interface và cùng K với phương pháp đề xuất | Must | 5 | done (FFmpeg, PySceneDetect, PyMoviePrint đã chạy thật; test chạy trong container `vidsum-test`) |
| US-08 | Là người đánh giá, tôi chạy một lệnh để so sánh các phương pháp theo F1 trên SumMe, TVSum và QFVS, cùng độ chính xác và độ bao phủ khi ghép khung trên VSUMM | Must | 6–7 | todo |
| US-09 | Là người đánh giá, tôi đo được tỉ lệ sự kiện bắt được trên một tập con cố định của ActivityNet Captions | Should | 6–7 | todo |
| US-10 | Là người đánh giá, tôi chạy ablation (λ, CLIP vs SigLIP, nhanh vs chất lượng) | Should | 7 | todo |
| US-11 | Là người đánh giá, tôi đo độ chính xác hỏi đáp của VLM khi chỉ cho xem K khung | Could | 9 | todo |
| US-25 | Là người đánh giá, tôi so sánh hàm mục tiêu có thêm bao phủ theo cụm (từ MRSC-D, cài lại theo công thức trong báo cáo gốc; kênh SLIC bỏ vì CLIP đã thay) với chỉ facility location | Could | 7 | todo — chờ công thức chính xác từ báo cáo |

### E4. Sản phẩm

| ID | Story | Ưu tiên | Ngày | Trạng thái |
|---|---|---|---|---|
| US-12 | Là đội tích hợp, tôi tải video lên qua API và nhận `video_id` | Must | 8 | done |
| US-13 | Là đội tích hợp, tôi tạo job tóm tắt (K, truy vấn) và lấy kết quả khi xong | Must | 8 | done |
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
| US-23 | Là người mới, tôi dựng toàn hệ thống bằng `docker compose up` | Must | 9 | done (job đầu tiên mất vài phút vì tải trọng số CLIP; worker GPU tùy chọn: `docker-compose.gpu.yml`, ADR 0005) |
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

### US-07. Chạy FFmpeg, PySceneDetect, PyMovieprint qua cùng interface và cùng K

**Ưu tiên:** Must | **Ngày:** 5 | **Trạng thái:** done

**Hợp đồng:** mỗi adapter là một `FrameSelector` (`selectors/base.py`), đặt trong
`selectors/adapters/`. Công cụ ngoài làm việc trên **file video**, nên adapter đọc đường dẫn từ
`VideoFrames.source`. Công cụ trả về mốc giây; adapter đổi sang chỉ số khung mẫu gần nhất trong
`video.frames` theo `timestamp`. Kiểu dữ liệu của thư viện ngoài không lọt ra khỏi adapter.

**Tiêu chí chấp nhận**
1. **Cho** video N khung mẫu và K, **khi** gọi `select` của từng adapter, **thì** trả đúng `min(k, N)`
   chỉ số khác nhau, trong `[0, N)`, `selection.method == selector.name` (cùng bộ test hợp đồng
   `SELECTORS` như `uniform`, `random`, `submodular`).
2. **Cho** công cụ ngoài trả ít hơn K mốc (ví dụ PySceneDetect tìm ít cảnh), **khi** chọn, **thì** adapter
   bổ sung bằng cách chia đều thời gian trong các đoạn dài nhất cho đủ K, và ghi việc này vào log.
3. **Cho** hai mốc giây cùng ánh xạ về một khung, **khi** đổi sang chỉ số, **thì** không trùng
   (chuyển sang khung kề gần nhất chưa dùng).
4. **Cho** công cụ chưa cài (thiếu binary `ffmpeg` hoặc gói `scenedetect`), **khi** tạo hoặc gọi adapter,
   **thì** ném `ImportError`/`VidsumError` nói rõ cần cài gì, không phải lỗi khó hiểu.
5. **Cho** file `source` không tồn tại, **khi** gọi `select`, **thì** ném `VideoDecodeError`.
6. **Cho** adapter gọi tiến trình ngoài, **khi** chạy, **thì** dùng danh sách tham số (không `shell=True`)
   và có thời gian chờ tối đa.

**Trường hợp biên:** `k = 0`, `k > N`, video 1 khung, mốc giây vượt thời lượng, đường dẫn có dấu cách
hoặc ký tự tiếng Việt.

**Ngoài phạm vi:** loader dataset, metric, so sánh (US-08); `top-k` và `MMR` (hỏi trước khi thêm).
**PyMovieprint:** chưa xác minh gói có cài được và giấy phép. Agent kiểm tra trước; nếu không dùng
được thì dừng, báo lý do, không tự bịa adapter.

**Test tương ứng:** `tests/unit/selectors/test_adapters.py`; công cụ ngoài nặng thì test bằng bản thay
thế cho tiến trình, kèm một test tích hợp `@pytest.mark.slow` chạy ffmpeg thật nếu máy có.

### US-12. Tải video lên qua API và nhận `video_id`

**Ưu tiên:** Must | **Ngày:** 8 | **Trạng thái:** done

**Tiêu chí chấp nhận**
1. **Cho** file video hợp lệ, **khi** `POST /v1/videos` (multipart), **thì** trả 201 `{video_id}`; file nằm
   trong `BlobStore`, bảng `videos` có `sha256` của nội dung và `storage_uri`.
2. **Cho** cùng nội dung đã tải trước đó (dù khác tên), **khi** tải lại, **thì** trả 200 với `video_id`
   cũ và không ghi thêm blob.
3. **Cho** file lớn hơn `Settings.max_upload_mb`, **khi** tải lên, **thì** 413, không để lại blob dở;
   file có đuôi/định dạng không hỗ trợ thì 415.
4. **Cho** `video_id` có thật, **khi** `GET /v1/videos/{video_id}`, **thì** trả tên file, `sha256`,
   `duration_s`/`n_frames` (null cho đến khi job đầu tiên chạy); id lạ thì 404.
5. **Cho** tên file như `../../x.mp4`, **khi** tải lên, **thì** key blob an toàn, không thoát khỏi thư mục.
6. **Cho** mọi lỗi, **khi** API trả về, **thì** dạng `{"error": {"code", "message"}}` (message tiếng Việt).

**Trường hợp biên:** file rỗng, upload bị ngắt giữa chừng, đọc theo luồng (không nạp cả file vào RAM).
**Ngoài phạm vi:** API key (US-18), xóa video, web (US-14).

### US-13. Tạo job tóm tắt (K, truy vấn) và lấy kết quả khi xong

**Ưu tiên:** Must | **Ngày:** 8 | **Trạng thái:** done

**Hợp đồng:** hàng đợi là Protocol nhỏ `JobQueue.enqueue(job_id)` được tiêm vào `create_app`
(bản arq cho chạy thật, bản giả cho test). Worker gọi `vidsum.pipeline.summarize_video(path, k=, query=,
settings=)`. `lam` của job (nếu có) ghi đè `query_weight` của settings; không có thì dùng settings.
`objective_value` = tổng `gains` (vì f(∅) = 0).

**Tiêu chí chấp nhận**
1. **Cho** `video_id` có thật, **khi** `POST /v1/summarize {video_id, k, query?, lam?}`, **thì** 202
   `{job_id, status: "queued"}`, có dòng trong `jobs`, và `job_id` được đưa vào hàng đợi đúng một lần.
2. **Cho** video lạ → 404; `k <= 0` hoặc `lam` ngoài [0, 1] → 422; không tạo job nào.
3. **Cho** job `queued` hoặc `running`, **khi** `GET /v1/jobs/{id}`, **thì** có `status`, `progress`, chưa
   có `frames`.
4. **Cho** job `done`, **khi** `GET /v1/jobs/{id}`, **thì** có `frames` sắp theo `rank` với `frame_index`,
   `timestamp_s`, `gain`, và `objective_value`, `runtime_ms`.
5. **Cho** worker nhận `job_id`, **khi** chạy, **thì** job đi `queued → running → done`, kết quả ghi qua
   `JobRepository.complete`, khớp `summarize_video` chạy trực tiếp trên cùng video.
6. **Cho** pipeline ném lỗi bất kỳ, **khi** worker chạy, **thì** job thành `failed` kèm thông báo, không
   treo ở `running`, và lỗi hiện trong `GET /v1/jobs/{id}`.
7. **Cho** hai job cùng video, **khi** chạy lần hai, **thì** dùng lại cache đặc trưng (không trích lại).

**Trường hợp biên:** `k > N` (trả N), video bị xóa khỏi blob giữa chừng, job id lạ, worker chạy lại cùng
job hai lần (idempotent).
**Ngoài phạm vi:** SSE tiến độ (US-15), tải zip/json (US-16), ảnh thu nhỏ, giải thích (US-05).
Cập nhật `docs/product/api-contract.md` (schema request/response) trong cùng thay đổi.

**Test tương ứng:** `tests/unit/api/test_videos.py`, `test_summarize_jobs.py`, `tests/unit/worker/` — dùng
SQLite, `LocalBlobStore`, `JobQueue` giả và extractor giả (không Redis, không CLIP thật).

### US-23. Dựng toàn hệ thống bằng `docker compose up`

**Ưu tiên:** Must | **Ngày:** 9 | **Trạng thái:** done (có hai tiêu chí chưa kiểm, xem cột Bằng chứng)

> **Viết bù sau code** (code `af645f9`, `d3c564f` có trước mục này), vi phạm quy trình docs-first
> ở AGENTS.md mục 8. Tiêu chí lấy từ câu story, PRD G4 và NFR-12, **không** suy từ cấu hình compose.
> Tiêu chí nào chưa có bằng chứng thì ghi "chưa kiểm", không sửa tiêu chí cho khớp code.

**Tiêu chí chấp nhận**
| # | Cho / Khi / Thì | Bằng chứng |
|---|---|---|
| 1 | **Cho** máy chỉ có Docker và repo vừa clone, **khi** `cp .env.example .env` rồi `docker compose up --build`, **thì** mọi dịch vụ lên mà không phải cài hay sửa tay gì thêm; `migrate` và `minio-init` kết thúc mã 0 | Chạy tay (commit `95fe736`); chưa có test tự động |
| 2 | **Cho** hệ thống đã lên, **khi** `GET /health`, **thì** 200 và báo DB kết nối được | `tests/unit/api/test_health.py` (bản chạy trong compose: chạy tay) |
| 3 | **Cho** hệ thống đã lên, **khi** tải video lên rồi tạo job qua API, **thì** job đi tới `done` và `GET /v1/jobs/{id}` trả khung (đủ luồng US-12 → US-13 qua Postgres, Redis, MinIO, worker thật) | Chạy tay (commit `95fe736`); **chưa có test tự động** |
| 4 | **Cho** job đầu tiên, **khi** worker tải trọng số CLIP, **thì** chấp nhận chậm vài phút; job sau cùng video dùng lại cache, không tải và không trích lại | Cache đặc trưng có test (`test_worker_reuses_feature_cache_across_two_jobs`); volume `hfcache`, `workercache` kiểm tay |
| 5 | **Cho** `docker compose down` rồi `up` lại (không `-v`), **thì** video, job, kết quả vẫn còn | **Chưa kiểm** |
| 6 | **Cho** `.env` không tồn tại hoặc không đổi mật khẩu, **thì** hệ thống vẫn chạy được ở máy dev; mật khẩu chỉ đọc từ biến môi trường, `.env` không được commit | `.env.example` có sẵn; `.gitignore` chặn `.env`; **mật khẩu mặc định `vidsum` còn nằm trong `docker-compose.yml` dạng `${VAR:-vidsum}`**, chấp nhận ở dev, cần đổi khi triển khai thật |
| 7 | **Cho** máy có GPU NVIDIA, **khi** thêm `-f docker-compose.gpu.yml`, **thì** worker dùng GPU; không thêm thì mặc định vẫn là CPU | ADR 0005 ghi kiểm chứng tay; chưa có test tự động |
| 8 | **Cho** mọi thay đổi vào `docker-compose.yml`, **khi** CI chạy, **thì** `docker compose config -q` phải qua | `.github/workflows/ci.yml` (chỉ kiểm cú pháp, không dựng thật) |

**Trường hợp biên:** cổng 5432, 6379, 8000, 9000 đã bị chiếm; thiếu RAM khi nạp CLIP; Docker không có
GPU mà dùng file gpu; chạy lại khi bucket MinIO đã tồn tại (`mc mb --ignore-existing`).
**Ngoài phạm vi:** triển khai lên cloud, TLS, API key (US-18), web (US-14).

**Lỗ hổng cần xử lý (tiêu chí 1, 3, 5, 7):** chưa có test tự động nào dựng compose thật. Đề xuất:
một script smoke test (`scripts/smoke_compose.sh` hoặc test `@pytest.mark.slow`) chạy tiêu chí 1–3.
Viết **mô tả script trước** vào đây, rồi mới code, theo quy trình mới.

**Test tương ứng:** hiện chỉ có tiêu chí 2 và 8 tự động; còn lại kiểm tay.

### Ghi chú rà soát (viết bù) cho US-12, US-13, US-17

Đã đối chiếu từng tiêu chí với test hiện có. **Không phải viết lại code.**
- **US-17:** tiêu chí 1–5 đều có test trong `tests/unit/test_summarize.py`. Đủ.
- **US-12:** tiêu chí 1–6 có test trong `tests/unit/api/test_videos.py`; `duration_s`/`n_frames` được kiểm ở
  `test_worker_populates_video_stats_on_job_completion`. Trường hợp biên **"upload bị ngắt giữa chừng" chưa có test.**
- **US-13:** tiêu chí 1–7 có test (`test_summarize_jobs.py`, `tests/unit/worker/`); idempotent chỉ được gọi lại
  hai lần trong `test_worker_completes_job_matching_direct_pipeline` mà **không assert gì riêng** về kết quả
  lần hai, nên coi là kiểm yếu. Biên "`k > N`" chỉ kiểm ở mức
  `summarize`, chưa ở mức API/worker.
- **api-contract.md** (US-12/13) được viết sau code endpoint; schema khớp test hiện có, giữ nguyên.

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
