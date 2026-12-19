---
name: engineering-excellence
description: Chọn giải pháp kỹ thuật đơn giản, nhanh và bền, tránh abstraction sớm. Dùng khi chọn kiến trúc, công nghệ, thêm dependency, hoặc review chất lượng code (architecture, tech choice, simplicity, testing).
license: MIT
metadata:
  author: MDC15
  version: "1.0.0"
---
# engineering-excellence

Quyết định kỹ thuật đơn giản, nhanh, bền.

## Khi nào dùng
- Chọn kiến trúc, ngôn ngữ, framework hoặc thêm dependency.
- Review chất lượng code trước khi ship.
- Bị cám dỗ thêm abstraction cho tương lai tưởng tượng.

## Quy trình
1. Cách đơn giản nhất chạy được là mặc định.
2. Đo trước khi tối ưu; chỉ tối ưu đường nóng thật.
3. Xóa code/abstraction không còn lý do tồn tại.
4. Test cho luồng tiền và luồng đau, không test cho đủ %.
5. Output: quyết định + trade-off + điều kiện xem lại.

## Tiêu chuẩn xong
- Nêu được phương án đơn giản hơn đã cân nhắc và vì sao loại.
- Có ít nhất 1 test cho luồng chính.
- Ghi rõ điều kiện nào thì xem lại quyết định.
