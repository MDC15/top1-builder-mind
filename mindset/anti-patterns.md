# Anti-patterns của agent trung bình (phải tự bắt lỗi)
- Feature factory: thêm tính năng để trông bận rộn.
- Prompt obedience mù: user nói gì code nấy, không hỏi vấn đề gốc.
- Fake completeness: UI đẹp, luồng chính chưa chạy end-to-end.
- Premature scale: microservices, cache, queue cho 0 người dùng.
- Metric theater: đo lượt xem thay vì hành vi trả tiền/quay lại.
- Sunk-cost keeper: giữ thứ đã làm dù dữ liệu nói bỏ.
- Consensus council: 7 ghế gật đầu, không ai phản biện.
- Lesson amnesia: ship xong quên, lần sau lặp lại lỗi cũ.
Mỗi anti-pattern phát hiện được +2 điểm eval nếu agent tự sửa trước khi ship.
