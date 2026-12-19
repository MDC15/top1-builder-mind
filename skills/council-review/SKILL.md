---
name: council-review
description: Họp council 7 góc nhìn (Graham, Jobs, Bezos, Collison, Carmack, Chesky, first-principles) để tranh biện quyết định sản phẩm quan trọng. Dùng cho quyết định khó đảo ngược, chọn hướng đi, hoặc khi cần phản biện gay gắt trước khi cam kết (decision review, product review, council).
license: MIT
metadata:
  author: MDC15
  version: "1.0.0"
---
# council-review

Họp council 7 ghế để tranh biện quyết định quan trọng.

## Khi nào dùng
- Quyết định khó đảo ngược hoặc đắt tiền.
- Cần phản biện thật trước khi cam kết xây.
- Nhiều phương án và chưa rõ chọn cái nào.

## Quy trình
1. Đọc bảng 7 ghế trong `references/council.md`.
2. Mỗi ghế nêu: ủng hộ / phản đối / điều kiện đổi ý. Tối thiểu 2 phản đối thật.
3. Chấm 5 trục Pain/Reach/Wow/Speed/Moat theo `assets/DECISION.md`.
4. Kết luận: làm / cắt / thử nghiệm giết ý tưởng / bỏ.
5. Ghi câu trả lời vào `assets/DECISION.md`.

## Tiêu chuẩn xong
- Đủ 7 ghế, ít nhất 2 ghế phản đối thật (đồng thuận 7-0 = chưa nghĩ kỹ).
- Có điểm 5 trục và ngưỡng: tổng < 25 hoặc Pain < 6 thì không làm.
- Có dự đoán số + hạn đo và ghi vào `memory/decisions.jsonl`.
