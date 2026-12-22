## Thay đổi gì và vì sao

<!-- 1–3 câu. Link ADR nếu có quyết định kiến trúc. -->

## Kết quả kiểm tra

<!-- Dán số thật: số test, coverage, thời gian chạy nếu liên quan hiệu năng. -->

## Checklist (AGENTS.md mục 5.6)

- [ ] Docs trước code: tiêu chí chấp nhận / api-contract / ADR nằm trong commit đứng trước commit code

- [ ] Đúng đắn: trường hợp biên, 4 tính chất toán (mục 4), hợp đồng interface
- [ ] Kiến trúc: đúng tầng, không vi phạm quy tắc phụ thuộc, phụ thuộc được tiêm
- [ ] SOLID & pattern theo bảng 5.3 / 5.4, không `if/elif` theo tên phương pháp
- [ ] Clean code: tên rõ, hàm ngắn, không magic number / code bị comment / `print`
- [ ] Lỗi & bảo mật: kiểm tra đầu vào ở biên, không nuốt lỗi, không secret trong code
- [ ] Test cho hành vi mới, deterministic, coverage không giảm
- [ ] Database: migration mới đã đọc lại, `alembic check` xanh
- [ ] Tài liệu: docstring, AGENTS.md / ADR / README đã cập nhật nếu cần
