---
name: self-evolve
description: Tự phản tư và đề xuất cập nhật mindset hoặc skill từ dữ liệu thật. Dùng hàng tuần, sau mỗi lần ship, hoặc khi dự đoán sai lặp lại nhiều lần (retrospective, reflection, evolve, lessons learned).
license: MIT
metadata:
  author: MDC15
  version: "1.0.0"
---
# self-evolve

Tự phát triển tư duy từ dữ liệu thật.

## Khi nào dùng
- Hàng tuần hoặc sau mỗi lần ship.
- Dự đoán sai lặp lại từ 2 lần trở lên.
- Cần quyết định có nên sửa mindset hoặc skill hay không.

## Quy trình
1. Đọc `memory/decisions.jsonl` và `memory/lessons.md` của project. Nếu chưa có, tạo file với schema một dòng JSON: `date`, `decision`, `prediction`, `outcome`, `lesson`.
2. So dự đoán với kết quả thật: sai ở đâu, mẫu nào lặp lại từ 2 lần trở lên?
3. Đề xuất sửa đúng 1-3 dòng trong `mindset/` hoặc 1 skill, kèm bằng chứng.
4. Không sửa theo cảm giác một lần; cần dữ liệu.
5. Output: bản đề xuất patch + lý do + cách kiểm chứng (thêm/sửa case trong `evals/` để đo trước-sau).

## Tiêu chuẩn xong
- Mọi đề xuất trích dẫn ít nhất 2 dòng dữ liệu thật.
- Có case eval trước/sau để kiểm chứng patch.
- Không sửa gì khi mẫu sai chưa lặp lại 2 lần.
