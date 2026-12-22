# AGENTS.md

Hướng dẫn cho AI coding agent (Claude Code, Codex, Cursor, Copilot, ...) làm việc trong repo này.
Đọc file này trước khi sửa code. Bối cảnh đề tài, thuật toán và kế hoạch nằm trong [README.md](README.md).
Phạm vi sản phẩm, story và yêu cầu phi chức năng nằm trong [docs/product/](docs/product/prd.md).

## 1. Project Context

| Mục | Nội dung |
|---|---|
| Tên dự án | **vidsum** – Tóm tắt video dài thành bảng khung hình tiêu biểu (Long Video Keyframe Summarization), phiên bản 0.1 |
| Bối cảnh | Dự án thực tập (intern) cá nhân, nghiên cứu và benchmark — **không phải sản phẩm thương mại**; dữ liệu benchmark chỉ dùng nội bộ, không phân phối lại |
| Mục tiêu | Chọn đúng K khung đại diện cho video dài, quay liền, không lời (camera giám sát, công trường, họp); so sánh với công cụ thật trên cùng dữ liệu; ra phần mềm người khác dùng được (web app, API, thư viện Python) |
| Ba trụ cột | **Optimization** (hàm submodular + Greedy, bảo đảm ≥ (1 − 1/e) tối ưu) · **AI** (CLIP/SigLIP cho đặc trưng và truy vấn chữ; LLM/VLM tùy chọn) · **Evaluation** (benchmark với đối thủ thật, metric nằm ngoài hàm mục tiêu) |
| Kiến trúc | Một package Python chia tầng, lõi toán chỉ dùng numpy ([ADR-0001](docs/adr/0001-loi-toan-chi-phu-thuoc-numpy.md)); xử lý bất đồng bộ theo job: API → Redis → worker; PostgreSQL là nguồn sự thật của video/job/kết quả, file lớn trên MinIO ([ADR-0002](docs/adr/0002-stack-san-pham-postgres-docker-compose.md)) |
| Tech stack | Python 3.12, numpy · open_clip (CLIP/SigLIP), OpenCV, FFmpeg · FastAPI, SSE · arq + Redis · PostgreSQL 16 (SQLAlchemy 2, Alembic) · MinIO/S3 · Streamlit · pytest + Hypothesis, ruff, mypy strict · uv, Docker Compose, GitHub Actions |
| Mục tiêu benchmark | SumMe, TVSum, VSUMM, QFVS, ActivityNet Captions (tập con); so với FFmpeg, PySceneDetect, PyMovieprint, uniform, random, top-k, MMR trên cùng video, cùng K; thời gian xử lý mỗi giờ video ≤ `TBD`; video dài tối đa `TBD` giờ — **là mục tiêu nghiên cứu, chưa đạt được; `TBD` chỉ được điền bằng số đo thật** |
| Trạng thái | Đã có: lõi chọn khung có kiểm chứng, hạ tầng docker compose, schema DB. Chưa có: pipeline video, trích đặc trưng, benchmark, API nghiệp vụ. Trạng thái mới nhất: [user-stories.md](docs/product/user-stories.md) |

Hàm mục tiêu chính:

```
F(S) = λ · Σ_{i∈S} r(i) + (1 − λ) · (1/N) · Σ_{j∈V} max_{i∈S} sim(i, j)      với |S| <= K
```

- AI (CLIP/SigLIP, LLM, VLM) **cung cấp thông tin**: đặc trưng, điểm độ liên quan, chú thích.
- Submodular + Greedy **đưa ra quyết định chọn**.

## 2. Lệnh thường dùng

```bash
uv sync --group dev --extra server      # lõi + API/DB/worker + công cụ dev (không torch)
uv sync --group dev --extra server --extra pipeline   # thêm opencv + torch + open_clip
uv sync --group dev --extra server --extra pipeline --extra cuda   # máy có GPU NVIDIA: torch CUDA 12.8 (docs/adr/0005)
uv run pytest -m "not slow"             # test nhanh (CI chạy lệnh này)
uv run pytest --cov                     # kèm coverage
uv run ruff check . && uv run ruff format .
uv run mypy                             # strict trên src/vidsum
uv run pre-commit install               # cài hook một lần

# Hạ tầng (Postgres, Redis, MinIO) — xem docs/adr/0002
cp .env.example .env
docker compose up --build               # cả hệ thống; API ở http://localhost:8000/docs
docker compose -f docker-compose.yml -f docker-compose.gpu.yml up --build   # worker dùng GPU NVIDIA
docker compose up -d postgres redis minio minio-init   # chỉ hạ tầng, chạy API/worker trên máy
uv run alembic upgrade head             # áp migration
uv run alembic revision --autogenerate -m "mo ta"      # sau khi sửa storage/models.py
uv run uvicorn vidsum.api.main:create_app --factory --reload
uv run arq vidsum.worker.main.WorkerSettings
```

Trước khi báo "xong": `ruff check`, `ruff format --check`, `mypy`, `pytest` phải cùng xanh.
Báo kết quả bằng số liệu thật (số test, coverage), không báo "chắc là chạy được".

## 3. Kiến trúc và quy tắc phụ thuộc

```
src/vidsum/
  domain/       kiểu dữ liệu thuần (Frame, VideoFrames, Selection)
  objectives/   ★ LÕI: hàm mục tiêu (SetFunction, FacilityLocation, Modular, Mixture)
  optimizers/   ★ LÕI: Greedy, LazyGreedy (Template Method)
  similarity/   ma trận tương đồng, cắt về [0, 1]
  features/     trích đặc trưng (Factory, Decorator cache)
  scoring/      điểm độ liên quan r(i)
  selectors/    FrameSelector (Strategy) + adapters/ cho công cụ ngoài (Adapter)
  explain/      giải thích lợi ích biên
  pipeline/     cắt khung -> đặc trưng -> chọn -> chú thích (Pipeline, Observer)
  storage/      models.py (SQLAlchemy), repositories.py (Repository), blob.py (MinIO/S3/local)
  api/          FastAPI: tạo job, trả kết quả, SSE tiến độ
  worker/       arq: nhận job từ Redis, chạy pipeline, ghi kết quả
  app/          Streamlit
  settings.py   cấu hình từ biến môi trường VIDSUM_*
  __init__.py   summarize() (Facade)
migrations/     Alembic (một file mỗi thay đổi schema)
benchmarks/     loader dataset, metric, script chạy so sánh (không thuộc package)
tests/          unit/ (nhanh, không cần GPU), integration/ (đánh dấu @pytest.mark.slow nếu chậm)
```

**Quy tắc phụ thuộc (bắt buộc):**

- `domain`, `objectives`, `optimizers` **chỉ** được import `numpy` và các module lõi khác.
  Không import torch, cv2, ffmpeg, fastapi, streamlit ở đây.
- Tầng ngoài phụ thuộc vào lõi, không bao giờ ngược lại.
- Thư viện nặng (torch, open_clip, cv2, faiss, scenedetect) được import **bên trong** module cài
  đặt cụ thể, và khai báo trong `[project.optional-dependencies]` của `pyproject.toml`.
- `benchmarks/` được import `vidsum`; `vidsum` không được import `benchmarks`.
- Quy tắc trên được kiểm tự động bởi `tests/unit/test_dependency_rules.py`.

**Database và hạ tầng:**

- Đổi schema => sửa `storage/models.py` rồi tạo migration mới bằng `alembic revision --autogenerate`,
  **đọc lại file sinh ra** (autogenerate hay sai server_default, enum). Không sửa migration đã commit.
- Model dùng kiểu trung lập (`Uuid`, `JsonType`) để test chạy trên SQLite; không dùng kiểu riêng
  Postgres trực tiếp trong model.
- Repository không `commit()`; handler hoặc worker task quyết định ranh giới transaction.
- File lớn (video, khung, `.npy`) đi qua `BlobStore`, không lưu vào database.
- Xử lý video luôn chạy trong worker, không bao giờ trong HTTP request. Job lỗi phải được
  `mark_failed`, không để treo ở `running`.
- Không hard-code mật khẩu; đọc từ `Settings`. `.env` không được commit.

## 4. Bất biến toán học (không được phá)

Mọi lớp con `SetFunction` (xem `src/vidsum/objectives/base.py`) phải thỏa:

1. chuẩn hóa `f(∅) = 0`, 2. đơn điệu, 3. submodular, 4. `gain(state(S), x) == value(S ∪ {x}) − value(S)`.

Hệ quả khi code:

- Độ tương đồng và điểm số phải **không âm** và **cố định trước khi tối ưu**. Cosine phải cắt
  về [0, 1] (`similarity.cosine_similarity_01`).
- Trọng số trong `Mixture` không âm.
- `state` là bất biến: `add()` trả về state mới, không sửa state cũ.
- **Thêm hàm mục tiêu mới => thêm nó vào `build_objective` trong
  `tests/unit/objectives/test_submodular_properties.py`** để Hypothesis kiểm tra 4 tính chất.
- Sửa optimizer => test so với nghiệm vét cạn (`tests/unit/optimizers/`) phải còn xanh.

## 5. Chuẩn code (bắt buộc khi thiết kế, viết và review)

Ký hiệu: ⚙ = công cụ chặn tự động (ruff / mypy / pytest / CI), 👁 = kiểm khi review.
Quy tắc ⚙ không được lách bằng `# noqa` hay `# type: ignore` trừ khi ghi **mã lỗi cụ thể và
lý do** ngay trên cùng dòng, ví dụ `# type: ignore[arg-type]  # boto3-stubs thiếu overload`.

### 5.1. Clean code

**Đặt tên** 👁
- Tên nói ý định, dùng từ của miền bài toán: `coverage`, `relevance`, `marginal_gain`, `selected`.
  Cấm tên vô nghĩa: `data`, `tmp`, `res`, `obj2`, `do_stuff`, `helper`.
- Ký hiệu toán ngắn (`k`, `n`, `x`, `S`, `lam`) chỉ dùng khi khớp đúng công thức trong README
  và docstring có ghi công thức đó.
- Hàm là động từ (`build_similarity`, `mark_failed`), lớp là danh từ, bool bắt đầu bằng
  `is_` / `has_` / `should_`. Có đơn vị thì đưa vào tên: `timestamp_s`, `runtime_ms`, `max_upload_mb`.
- Tên biến, hàm, lớp bằng **tiếng Anh**; docstring, comment, thông báo lỗi bằng **tiếng Việt**.

**Hàm**
- Làm đúng một việc, khoảng ≤ 40 dòng 👁; độ phức tạp vòng ≤ 10 ⚙ (C901); ≤ 5 tham số ⚙ (PLR0913);
  ≤ 12 nhánh ⚙ (PLR0912). Từ 3 tham số trở lên dùng keyword-only (`*`) 👁.
- Không dùng tham số cờ bool để đổi hành vi (`select(..., fast=True)`): tách hàm hoặc dùng Strategy 👁.
- Return sớm thay cho `if` lồng nhau; tối đa 3 cấp thụt lề 👁.
- Không có side effect ẩn: hàm `get_*` / `compute_*` không ghi DB, không sửa input. Với numpy,
  không sửa mảng đầu vào tại chỗ; trả về mảng mới 👁.

**Khác**
- Không magic number: đặt hằng số có tên ở đầu module (`_EPS = 1e-12`), hoặc đưa vào `Settings` /
  `configs/*.yaml` nếu người dùng cần chỉnh 👁.
- Comment giải thích **tại sao**, không giải thích **cái gì**. Không để lại code bị comment ⚙ (ERA).
  TODO phải ghi mốc: `TODO (ngày 8): ...`.
- Docstring bắt buộc cho mọi lớp và hàm public: mục đích, công thức (nếu là toán), shape mảng
  (`(N, D)`), đơn vị, ràng buộc đầu vào (ví dụ "sim phải nằm trong [0, 1]") 👁.
- DRY theo quy tắc ba lần: lặp lại lần thứ ba mới tách thành hàm chung; không trừu tượng hóa sớm 👁.
- Không `print` trong thư viện ⚙ (T20); dùng `logging.getLogger(__name__)`. Chỉ `cli.py` được print.
- Notebook chỉ để khám phá; logic dùng lại phải nằm trong `src/` hoặc `benchmarks/` 👁.

### 5.2. Code quality

**Cổng chất lượng** ⚙: `ruff check`, `ruff format --check`, `mypy` (strict), `pytest`,
`alembic check` phải cùng xanh trước khi báo xong. Báo kết quả bằng con số thật.

**Kiểu dữ liệu**
- Type hint đầy đủ ⚙ (mypy strict). Tránh `Any` trong API public; nếu buộc phải dùng thì ghi lý do 👁.
- `Protocol` cho interface, `@dataclass(frozen=True)` cho value object, `StrEnum` cho tập giá trị
  cố định thay vì chuỗi rời rạc 👁. Mảng numpy annotate bằng `FloatArray` và ghi shape trong docstring.

**Xử lý lỗi** 👁
- Kiểm tra đầu vào ở biên (constructor, API handler) và raise `ValueError` / `TypeError` với
  thông điệp nói rõ **sai gì và cách sửa** ("similarity phải nằm trong [0, 1]; hãy cắt cosine trước").
- Cấm `except Exception: pass` và cấm nuốt lỗi. Chỉ bắt lỗi rộng ở ranh giới ngoài cùng:
  worker task (gọi `mark_failed`) và API (trả HTTP 500 kèm log).
- Exception riêng của miền kế thừa `VidsumError`, đặt trong `vidsum/errors.py` (tạo khi cần lần đầu).

**Bảo mật, thời gian, đường dẫn**
- ⚙ (S): không `eval` / `exec` / `pickle` trên dữ liệu người dùng; không `subprocess(..., shell=True)`;
  gọi ffmpeg bằng danh sách tham số. Key của blob phải chặn path traversal. Secret chỉ đọc từ `Settings`.
- ⚙ (DTZ): `datetime` luôn có timezone (UTC).
- ⚙ (PTH): thao tác đường dẫn bằng `pathlib`.

**Hiệu năng** 👁
- Không dùng vòng lặp Python trên ma trận N×N khi vector hóa được. Hàm O(N²) phải ghi chi phí bộ
  nhớ trong docstring.
- Chỉ tối ưu khi có số đo (benchmark hoặc profile) đính kèm.

**Test**
- Mọi thay đổi hành vi phải kèm test. Sửa bug thì viết test tái hiện lỗi **trước** 👁.
- Coverage của lõi (`objectives`, `optimizers`, `selectors`) ≥ 90%; coverage toàn dự án không được giảm 👁.
- Tên test mô tả hành vi (`test_job_failure_records_error`), bố cục Arrange – Act – Assert 👁.
- Không mock thứ mình sở hữu khi đã có bản thật nhẹ (`LocalBlobStore`, SQLite). Chỉ mock ranh giới
  ngoài: mạng, model nặng, dịch vụ trả phí 👁.
- Test phải deterministic: seed cố định, không phụ thuộc mạng hay giờ hệ thống 👁.
- Luôn có trường hợp biên: `k = 0`, `k > N`, `N = 0`, video 1 khung, ma trận sim toàn 0 hoặc toàn 1 👁.

### 5.3. SOLID

| Nguyên lý | Nghĩa trong dự án này | Dấu hiệu vi phạm |
|---|---|---|
| **S** – Single Responsibility | Mỗi lớp/module một lý do để thay đổi. `FacilityLocation` chỉ tính hàm, không dựng ma trận tương đồng (việc của `similarity/`). Repository không gọi model; selector không ghi DB | Tên chứa `And`, `Manager`, `Utils`; file > 300 dòng; lớp import cả numpy lẫn sqlalchemy |
| **O** – Open/Closed | Thêm phương pháp = thêm lớp mới hiện thực interface có sẵn (`SetFunction`, `FrameSelector`, `FeatureExtractor`, `RelevanceScorer`, `BlobStore`). Việc chọn lớp theo cấu hình nằm ở **một** Factory duy nhất | `if method == "..."` / `elif` theo tên phương pháp ở chỗ sử dụng |
| **L** – Liskov Substitution | Lớp con giữ nguyên hợp đồng của interface, gồm hợp đồng toán (mục 4) và hợp đồng hành vi: `FrameSelector` trả đúng `min(k, N)` khung không trùng; `BlobStore.put_*` trả về URI. Mọi lớp con phải chạy qua cùng bộ test hợp đồng (parametrize) | Lớp con ném `NotImplementedError` để "tắt" một phương thức; bên gọi phải `isinstance` để xử lý riêng |
| **I** – Interface Segregation | Interface nhỏ, theo nhu cầu bên dùng. `FrameSelector` chỉ có `select` | Interface gộp `select + evaluate + visualize`; lớp hiện thực phải để trống phương thức không dùng |
| **D** – Dependency Inversion | Tầng cao phụ thuộc abstraction; phụ thuộc cụ thể được tiêm qua constructor (`SubmodularSelector(optimizer=...)`, `create_app(settings)`). Chỉ lắp ráp đối tượng ở *composition root*: `api/main.py`, `worker/main.py`, `cli.py`, `benchmarks/run_*.py` | Tạo engine DB, model CLIP, boto3 client ở mức module; biến toàn cục mutable; `import` lõi -> tầng ngoài |

### 5.4. Design patterns

Nguyên tắc chung 👁:
- Dùng pattern để giải quyết vấn đề có thật, không để "cho có pattern". Thêm pattern mới hoặc
  interface mới phải nêu lý do (trong mô tả thay đổi; nếu ảnh hưởng kiến trúc thì viết ADR).
- Ưu tiên composition hơn inheritance. Kế thừa chỉ dùng cho hợp đồng `ABC` và Template Method;
  tối đa 2 tầng kế thừa.
- `Protocol` cho Strategy/Adapter (không ép kế thừa); `ABC` khi có logic dùng chung hoặc hợp đồng
  cần cưỡng chế (`SetFunction`, `GreedyBase`).

| Pattern | Vị trí | Quy tắc bắt buộc |
|---|---|---|
| Strategy | `selectors/` (`FrameSelector`), `scoring/` (`RelevanceScorer`) | Phương pháp mới = lớp mới; thêm vào test hợp đồng `SELECTORS` |
| Adapter | `selectors/adapters/` | Bọc công cụ ngoài, chuyển đầu ra về `Selection`; kiểu dữ liệu của thư viện ngoài không lọt ra khỏi adapter |
| Composite | `objectives/mixture.py` | `Mixture` chỉ tổ hợp các thành phần, không tự tính công thức riêng; trọng số không âm |
| Template Method | `optimizers/base.py` | Lớp con chỉ override `_pick` / `_prepare`, không override `maximize` |
| Factory | `features/factory.py` (sắp có) | Nơi duy nhất ánh xạ tên trong cấu hình -> lớp cụ thể |
| Decorator | `features/cache.py`, đo thời gian | Cùng interface với đối tượng được bọc; không đổi kết quả |
| Pipeline | `pipeline/` | Mỗi bước có input/output rõ ràng, thử độc lập được |
| Observer | `pipeline/` -> SSE ở `api/` | Pipeline phát sự kiện, không biết ai nghe; không import `api` |
| Repository | `storage/repositories.py` | Không `commit()`; trả về model, không trả `Session` hay `Query` ra ngoài |
| Facade | `vidsum.summarize` | API public ổn định; nội bộ thay đổi tự do |

**Anti-pattern bị cấm** 👁: Singleton và biến toàn cục mutable (dùng tiêm phụ thuộc); God object
(`Manager`, `Utils`, `Helper` ôm mọi thứ); Service Locator; kế thừa chỉ để dùng lại code;
rẽ nhánh hành vi bằng `isinstance` theo lớp cụ thể (dùng đa hình).

### 5.5. Quy trình viết code

1. Đọc interface và test hiện có của vùng sắp sửa.
2. Thiết kế: xác định tầng (lõi hay ngoài), interface sẽ hiện thực hoặc dùng. Cần interface mới,
   thư viện mới hoặc đổi kiến trúc thì nêu lý do trước khi viết (ADR nếu ảnh hưởng kiến trúc).
3. Viết test **trước** code, theo tiêu chí chấp nhận đã có (mục 8): test hợp đồng + trường hợp biên.
   Chạy và thấy test **đỏ** đúng lý do (thiếu hành vi, không phải lỗi cú pháp hay import) rồi mới sang bước 4.
   Test xanh khi chưa có code nghĩa là test không kiểm gì, phải sửa.
   Ngoại lệ: phần chưa biết cách viết test trước (thăm dò thư viện ngoài, hạ tầng như compose, GPU).
   Khi đó ghi lý do vào commit, và viết test ngay sau khi hành vi đã rõ, **trước khi báo xong**.
4. Viết phần code nhỏ nhất để test qua, rồi refactor khi test đang xanh.
5. Chạy cổng chất lượng (mục 5.2) và báo kết quả bằng số.

Giữ phạm vi: không refactor ngoài nhiệm vụ trong cùng thay đổi; thấy vấn đề khác thì ghi lại
và báo, không tự sửa lan.

### 5.6. Checklist review

Dùng khi review code của người khác **và** tự review trước khi báo xong. Mỗi phát hiện ghi:
mức độ, `file:dòng`, vấn đề, lý do, đề xuất sửa. Mức độ:
- **[chặn]**: sai đúng đắn; phá hợp đồng toán hoặc hợp đồng interface; vi phạm quy tắc phụ thuộc;
  lỗ hổng bảo mật; thiếu test cho hành vi mới; cổng CI đỏ; migration chưa đọc lại.
- **[nên sửa]**: vi phạm SOLID, sai pattern, tên khó hiểu, hàm quá dài, thiếu docstring, lỗi bị nuốt.
- **[gợi ý]**: cách viết gọn hơn, cải thiện không bắt buộc.

| Hạng mục | Câu hỏi |
|---|---|
| Đúng đắn | Logic đúng? Đủ trường hợp biên? Giữ 4 tính chất ở mục 4? Giữ hợp đồng interface? |
| Kiến trúc | Đúng tầng? Không vi phạm quy tắc phụ thuộc (mục 3)? Phụ thuộc được tiêm, không global? |
| SOLID & pattern | Theo đúng bảng 5.3 và 5.4? Có `if/elif` theo tên phương pháp không? |
| Clean code | Tên rõ? Hàm ngắn, một việc? Có magic number, code bị comment, `print`? |
| Lỗi & bảo mật | Kiểm tra đầu vào ở biên? Có nuốt lỗi? Secret, path traversal, `shell=True`? |
| Test | Có test cho hành vi mới? Deterministic? Coverage không giảm? |
| Database | Migration mới đã đọc lại? `alembic check` xanh? Repository không commit? |
| Tài liệu | Docstring đủ? Cập nhật AGENTS.md / ADR / README khi đổi quy ước hoặc kiến trúc? |

### 5.7. Quy ước riêng của dự án

- Mọi `FrameSelector` trả về đúng `min(k, N)` khung, không trùng. Selector mới phải được thêm vào
  danh sách `SELECTORS` trong `tests/unit/selectors/test_selectors.py`.
- Không thêm thành phần "AI cho có" (ví dụ Whisper cho video không lời, gọi pipeline cố định là agent).

## 6. Dữ liệu và giấy phép

- **Không bao giờ commit dữ liệu** (video, khung hình, đặc trưng `.npy`, weights). Tất cả nằm
  trong `data/` (đã có trong `.gitignore`). Xem [data/README.md](data/README.md).
- Không phân phối lại video của SumMe, TVSum, VSUMM, QFVS, ActivityNet; chỉ commit script tải
  và bảng kết quả (`benchmarks/results/*.csv`).
- Demo công khai dùng video tự quay hoặc video có giấy phép CC BY.
- Test unit dùng dữ liệu tổng hợp (numpy), không phụ thuộc mạng hay dataset thật.

## 7. Đánh giá

- Metric phải nằm **ngoài** hàm mục tiêu (bài học từ nghiên cứu gốc: GroupCov gắn với D(C) nên
  không phải bằng chứng độc lập).
- Luôn so với baseline `uniform` và `random` trên cùng video, cùng K.
- Báo cáo trung thực cả trường hợp thua, kèm lý do.

## 8. Quy trình

- **Docs trước, code sau (bắt buộc)**: thứ tự làm một tính năng là
  (1) tiêu chí chấp nhận trong user-stories.md, (2) schema/endpoint trong api-contract.md nếu đổi API,
  (3) ADR nếu đổi kiến trúc hoặc thêm phụ thuộc lớn, (4) test, (5) code, (6) cập nhật trạng thái và số đo.
  Docs của bước 1–3 phải nằm trong commit **riêng, đứng trước** commit code (`git log` phải cho thấy
  thứ tự đó). Trong lúc code mà phát hiện tiêu chí sai hoặc thiếu: dừng, sửa docs trước (commit riêng,
  nêu lý do), rồi mới sửa code. Cấm viết tiêu chí/ADR/contract sau khi code đã xong để "hợp thức hóa".
  Việc không có story (hạ tầng, sửa lỗi nhỏ) thì ghi lý do vào commit; đổi hành vi thì vẫn phải có story.
- **Làm theo story** trong [docs/product/user-stories.md](docs/product/user-stories.md):
  - Tính năng mới phải gắn với một story. Chưa có story thì **hỏi trước**, không tự thêm phạm vi.
  - Trước khi code một story: viết tiêu chí chấp nhận (Cho / Khi / Thì) vào mục "Chi tiết" theo mẫu;
    mỗi tiêu chí ứng với ít nhất một test. Story ở trạng thái `doing` hoặc `done` mà chưa có mục
    "Chi tiết" là vi phạm quy trình.
  - Làm xong: cập nhật cột Trạng thái, thay `TBD` trong [nfr.md](docs/product/nfr.md) bằng số đo thật.
  - Đổi endpoint: cập nhật [api-contract.md](docs/product/api-contract.md) **trước** khi code endpoint.
  - Không tự bịa con số cho các mục `TBD`; chỉ điền khi đã đo.
- Quyết định kiến trúc quan trọng ghi vào `docs/adr/NNNN-ten-quyet-dinh.md` (mẫu: `docs/adr/0000-template.md`).
- Commit nhỏ, mỗi commit một ý; message dạng `feat: ...`, `fix: ...`, `test: ...`, `docs: ...`.
- Không tự push hay mở PR khi chưa được yêu cầu.
- Khi vướng: dừng lại, nêu các phương án đã thử và đề xuất, thay vì đoán.
