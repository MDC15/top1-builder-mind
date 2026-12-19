---
name: ship-fast
description: Ship bản thô chạm người dùng thật, gắn đo lường và lặp nhanh. Dùng khi đã chốt scope v1, sắp ra mắt, hoặc cần kế hoạch ship và đo kết quả trong ngày hoặc tuần (ship, launch, MVP, release).
license: MIT
metadata:
  author: MDC15
  version: "1.0.0"
---
# ship-fast

Ship bản thô, đo thật, lặp nhanh.

## Khi nào dùng
- Đã chốt scope v1, chuẩn bị cho người dùng thật dùng thử.
- Cần kế hoạch ship, đo lường và ngày review kết quả.

## Quy trình
1. Định nghĩa "ship" = người dùng thật chạm được, không phải merge code.
2. Cắt mọi thứ không chặn luồng chính.
3. Gắn đo lường trước khi ship: 1 metric chính.
4. Kế hoạch làm tay (do things that don't scale) cho 10 người đầu.
5. Ghi dự đoán vào `memory/decisions.jsonl` trước khi đo; ghi outcome sau.
6. Output: checklist ship + metric + ngày review kết quả.

## Tiêu chuẩn xong
- 1 metric chính, có ngưỡng pass/fail và hạn đo cụ thể.
- Có ít nhất 10 người dùng thật nhận được bản ship (làm tay cũng được).
- Dự đoán và kết quả được ghi vào memory.
