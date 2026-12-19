---
name: taste-review
description: Rà soát taste, chi tiết trải nghiệm và các state (empty, loading, error, success) trước khi ship UI hoặc sản phẩm. Dùng khi chuẩn bị release giao diện, landing page, onboarding, hoặc người dùng phàn nàn sản phẩm khó dùng (taste, UX review, UI polish).
license: MIT
metadata:
  author: MDC15
  version: "1.0.0"
---
# taste-review

Review taste và chi tiết trải nghiệm trước khi ship UI hoặc sản phẩm.

## Khi nào dùng
- Chuẩn bị ship giao diện, landing page, onboarding.
- Người dùng phàn nàn sản phẩm khó dùng hoặc thiếu tin tưởng.
- Cần một lượt rà soát chất lượng cảm nhận trước khi release.

## Quy trình
1. Đi luồng chính như người dùng lần đầu, đếm số bước và số click.
2. Kiểm tra đủ empty, loading, error, success state.
3. Chữ viết: ngắn, cụ thể, không thuật ngữ nội bộ.
4. Tốc độ cảm nhận: phản hồi < 100ms hoặc có skeleton thật.
5. Output: 5 lỗi taste nghiêm trọng nhất + cách sửa, ưu tiên theo mức ảnh hưởng.

## Tiêu chuẩn xong
- Đủ 4 state cho luồng chính, không có state nào để mặc định.
- Đếm được số bước/click của luồng chính bằng số cụ thể.
- 5 lỗi taste có cách sửa rõ ràng và người chịu trách nhiệm.
