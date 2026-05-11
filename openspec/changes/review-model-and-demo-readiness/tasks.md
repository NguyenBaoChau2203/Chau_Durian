## 1. P0 - Bắt buộc trước báo cáo

- [x] Chốt và tài liệu hóa tiêu chí `report-grade` cho experiment, gồm seed, commit, dataset checksum/signature, split protocol, artifact completeness, và warning policy.
- [x] Rà soát `run_history` hiện tại để đảm bảo các run mới có metadata tối thiểu và được gắn đúng trạng thái quick/full/report-grade.
- [x] Xác nhận pipeline train hiện tại không có leakage rõ ràng ở feature whitelist, group split, preprocessing, hoặc SMOTE placement.
- [x] Kiểm tra và chuẩn hóa thông điệp demo để cảnh báo rõ quick run không phải report-grade.
- [x] Bổ sung diễn giải ngắn trong web local cho confusion matrix, F1-macro, accuracy, và điểm nhấn nhầm lẫn Xanh ↔ Chin.

## 2. P1 - Nên làm nếu còn thời gian

- [x] Thêm màn hình hoặc panel so sánh 2 run gần nhất theo dataset signature, best model, holdout F1, và report-grade status.
- [x] Bổ sung export summary tối thiểu cho run đã chọn để dùng trong báo cáo hoặc slide.
- [ ] Backfill các run lịch sử quan trọng để có chỉ mục thống nhất và dễ audit hơn.
- [x] Thêm các cảnh báo UI khi artifact thiếu, khi run là quick, hoặc khi kết quả không đủ report-grade.
- [ ] Bổ sung ghi chú tài liệu về lý do XGBoost + SMOTE tốt hơn Random Forest + SMOTE trên bộ dữ liệu hiện tại.

## 3. P2 - Dep hon nhung khong bat buoc

- [x] Add a lightweight run-history dashboard with a simple filter and direct summary links for recent runs.
- [ ] Deferred: multi-seed or repeated-split comparison. Reason: useful statistically, but too expensive and risky before the current report checkpoint.
- [x] Add a metadata-only Markdown export from run history via `tools/export_run_history_report.py`.
- [ ] Deferred: PDF export. Reason: Markdown is lower risk and enough for slides/meeting notes.
- [ ] Deferred: versioned model artifacts per run. Reason: valuable long term, but it changes artifact policy and should be proposed separately.
