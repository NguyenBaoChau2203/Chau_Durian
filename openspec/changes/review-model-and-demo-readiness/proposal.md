## Why

Dự án hiện đã có kết quả khá tốt và pipeline đã có dấu hiệu tái lập, nhưng vẫn còn nhiều rủi ro học thuật trước buổi báo cáo: khả năng leakage từ group/feature/SMOTE, chưa có chính sách rõ ràng để phân biệt quick run với report-grade run, và web demo local chưa đủ “audit-friendly” để thuyết phục giảng viên nếu bị hỏi sâu về tính hợp lệ của kết quả. Cần khóa lại chuẩn đánh giá, chuẩn run history và câu chuyện demo trước khi đưa số liệu vào báo cáo.

## What Changes

- Chuẩn hóa tiêu chí “report-grade” cho experiment để chỉ những run đủ điều kiện mới được dùng trong báo cáo chính thức.
- Tách rõ quick run, smoke run, full run và report-grade run trong run history, summary, và demo UI.
- Bổ sung spec cho local demo readiness để đảm bảo web local giải thích được pipeline, trạng thái, cảnh báo, và giới hạn của kết quả hiện tại.
- Chuẩn hóa spec cho experiment comparison / report export để phục vụ đối chiếu run và trích số liệu cho báo cáo.
- Ràng buộc chặt hơn về metadata bắt buộc trong run history: seed, git commit, dataset checksum, command, environment, split protocol, artifact paths, và report-grade flag.
- Làm rõ các điều kiện loại trừ các kết quả chưa đủ mạnh khỏi báo cáo học thuật, thay vì ngầm coi mọi run thành cùng một mức độ tin cậy.

## Capabilities

### New Capabilities
- `report-grade-experiment-readiness`: xác định một experiment có đủ điều kiện đưa vào báo cáo hay không, dựa trên dữ liệu, split, metadata, reproducibility, và artifact completeness.
- `local-demo-readiness`: xác định web demo local phải hiển thị và cảnh báo những gì để thầy có thể hiểu pipeline, kết quả và giới hạn một cách rõ ràng.
- `experiment-comparison-report-export`: xuất và so sánh run theo cách nhất quán để phục vụ audit và viết báo cáo học thuật.

### Modified Capabilities
- `experiment-run-history`: siết yêu cầu metadata, phân loại run, và đánh dấu report-grade rõ ràng hơn.
- `data-artifact-storage`: yêu cầu checksum/signature và policy liên kết với report-grade readiness.

## Impact

- `src/models/train_model_advanced.py`: cần gắn output hiện tại với policy report-grade rõ hơn và ổn định hơn.
- `src/utils/run_history.py`: cần bổ sung/siết metadata, summary generation, và trạng thái report-grade.
- `tools/local_demo_app.py`: cần hiển thị cảnh báo, trạng thái, và so sánh run rõ hơn.
- `tools/generate_run_summary.py`, `tools/backfill_run_history.py`, `tools/inventory_large_artifacts.py`: có thể cần cập nhật để khớp metadata/policy mới.
- `experiments/run_history/*`: sẽ trở thành nguồn audit quan trọng hơn, đặc biệt cho quick vs full vs report-grade.
- `models/training_metadata.json` và `reports/figures/*`: cần nhất quán với run history và summary để tránh số liệu mâu thuẫn khi trình bày.
