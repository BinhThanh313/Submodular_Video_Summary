# vidsum — Tóm tắt video dài thành bảng khung hình tiêu biểu

Mục tiêu trong 2 tuần là chọn K khung hình đại diện bằng tối ưu hàm submodular kết hợp đặc trưng học sâu.

**Bối cảnh** — Đây là dự án thực tập cá nhân nhằm nghiên cứu và so sánh các phương pháp tóm tắt video dài, không phục vụ mục đích thương mại. Dữ liệu benchmark chỉ dùng nội bộ và không được phân phối lại.

**Trạng thái** — Đã có lõi chọn khung, kiểm thử thuật toán, schema cơ sở dữ liệu và pipeline tóm tắt video cục bộ bằng Python.

---

## Chạy thử trên máy cá nhân

Dùng Python 3.12 và uv. Từ thư mục gốc của repo, cài các gói phát triển và chạy kiểm thử nhanh. Bước này không cần GPU hay dữ liệu benchmark.

```bash
uv sync --locked --group dev --extra server
uv run pytest -m "not slow"
```

### Tóm tắt video và xuất mốc thời gian (US-17)

Cài bằng `uv sync --locked --extra video --extra features`. Chạy ví dụ trong môi trường
vừa cài. Lần đầu có thể cần tải trọng số. Đổi đường dẫn video cho phù hợp.

```python
import json
from pathlib import Path
from vidsum import summarize_with_timestamps

video = Path("data/video.mp4")
result = summarize_with_timestamps(str(video), k=20)
rows = [
    {"index": frame.index, "timestamp_s": frame.timestamp, "rank": rank, "gain": gain}
    for rank, (frame, gain) in enumerate(
        zip(result.frames, result.selection.gains, strict=True), start=1
    )
]
rows.sort(key=lambda row: row["timestamp_s"])
output = video.with_name("selection.json")
output.write_text(json.dumps({"video": video.name, "frames": rows}, indent=2), encoding="utf-8")
```

`summarize(path, k, query)` vẫn trả `Selection`. Trong API mới, `result.frames` theo
thứ tự chọn. Dùng `frame.timestamp` (giây) từ sampler hoặc cache vì chỉ số mẫu
có thể lệch mốc thời gian, kể cả khi biết tốc độ lấy mẫu yêu cầu.

Giá trị mặc định nằm trong [PipelineSettings](src/vidsum/settings.py), được
`Settings` kế thừa. Mỗi lần tóm tắt đọc biến môi trường trước rồi đến `.env`
trong thư mục chạy. Dùng `VIDSUM_SAMPLE_FPS` (> 0), `VIDSUM_QUERY_WEIGHT` (0 đến 1)
và `VIDSUM_CACHE_DIR` để điều chỉnh lấy mẫu, trọng số truy vấn và nơi lưu cache.
Khi đổi mô hình, đặt đồng thời `VIDSUM_FEATURE_BACKEND`, `VIDSUM_MODEL_NAME` và
`VIDSUM_PRETRAINED`, ví dụ `siglip`, `ViT-B-16-SigLIP` và `webli`.

### Thử API với PostgreSQL

Để thử API với PostgreSQL, bật Docker Compose và chạy các lệnh sau trên máy phát triển. Cấu hình mặc định dùng cổng 5432 và thông tin đăng nhập mẫu trong [.env.example](.env.example).

```bash
docker compose up -d --wait postgres
uv run alembic upgrade head
uv run uvicorn vidsum.api.main:create_app --factory
```

Mở [GET /health](http://localhost:8000/health) để kiểm tra kết nối cơ sở dữ liệu. Khi kết nối thành công, API trả về `status` bằng `ok` và phiên bản của gói. Xem [tiến độ các tính năng](docs/product/user-stories.md) và [nguồn dữ liệu benchmark](#106-bộ-dữ-liệu).

## 1. Bối cảnh và yêu cầu

- Mục tiêu tự đặt ra:
  - Có **chiều sâu thuật toán** (không chỉ là web CRUD).
  - Có **ứng dụng AI** ở đúng chỗ, không gắn AI cho có.
  - Ra được **phần mềm** mà người khác dùng được.
  - **So sánh được với công cụ thật** đang được dùng, trên cùng dữ liệu, chứ không chỉ so thuật toán với nhau trong một notebook.
- Các quy tắc làm việc cần thể hiện: top-down bằng mindmap (XMind), nghiên cứu một sản phẩm, clean code và code quality, design patterns và SOLID, autonomy at work.

## 2. Điểm xuất phát: tối ưu submodular

Đề tài kế thừa một nghiên cứu chưa công bố về "Tối ưu hàm submodular cho bài toán tóm tắt hình ảnh" của một tác giả khác (ẩn danh theo yêu cầu), đã được tác giả cho phép sử dụng.

### 2.1. Nghiên cứu gốc làm gì

- **Bài toán:** từ N ảnh, chọn tập con C với |C| ≤ K sao cho C đại diện, ít trùng lặp và đa dạng. Phát biểu thành bài toán tối đa hàm f(C) chuẩn hóa, đơn điệu, submodular dưới ràng buộc số lượng, giải bằng **Greedy** với bảo đảm f(C_greedy) ≥ (1 − 1/e)·f(C*) ≈ 63% (Nemhauser–Wolsey–Fisher, 1978).
- **Mô hình 3 tầng:** biểu diễn ảnh → độ tương đồng s_ij → hàm tập f(C).
- **Hai đề xuất:**
  - **SLIC-FL:** thay độ tương đồng SIFT–BoW toàn ảnh bằng độ tương đồng ghép theo vùng superpixel SLIC (màu Lab, BoW cục bộ, vị trí), giữ nguyên facility location.
  - **MRSC-D:** hàm mục tiêu mới gồm bao phủ bão hòa trên hai kênh (toàn ảnh và SLIC) cộng bao phủ theo cụm thị giác (KMeans). Có chứng minh chuẩn hóa, đơn điệu, submodular qua bổ đề "hàm lõm trên hàm modular".
- **Thực nghiệm:** ablation 6 cấu hình (R0, B1, P1, A1, A2, P2) trên CIFAR-2000, kiểm chứng thêm trên Oxford và INRIA Holidays.

### 2.2. Kết quả chính

| Giả thuyết | Kết luận |
|---|---|
| H1: độ tương đồng SLIC tăng tính đại diện | Ủng hộ có điều kiện: Rep_ext tăng khoảng 10 điểm phần trăm nhưng độ trùng lặp cũng tăng; bị "cold start" ở K nhỏ trên Oxford |
| H2: bao phủ bão hòa giảm trùng lặp so với hard max | Không được ủng hộ: B1 (facility location) luôn có độ trùng lặp thấp nhất |
| H3: bao phủ cụm tăng độ phủ cụm thị giác | Ủng hộ: P2 phủ đủ 20/20 cụm từ K = 20; trên Oxford đạt độ phủ tối đa sớm hơn nhiều so với A1/A2 |

### 2.3. Những gì kế thừa và những gì thay đổi

- **Kế thừa:** lõi tối ưu (facility location, bao phủ bão hòa, bao phủ cụm, Greedy với công thức lợi ích biên gia tăng), các bước kiểm tra hợp lệ (theo báo cáo gồm 7 kiểm tra, trong đó có kiểm tra vét cạn tính submodular), và nguyên tắc đánh giá bằng metric nằm ngoài hàm mục tiêu. Do bản mã nguồn cuối cùng hiện không truy cập được, lõi sẽ được cài lại theo công thức trong báo cáo.
- **Thay đổi:** bỏ đặc trưng SIFT–BoW và SLIC (đã cũ, chạy trên ảnh CIFAR 32×32), thay bằng đặc trưng học sâu (CLIP/SigLIP); chuyển từ tập ảnh tĩnh sang video. Đây cũng chính là "hướng phát triển" mà tác giả tự nêu ở phần kết luận.
- **Bài học rút ra:**
  - Ở K = 30, chọn ngẫu nhiên (R0) có Rep_ext cao hơn nhiều cấu hình Greedy, nên bắt buộc phải so với baseline đơn giản.
  - Metric GroupCov gắn trực tiếp với thành phần D(C) trong hàm mục tiêu, nên không phải bằng chứng độc lập. Cần metric do người đánh dấu.
  - Dựng ma trận tương đồng là nút thắt chi phí (khoảng 76% thời gian trên CIFAR-2000).
- Theo tác giả, giá trị chính nằm ở phần nghiên cứu hàm submodular, không nằm ở kết quả thực nghiệm. Điều này khớp với cách kế thừa ở trên: chỉ lấy lõi tối ưu.

## 3. Quá trình chọn đề tài

Các hướng đã cân nhắc và lý do loại:

| Hướng | Lý do loại |
|---|---|
| Phát minh một thuật toán hoàn toàn mới có chứng minh | Tầm luận văn thạc sĩ, nhiều tháng; 2 tuần rất dễ không có gì để demo. Khó bảo đảm "chưa ai làm" |
| Chỉ so sánh vài thuật toán trong một notebook | Chọn baseline yếu và metric có lợi thì luôn "thắng", không chứng minh được giá trị thực tế |
| Chọn dữ liệu để gán nhãn cho đội AI | Thực tế doanh nghiệp vẫn gán nhãn bằng người kết hợp YOLO/SAM; đổi mục đích từ "tóm tắt cho người xem" sang "chọn dữ liệu cho máy học", lệch khỏi ý tưởng ban đầu |
| Chọn khung hình để đưa vào video LLM (VideoQA) | Đã có nhiều bài báo làm (AKS, MDP3, AdaRD-Key, bài chọn khung hình bằng submodular cho VideoQA); chọn đều theo thời gian là baseline rất khó tạo ra khác biệt |
| Lọc ảnh cho nhiếp ảnh gia, dọn ảnh trùng | Khả thi, nhưng ít chiều sâu và ít ấn tượng hơn |

**Hướng được giữ lại:** tóm tắt video dài thành bảng khung hình cho người xem. Hướng này bám đúng ý tưởng đề ra (tóm tắt không giám sát, kết quả để người xem) và có đối thủ thật chạy được trên cùng dữ liệu.

## 4. Đề tài đề xuất

### 4.1. Bài toán

Đầu vào là một video dài. Đầu ra là **bảng K khung hình tiêu biểu**, giúp người xem nắm nội dung trong vài giây thay vì xem cả video.

- **Ngách có lợi thế rõ:** video **dài, quay liền, không có điểm cắt cảnh và không có lời nói**: camera giám sát, video công trường, camera hành trình, livestream, ghi hình cuộc họp hoặc bài giảng.
- Với video đã dựng sẵn (phim, YouTube), các công cụ cắt cảnh hiện có đã đủ tốt, nên đây không phải trọng tâm.

### 4.2. Người dùng và tình huống sử dụng

| Người dùng | Tình huống |
|---|---|
| Bộ phận an ninh, vận hành tòa nhà | Xem nhanh cả ngày camera dưới dạng vài chục khung hình |
| Kỹ sư giám sát công trình | Tổng hợp tiến độ từ video hiện trường |
| Đội làm sản phẩm video, AI | Dùng như một dịch vụ dùng chung qua API để lấy khung hình đại diện |
| Người dùng phổ thông | Tải video lên web app, nhận bảng khung hình, tải về |

### 4.3. Thuật toán

1. **Cắt khung:** lấy mẫu video (ví dụ 1 khung/giây), được tập V gồm N khung.
2. **Đặc trưng:** CLIP hoặc SigLIP biến mỗi khung thành vector; truy vấn bằng chữ (nếu có) cũng được biến thành vector trong cùng không gian.
3. **Hàm mục tiêu:**

   F(S) = λ · Σ_{i∈S} r(i) + (1 − λ) · (1/N) · Σ_{j∈V} max_{i∈S} sim(i, j)

   - Thành phần đầu (modular): độ liên quan với truy vấn hoặc điểm chất lượng khung (rõ nét, đủ sáng).
   - Thành phần sau: **facility location**, bảo đảm mọi khung trong video đều có một khung đại diện gần nó trong S; hai khung giống nhau chỉ được tính một lần, nên tự động chống trùng.
   - Độ tương đồng và điểm số phải **không âm** (cosine của CLIP có thể âm, cần cắt về [0, 1]) và **cố định trước khi tối ưu**. Đây là điều kiện để F chuẩn hóa, đơn điệu, submodular, giống điều kiện trong nghiên cứu gốc.
   - Mở rộng tùy chọn: thêm bao phủ bão hòa hoặc bao phủ theo cụm từ MRSC-D.
4. **Tối ưu:** Greedy hoặc Lazy Greedy chọn đúng K khung; có thể dừng sớm khi lợi ích biên quá nhỏ so với F(S).
5. **Giải thích:** với mỗi khung được chọn, hiển thị phần lợi ích biên đến từ từng thành phần, ví dụ "đại diện cho 37 khung tương tự".

### 4.4. Hai chế độ chạy

| Chế độ | Nguồn điểm độ liên quan r(i) | Đặc điểm |
|---|---|---|
| Nhanh | CLIP (so khung với truy vấn) hoặc điểm chất lượng ảnh | Vài giây đến vài phút, không tốn tiền API, chạy nội bộ |
| Chất lượng | Điểm quan trọng của từng cảnh do LLM chấm (theo kiểu Prompts to Summaries) | Chậm và tốn chi phí hơn, nhưng submodular bổ sung phần chống trùng mà phương pháp LLM gốc chưa có |

### 4.5. AI nằm ở đâu

| Chỗ dùng AI | Vai trò |
|---|---|
| CLIP / SigLIP | Đo độ giống nhau giữa các khung theo nội dung |
| Truy vấn bằng chữ | Chấm độ liên quan giữa khung và câu truy vấn |
| Mô hình chấm chất lượng ảnh | Ưu tiên khung rõ, đẹp |
| VLM (Qwen-VL, Gemini) | Viết chú thích cho K khung đã chọn; làm thước đo phụ (hỏi đáp trên K khung) |

Nguyên tắc: **AI cung cấp thông tin, submodular và Greedy đưa ra quyết định chọn.** Không thêm các thành phần chỉ để có chữ "AI" (ví dụ Whisper cho video không lời, gọi pipeline cố định là "agent").

## 5. Nghiên cứu sản phẩm và công cụ hiện có

### 5.1. Nhóm trích khung hình theo quy tắc (đối thủ trực tiếp)

FFmpeg, PyMovieprint, GetVideoFrames, Small Video Tools, PySceneDetect, Apify Video Scene Detection (Nobuf, Cutsio: chưa tìm hiểu được, cần kiểm tra).

Các công cụ này chọn khung theo khoảng thời gian đều hoặc theo điểm cắt cảnh (điểm ảnh thay đổi đột ngột), không hiểu nội dung và không cần huấn luyện.

| Tiêu chí | Công cụ theo quy tắc | Đề tài (submodular) |
|---|---|---|
| Số khung đầu ra | Lấy đều thì đúng số; cắt cảnh thì phụ thuộc số cảnh (video camera gần như không có điểm cắt) | Đúng K khung |
| Trùng lặp | Cảnh quay lại nhiều lần cho ra nhiều khung giống nhau | Chống trùng trên toàn video |
| Sự kiện ngắn | Lấy đều dễ bỏ sót | Ưu tiên phần chưa được phủ |
| Truy vấn bằng chữ | Không có | Có |
| Tốc độ | Rất nhanh | Chậm hơn (cần trích đặc trưng CLIP) |

**Sản phẩm chọn để nghiên cứu sâu: PySceneDetect** (mã nguồn mở, đối thủ gần nhất). Cần làm rõ: cách nó chọn khung, kết quả trên video camera dài, các trường hợp thất bại (không có điểm cắt thì không ra khung; cảnh lặp lại thì bị trùng). Có chụp màn hình làm bằng chứng.

### 5.2. Nhóm AI hiểu video (không phải đối thủ trực tiếp)

NotebookLM, Gemini, Twelve Labs, Azure AI Video Indexer, Google Cloud Video Intelligence, Qwen-VL, VideoLLaMA, VideoChat, Eightify, Recall.

- Đầu ra là văn bản tóm tắt, câu trả lời, nhãn hoặc chức năng tìm kiếm, không phải bảng khung hình.
- NotebookLM, Eightify, Recall chủ yếu dựa vào phụ đề hoặc lời nói, nên **bất lực với video không có lời nói**. Đây là ngách của đề tài.
- Các video LLM (Qwen-VL, VideoLLaMA, VideoChat) bên trong cũng phải chọn khung hình, đa số chọn đều theo thời gian. Bộ chọn khung của đề tài có thể đứng trước các mô hình này như một lớp tiền xử lý.

### 5.3. Các phương pháp nghiên cứu mạnh nhất hiện nay

| Nhóm | Ví dụ | Đặc điểm |
|---|---|---|
| Zero-shot dùng LLM | Prompts to Summaries (v1 6/2025, v3 2/2026); Context-Aware Pseudo-Label Scoring (10/2025) | Không cần huấn luyện; dùng phát hiện cảnh, VLM mô tả từng cảnh, LLM chấm điểm |
| Tự giám sát | TRIM (6/2025) | Tối đa hoá thông tin thời gian và tính đại diện |
| Có giám sát | Phương pháp dựa trên diffusion (AAAI 2025); PGL-SUM, CA-SUM, A2Summ (theo trí nhớ, cần kiểm tra) | Cần dữ liệu có nhãn, khó chuyển sang video doanh nghiệp không có nhãn |

**Phân tích Prompts to Summaries** (phương pháp zero-shot đáng chú ý nhất):

- F1: 56,84 trên SumMe, 62,22 trên TVSum, 53,42 trên QFVS.
- Theo bảng so sánh trong bài (chưa đọc trực tiếp, cần kiểm tra lại), phương pháp không giám sát tốt nhất trước đó (SegSum) đạt 54,07 và 62,02, tức là chỉ hơn khoảng 2,8 và 0,2 điểm.
- Chi phí: chạy trên GPU A100, khoảng **12–15 phút mỗi video ngắn**, khoảng **610 phút** cho một video dài trong QFVS (45 truy vấn); dùng GPT-4o làm giám khảo.
- Rất nhạy với prompt: F1 trên SumMe dao động **từ 35,12 đến 56,84** tùy cách viết prompt.
- **Không xử lý trùng lặp giữa các đoạn được chọn**; tác giả ghi "cân bằng độ phủ và độ đa dạng" là vấn đề còn để mở.

**Kết luận định vị:** submodular không cạnh tranh với mô hình học sâu mà đứng sau nó (học sâu cho đặc trưng và điểm số, submodular quyết định chọn). So với phương pháp dùng LLM: rẻ hơn, nhanh hơn, điều khiển được (đúng K, truy vấn, ràng buộc), giải thích được, và bổ sung được phần chống trùng mà phương pháp LLM đang thiếu.

## 6. Kế hoạch đánh giá

### 6.1. Bộ dữ liệu (dùng để đánh giá, không dùng để huấn luyện)

Phương pháp submodular là không giám sát, không có bước huấn luyện. Các bộ dữ liệu dưới đây có sẵn bản tóm tắt hoặc mốc sự kiện do người đánh dấu, dùng để chấm điểm **sau khi** đã chọn xong (giống cách tác giả dùng nhãn CIFAR).

| Bộ dữ liệu | Mục đích | Ghi chú |
|---|---|---|
| SumMe | Đánh giá tóm tắt video | Video ngắn; giao thức chấm F1 từng bị chỉ ra là tóm tắt ngẫu nhiên cũng đạt điểm gần người (Otani và cộng sự, CVPR 2019, cần kiểm tra lại) |
| TVSum | Độ quan trọng của từng phân đoạn | Cùng lưu ý như SumMe |
| VSUMM | Tóm tắt bằng khung hình | Chấm theo khung hình, khớp với đầu ra là bảng khung hình |
| **QFVS** | Tóm tắt theo truy vấn | Video góc nhìn thứ nhất dài nhiều giờ, quay liền: **khớp đúng ngách của đề tài** |
| **ActivityNet Captions** | Sự kiện có mốc thời gian | Dùng để đo "bắt được bao nhiêu sự kiện" |

Xem [nguồn dữ liệu và tình trạng truy cập](#106-bộ-dữ-liệu) trước khi tải.

### 6.2. Đối thủ so sánh (cùng video, cùng K)

1. FFmpeg lấy khung đều theo thời gian.
2. PySceneDetect (cắt cảnh), có xử lý thêm để ra đúng K khung.
3. PyMovieprint.
4. Top-k theo độ liên quan (không chống trùng) và MMR (heuristic không có bảo đảm).
5. Số liệu đã công bố của Prompts to Summaries và các phương pháp ở mục 5.3 (để đặt kết quả cạnh nhau; khi so phải chú ý cùng cách chia dữ liệu).
6. Chọn ngẫu nhiên (bài học từ nghiên cứu gốc: ở K = 30, chọn ngẫu nhiên từng vượt nhiều cấu hình Greedy).

### 6.3. Thước đo

- F1 theo giao thức chuẩn trên SumMe, TVSum, QFVS.
- Trên VSUMM, báo cáo riêng tỉ lệ khung được chọn khớp với khung tham chiếu và tỉ lệ khung tham chiếu được tìm thấy. Ghép một-một và dùng cùng tiêu chí khớp cho mọi phương pháp.
- Trên tập con ActivityNet Captions, tính tỉ lệ sự kiện có ít nhất một khung được chọn nằm trong khoảng thời gian của sự kiện.
- Thời gian chạy và chi phí cho mỗi video.
- Thước đo phụ: gửi K khung cho một VLM để hỏi đáp, so độ chính xác và số token với cách chọn đều.
- So mù với người xem trên vài video thật (nếu kịp).

### 6.4. Các ablation

- Chỉ độ phủ (λ = 0) so với độ phủ + độ liên quan.
- CLIP so với SigLIP.
- Chế độ nhanh (CLIP) so với chế độ chất lượng (điểm LLM + submodular).

## 7. Kiến trúc phần mềm và các quy tắc làm việc

### 7.1. Sản phẩm

- **Web app:** tải video lên, chọn K, có thể gõ truy vấn; nhận bảng K khung hình kèm giải thích, tải về.
- **API dùng chung:** ví dụ `POST /v1/summarize {video, k, query}` trả về danh sách khung và mốc thời gian.
- **Thư viện Python** cho các đội khác tích hợp.
- Công nghệ: Python, FFmpeg, open_clip, FastAPI, PostgreSQL (SQLAlchemy + Alembic), Redis + arq (hàng đợi job), MinIO/S3 (lưu video, khung hình, đặc trưng), Streamlit (2 tuần đầu) hoặc React (sau này), Docker Compose. Lý do chọn: [ADR 0002](docs/adr/0002-stack-san-pham-postgres-docker-compose.md).

### 7.2. Top-down bằng XMind

```
Tóm tắt video bằng tối ưu submodular
├── 1. Vấn đề & người dùng
├── 2. Nghiên cứu (bài toán gốc, bài báo, sản phẩm đối thủ)
├── 3. Thuật toán (hàm mục tiêu, ràng buộc, Greedy, bảo đảm)
├── 4. AI (CLIP/SigLIP, truy vấn, chấm chất lượng, VLM)
├── 5. Hệ thống (web, API, thư viện, Docker)
├── 6. Đánh giá (dữ liệu, đối thủ, thước đo)
├── 7. Chất lượng code (lint, type check, test, CI)
└── 8. Kế hoạch (10 ngày, daily report, rủi ro)
```

### 7.3. Clean code và code quality

- ruff, mypy, pytest + coverage, pre-commit, CI bằng GitHub Actions.
- **Property-based test** (thư viện Hypothesis) tự kiểm tra hàm mục tiêu đúng là đơn điệu và submodular, giống kiểm tra vét cạn trong nghiên cứu gốc.
- Kiểm tra chéo với mã nguồn của bài toán gốc: chạy cả hai trên cùng một ma trận tương đồng phải chọn ra cùng một tập.
- Kiểm tra lợi ích biên tính theo công thức gia tăng khớp với hiệu hai giá trị hàm f(S ∪ {x}) − f(S), và so kết quả Greedy với nghiệm vét cạn trên tập nhỏ.

### 7.4. Design patterns và SOLID

| Pattern | Dùng ở đâu |
|---|---|
| Strategy | Mọi cách chọn khung (lấy đều, PySceneDetect, submodular) có chung một interface |
| Adapter | Bọc PySceneDetect, FFmpeg, PyMovieprint vào interface đó để so sánh công bằng trên cùng đầu vào |
| Composite | Hàm mục tiêu = độ phủ + độ liên quan + điểm chất lượng |
| Template Method | Vòng lặp Greedy dùng chung; Lazy Greedy chỉ thay bước chọn phần tử tiếp theo |
| Factory | Tạo bộ trích đặc trưng (CLIP, SigLIP) theo cấu hình |
| Decorator | Cache đặc trưng, đo thời gian |
| Pipeline | Cắt khung → đặc trưng → chọn → chú thích |
| Observer | Đẩy tiến độ xử lý lên giao diện |
| Repository | Lưu video, khung hình, đặc trưng |
| Facade | Hàm `summarize(video, k, query)` che toàn bộ phần bên trong |

SOLID: nguyên lý Liskov (L) có một ví dụ đặc trưng: mọi lớp con của hàm mục tiêu phải giữ đúng "hợp đồng toán học" (đơn điệu, submodular); lớp con nào phá hợp đồng thì bảo đảm 63% của Greedy không còn đúng.

### 7.5. Autonomy at work

- Daily report trước 9h00, có số liệu cụ thể (số test, thời gian chạy, kết quả đo).
- Ghi ADR (Architecture Decision Record) cho các quyết định quan trọng.
- Khi vướng: báo kèm các phương án đã thử và đề xuất.

## 8. Kế hoạch 10 ngày làm việc

| Ngày | Việc | Kết quả |
|---|---|---|
| 1 | Mindmap XMind, chạy thử PySceneDetect và FFmpeg. Kiểm tra nguồn và điều kiện sử dụng trước khi tải SumMe, TVSum, VSUMM, QFVS và tập con ActivityNet Captions theo [kế hoạch dữ liệu](data/README.md) | Bảng nghiên cứu đối thủ và trạng thái truy cập từng bộ dữ liệu |
| 2 | Khung repo, CI, pre-commit; cắt khung và trích đặc trưng CLIP có cache | Pipeline đặc trưng |
| 3–4 | Cài lõi theo công thức trong báo cáo: facility location, độ liên quan, Greedy, Lazy Greedy; property test; so với nghiệm vét cạn trên tập nhỏ | Lõi thuật toán đã kiểm chứng |
| 5 | Bọc các đối thủ bằng Adapter; dựng khung đánh giá chung | So sánh được trên cùng đầu vào |
| 6–7 | Đo F1 trên SumMe, TVSum và QFVS, đối chiếu khung trên VSUMM, đo tỉ lệ sự kiện trên tập con ActivityNet Captions và chạy ablation | Bảng kết quả riêng cho từng bộ, có uniform và random trên cùng video và cùng K |
| 8 | API và web app | Phần mềm dùng được |
| 9 | Chế độ chất lượng (điểm LLM) nếu kịp; Docker; README | Bản đóng gói |
| 10 | Demo trên video camera dài, slide | Bàn giao |

Phạm vi để dành cho sau (không làm trong 2 tuần): xử lý luồng camera trực tiếp, chứng minh định lý mới, giao diện React đầy đủ.

## 9. Rủi ro và giới hạn

- **Có thể thua baseline `uniform`** (chọn K khung cách đều nhau theo thời gian). Nhiều nghiên cứu cho thấy baseline này rất mạnh. Nếu thua, vẫn báo cáo kết quả kèm lý do.
- **Độ mới hạn chế.** Kết hợp độ liên quan với độ đa dạng bằng submodular đã có nhiều bài báo. Đóng góp chính của dự án là sản phẩm dùng được, đánh giá so với công cụ thật, và tập trung vào video dài quay liền. Chưa kiểm tra xem đã có ai kết hợp "điểm LLM + chọn bằng submodular" hay chưa.
- **SumMe và TVSum có giao thức đánh giá với vấn đề đã biết,** nên không chỉ dựa vào hai bộ này.
- **Chi phí bộ nhớ.** Facility location cần ma trận N×N; video rất dài phải làm thưa bằng k láng giềng gần nhất (FAISS).
- **Mã nguồn gốc.** Dự án không phụ thuộc vào mã nguồn của nghiên cứu gốc (MRSC-D): lõi được cài lại theo công thức và tự kiểm chứng bằng test.

## 10. Tài liệu tham khảo

### 10.1. Báo cáo nghiên cứu

- *Tối ưu hàm submodular cho bài toán tóm tắt hình ảnh, báo cáo nghiên cứu chưa công bố (đã lược bỏ thông tin cá nhân của tác giả theo yêu cầu).* (https://drive.google.com/file/d/1nqSKUgk5LK6IB3POKJwrtmhbpFMg8wem/view?usp=sharing).

### 10.2. Lý thuyết và các công trình nền (trích từ báo cáo)

- G. L. Nemhauser, L. A. Wolsey, M. L. Fisher, "An analysis of approximations for maximizing submodular set functions I," *Mathematical Programming*, 1978.
- A. Krause, D. Golovin, "Submodular function maximization," *Tractability*, Cambridge Univ. Press, 2012.
- M. Minoux, "Accelerated greedy algorithms for maximizing submodular set functions," 1978 (Lazy Greedy).
- B. Mirzasoleiman et al., "Lazier than lazy greedy," AAAI 2015 (Stochastic Greedy).
- H. Lin, J. Bilmes, "A class of submodular functions for document summarization," ACL-HLT 2011.
- K. Wei, R. Iyer, J. Bilmes, "Submodularity in data subset selection and active learning," ICML 2015.
- I. Simon, N. Snavely, S. M. Seitz, "Scene summarization for online image collections," ICCV 2007.
- M. Gygli, H. Grabner, L. Van Gool, "Video summarization by learning submodular mixtures of objectives," CVPR 2015.
- S. Tschiatschek, R. Iyer, H. Wei, J. Bilmes, "Learning mixtures of submodular functions for image collection summarization," NeurIPS 2014. [PDF](https://people.ece.uw.edu/bilmes/p/mypubs/sebastian2014-submod-image-sum.pdf)
- R. Achanta et al., "SLIC superpixels compared to state-of-the-art superpixel methods," IEEE TPAMI, 2012.

### 10.3. Thư viện và sản phẩm

- J. Schreiber, J. Bilmes, W. S. Noble, "apricot: Submodular selection for data summarization in Python," JMLR, 2020. [Link](https://jmlr.org/papers/v21/19-467.html)
- Google, "A snapshot of AI-powered reminiscing in Google Photos." [Link](https://medium.com/people-ai-research/a-snapshot-of-ai-powered-reminiscing-in-google-photos-5a05d2f2aa46)
- Apple, Photos Tech Brief (2019). [PDF](https://apple.com/ph/ios/photos/pdf/Photos_Tech_Brief_Sept_2019.pdf)
- Apple Machine Learning Research, "Learning Iconic Scenes with Differential Privacy." [Link](https://pr-mlr-shield-prod.apple.com/research/scenes-differential-privacy)
- PySceneDetect, FFmpeg, PyMovieprint, GetVideoFrames, Small Video Tools, Apify Video Scene Detection: cần bổ sung đường dẫn chính thức khi nghiên cứu sản phẩm.

### 10.4. Chọn khung hình cho video LLM (hướng đã cân nhắc)

- AdaRD-Key: Adaptive Relevance-Diversity Keyframe Sampling. [arXiv 2510.02778](https://arxiv.org/html/2510.02778v1)
- MDP3: A Training-free Approach for List-wise Frame Selection in Video-LLMs. [arXiv 2501.02885](https://arxiv.org/pdf/2501.02885)
- Chọn khung hình bằng submodular cho VideoQA (ICVGIP 2025). [arXiv 2601.07459](https://www.arxiv.org/pdf/2601.07459)
- Question-adaptive greedy selection (độ liên quan modular + facility location). [arXiv 2603.20180](https://arxiv.org/html/2603.20180)
- AKS: Adaptive Keyframe Sampling for Long Video Understanding. [arXiv 2502.21271](https://arxiv.org/pdf/2502.21271)
- HFS: Holistic Query-Aware Frame Selection. [arXiv 2512.11534](https://arxiv.org/pdf/2512.11534)
- Benchmark các bộ chọn khung hình (slide NeurIPS 2026). [Link](https://neurips.cc/media/neurips-2026/Slides/139258.pdf)
- Frame Sampling Strategies Matter. [arXiv 2509.14769](https://arxiv.org/html/2509.14769v1)

### 10.5. Tóm tắt video

- Barbara, Maalouf, "Prompts to Summaries: Zero-Shot Language-Guided Video Summarization with Large Language and Video Models." [arXiv 2506.10807v3](https://arxiv.org/html/2506.10807v3), mã nguồn [GitHub](https://github.com/mario998-hash/ZeroShotVideoSummary)
- Context-Aware Pseudo-Label Scoring for Zero-Shot Video Summarization. [arXiv 2510.17501](https://arxiv.org/html/2510.17501v3)
- TRIM: A Self-Supervised Video Summarization Framework. [arXiv 2506.20588](https://arxiv.org/html/2506.20588v1)
- Supervised video summarization dựa trên diffusion (AAAI 2025). [arXiv 2412.08357](https://web3.arxiv.org/pdf/2412.08357)
- Supervised Video Summarization via Multiple Feature Sets with Parallel Attention (có chỉ ra vấn đề trong giao thức đánh giá). [arXiv 2104.11530](https://arxiv.org/pdf/2104.11530)
- M. Otani et al., "Rethinking the Evaluation of Video Summaries," CVPR 2019 (theo trí nhớ, cần kiểm tra lại).

### 10.6. Bộ dữ liệu

| Bộ dữ liệu | Nguồn | Dữ liệu và lưu ý truy cập |
|---|---|---|
| SumMe | [Trang gốc của Michael Gygli](https://gyglim.github.io/me/vsum/index.html) · [Bản lưu trên Zenodo](https://zenodo.org/records/4884870) | Chưa truy cập được trang gốc. Bản lưu gộp SumMe và TVSum, cần đối chiếu phiên bản và giấy phép trước khi dùng. |
| TVSum | [Kho của tác giả](https://github.com/yalesong/tvsum) · [Thư mục tải tại MIT CSAIL](https://people.csail.mit.edu/yalesong/tvsum/) | Gói `tvsum50_ver_1_1.tgz` gồm video và điểm quan trọng. Tác giả ghi video dùng giấy phép CC BY 3.0. |
| VSUMM | [Kho của Sandra Avila và cộng sự](https://github.com/sandraavila/vsumm) | Có liên kết tải dữ liệu, bản tóm tắt của người xem và công cụ đánh giá CUS. Kiểm tra điều kiện sử dụng của từng tập video. |
| QFVS | [Bài báo gốc](https://arxiv.org/abs/1707.04960) · [Bảng tải của UniVTG](https://github.com/showlab/UniVTG/blob/main/install.md) | UniVTG cung cấp nhãn và đặc trưng trích sẵn. Chưa xác minh được nguồn tải video gốc UT Egocentric để chạy các phương pháp cần giải mã video. |
| ActivityNet Captions | [Trang dự án tại Stanford](https://cs.stanford.edu/people/ranjaykrishna/densevid/) | Tải chú thích sự kiện có mốc thời gian. Cần lấy video tương ứng riêng và cố định danh sách video thuộc tập validation trước khi so sánh. |

Kiểm tra điều kiện sử dụng của video và nhãn tại từng nguồn trước khi tải. Lưu dữ liệu theo [cấu trúc thư mục nội bộ](data/README.md) và không đưa vào Git.
