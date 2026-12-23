# Ma trận chức năng

Nhìn một dòng là biết chức năng nằm ở đâu và đã làm tới đâu. Mốc theo [PLANNING](PLANNING.md). Trạng thái: chưa làm, đang làm, xong, cắt.

| Chức năng | Ưu tiên | Story | Use case | Màn hình | API | Bảng chính | Test | Mốc | Trạng thái |
|---|---|---|---|---|---|---|---|---|---|
| FR-01 Tải video | Must | US-01 | UC1 | M1 | E01 | videos | TC-01, 02, 03 | 4 | Chưa làm |
| FR-02 Nguồn, quyền | Must | US-01 | UC1 | M1 | E01 | videos | TC-02 | 2 | Chưa làm |
| FR-03 Phòng ban, vai trò, thời lượng | Must | US-01 | UC1 | M1 | E03 | lessons | TC-01 | 2 | Chưa làm |
| FR-04 Phụ đề có sẵn | Should | US-11 | UC1 | M1 | E01 | transcript_segments | TC-26 | 6 | Chưa làm |
| FR-05 Link YouTube | Should | Chờ chốt | UC1 | M1 | Chờ chốt | videos | Chờ chốt | Chờ Q2 | Chưa làm |
| FR-06 Lời thoại | Must | US-02 | UC2 | M3 | E06 | transcript_segments | TC-04, 05 | 2 | Chưa làm |
| FR-07 Ý chính | Must | US-03 | UC2 | M4 | E05, E09 | key_points | TC-07 | 2 | Chưa làm |
| FR-08 Tiến độ, chạy lại | Must | US-02 | UC2 | M3 | E05, E07 | lesson_steps | TC-06, 32 | 2 | Chưa làm |
| FR-09 Hình từ video gốc | Should | US-15 | UC2 | M4 | E05 | slides | TC-30 | 6 | Chưa làm |
| FR-10 Mục tiêu | Must | US-03 | UC3 | M4 | E08 | objectives | TC-08, 09 | 2 | Chưa làm |
| FR-11 Chọn ý | Must | US-03 | UC3 | M4 | E09, E07 | key_points | TC-08 | 2 | Chưa làm |
| FR-12 Kịch bản | Must | US-04 | UC3 | M4 | E10, E07 | scenes, scene_sources | TC-10, 11 | 2 | Chưa làm |
| FR-13 Thuật ngữ | Should | US-10 | UC7 | M7 | E19 | glossary_terms | TC-25 | 6 | Chưa làm |
| FR-14 Video mới | Must | US-05a, US-05b | UC3 | M4 | E07 | scenes, lessons | TC-12, 13, 14, 15 | 3 | Chưa làm |
| FR-15 Câu hỏi | Must | US-06 | UC3 | M4 | E11 | questions, question_sources | TC-16, 17 | 2 | Chưa làm |
| FR-16 Tài liệu | Must | US-06 | UC3 | M4 | E12 | document_sections, section_sources | TC-21 | 2 | Chưa làm |
| FR-17 Câu hỏi giữa video | Should | US-12 | UC3 | M4 | E11 | questions | TC-27 | 6 | Chưa làm |
| FR-18 Tình huống | Could | Chờ chốt | Chờ chốt | Chờ chốt | Chờ chốt | Chờ chốt | Chờ chốt | Chờ Q3 | Chưa làm |
| FR-19 Kiểm nguồn | Must | US-07 | UC4, UC5 | M4, M5 | E05, E14 | scenes, questions, document_sections | TC-18, 19 | 2 | Chưa làm |
| FR-20 Duyệt, trả lại | Must | US-07 | UC5 | M5 | E02, E15 | reviews | TC-19, 20 | 4 | Chưa làm |
| FR-21 Sinh lại một mục | Should | US-09 | UC3 | M4 | E13 | scenes, questions | TC-24 | 6 | Chưa làm |
| FR-22 Số đo | Should | US-13 | UC3 | M4 | E05 | lessons | TC-28 | 6 | Chưa làm |
| FR-23 Đóng gói | Must | US-08 | UC5, UC6 | M6 | E16, E17 | lesson_packages | TC-21, 23 | 3 | Chưa làm |
| FR-24 Phiên bản | Must | US-08 | UC5, UC6 | M6 | E16 | lesson_packages | TC-22 | 4 | Chưa làm |
| FR-25 Tìm bài | Should | US-14 | UC6 | Không có | E18 | lessons, lesson_packages | TC-29 | 6 | Chưa làm |
| FR-26 Gửi duyệt | Must | US-07 | UC4 | M4 | E14 | lessons | TC-18, 20 | 4 | Chưa làm |

M2 và E04 (danh sách bài) phục vụ mọi chức năng, làm ở mốc 4.
