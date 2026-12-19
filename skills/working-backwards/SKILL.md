---
name: working-backwards
description: Viết PR/FAQ và spec từ trải nghiệm người dùng trước khi xây. Dùng khi bắt đầu tính năng lớn, cần chốt phạm vi và tiêu chí pass/fail, hoặc muốn làm lùi từ kết quả (working backwards, PRFAQ, product spec).
license: MIT
metadata:
  author: MDC15
  version: "1.0.0"
---
# working-backwards

Viết PR/FAQ và spec từ trải nghiệm người dùng trước khi xây.

## Khi nào dùng
- Bắt đầu một tính năng hoặc sản phẩm lớn.
- Cần chốt phạm vi, tiêu chí pass/fail trước khi code.
- Cần một trang tóm tắt để mọi người hiểu vì sao và cho ai.

## Quy trình
1. Điền `assets/PRFAQ.md`: viết tiêu đề press release như sản phẩm đã thành công.
2. Đoạn mô tả lợi ích cho khách hàng, không nhắc công nghệ.
3. Trả lời FAQ khó: giá, vì sao bây giờ, vì sao chúng ta, rủi ro.
4. Từ PR/FAQ suy ngược spec vào `assets/SPEC.md` + tiêu chí pass/fail.
5. Output: PR/FAQ và SPEC đã điền, kèm ngày đo.

## Tiêu chuẩn xong
- Người ngoài đọc PR/FAQ hiểu lợi ích trong 30 giây.
- SPEC có người dùng cụ thể, luồng chính, mục "KHÔNG làm", metric + ngưỡng.
- Mỗi tiêu chí có ngưỡng số và hạn đo.
