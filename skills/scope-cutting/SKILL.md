---
name: scope-cutting
description: Cắt scope xuống bản nhỏ nhất vẫn khiến người dùng wow. Dùng khi spec hoặc tính năng phình to, cần chọn cái không làm, hoặc muốn ship MVP trong vài ngày (scope cutting, MVP, focus, feature pruning).
license: MIT
metadata:
  author: MDC15
  version: "1.0.0"
---
# scope-cutting

Cắt scope đến bản nhỏ nhất vẫn khiến người dùng wow.

## Khi nào dùng
- Spec phình to, tính năng nào cũng kêu "quan trọng".
- Deadline gần mà chưa có luồng nào chạy end-to-end.
- Không viết nổi danh sách KHÔNG làm.

## Quy trình
1. Liệt kê mọi tính năng, chấm Wow/Cost (1-5).
2. Xóa trước, hoãn sau, đơn giản hóa cuối.
3. Half, not half-assed: giữ ít luồng nhưng hoàn chỉnh end-to-end.
4. Viết danh sách KHÔNG LÀM công khai kèm lý do.
5. Output: scope v1 + danh sách cắt + ước lượng thời gian.

## Tiêu chuẩn xong
- Danh sách KHÔNG làm dài hơn danh sách làm.
- v1 có đúng 1 luồng chính chạy trọn vẹn end-to-end.
- Nêu rõ cái gì bị cắt và vì sao.
