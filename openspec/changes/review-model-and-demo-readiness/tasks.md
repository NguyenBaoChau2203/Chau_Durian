## 1. P0 - Bắt buộc trước báo cáo

- [x] Chốt và tài liệu hóa tiêu chí `report-grade` cho experiment, gồm seed, commit, dataset checksum/signature, split protocol, artifact completeness, và warning policy.
- [x] Rà soát `run_history` hiện tại để đảm bảo các run mới có metadata tối thiểu và được gắn đúng trạng thái quick/full/report-grade.
- [x] Xác nhận pipeline train hiện tại không có leakage rõ ràng ở feature whitelist, group split, preprocessing, hoặc SMOTE placement.
- [x] Kiểm tra và chuẩn hóa thông điệp demo để cảnh báo rõ quick run không phải report-grade.
- [x] Bổ sung diễn giải ngắn trong web local cho confusion matrix, F1-macro, accuracy, và điểm nhấn nhầm lẫn Xanh ↔ Chin.

## 2. P1 - Nên làm nếu còn thời gian

- [ ] Thêm màn hình hoặc panel so sánh 2 run gần nhất theo dataset signature, best model, holdout F1, và report-grade status.
- [ ] Bổ sung export summary tối thiểu cho run đã chọn để dùng trong báo cáo hoặc slide.
- [ ] Backfill các run lịch sử quan trọng để có chỉ mục thống nhất và dễ audit hơn.
- [ ] Thêm các cảnh báo UI khi artifact thiếu, khi run là quick, hoặc khi kết quả không đủ report-grade.
- [ ] Bổ sung ghi chú tài liệu về lý do XGBoost + SMOTE tốt hơn Random Forest + SMOTE trên bộ dữ liệu hiện tại.

## 3. P2 - Đẹp hơn nhưng không bắt buộc

- [ ] Làm dashboard lịch sử run có filter, sort, và xem nhiều artifact trực tiếp.
- [ ] Thêm so sánh nhiều seed hoặc nhiều split để tăng độ thuyết phục thống kê.
- [ ] Chuẩn hóa tự động xuất report markdown/PDF từ run history.
- [ ] Tách versioned model artifacts theo run thay vì chỉ ghi đè mô hình tốt nhất.
