# Quy ước dự án (Conventions)

## Cấu trúc thư mục hiện tại

| Thư mục | Nội dung | Ghi chú |
|---------|----------|---------|
| `data/raw/[unripe|ripe|mid_ripe]/` | CSV tín hiệu thô | Không sửa trực tiếp dữ liệu thô. |
| `data/processed/` | Inventory, feature CSV và metadata nguồn | Tạo lại bằng script khi cần. |
| `src/features/` | Script trích xuất feature | Pipeline v3 chính nằm ở `extract_features_v3_all_columns.py`. |
| `src/models/` | Script huấn luyện kế thừa | Các script `_advanced` thuộc pipeline v2, không dùng làm kết luận chính nếu chưa tái lập bằng group-level CV. |
| `src/inference/` | Script demo/dự đoán kế thừa | Cần rà lại trước khi dùng với dữ liệu v3. |
| `src/utils/` | Script phân tích hỗ trợ | Ví dụ `analyze_clipping_v3.py`. |
| `experiments/` | Snapshot thí nghiệm và artifact tái lập | Tạo thư mục riêng cho mỗi experiment. |
| `models/` | Model `.pkl` kế thừa và metadata model | Không dùng metadata cũ làm nguồn kết luận duy nhất. |
| `reports/` | Biểu đồ và tài liệu báo cáo | Chỉ đưa kết quả đã có snapshot rõ ràng vào báo cáo chính. |
| `references/` | Paper và slide tham khảo | Tài liệu nền, không phải artifact thí nghiệm mới. |
| `.ai-context/` | Trạng thái, quy ước và journal | Phải cập nhật khi trạng thái nghiên cứu đổi. |

Các path cũ như `data/Raw`, `data/Processed`, `DataAnalyzer/scripts`, `ModelHistory` và `Document` chỉ là dấu vết kế thừa trong tài liệu cũ. Không dùng chúng làm đường dẫn mặc định cho các bước v3/v4.

## Quy ước đặt tên

### File CSV dữ liệu

- Xanh: thư mục `data/raw/unripe/`, nhãn thô `U`, label số `0`.
- Chín: thư mục `data/raw/ripe/`, nhãn thô `R`, label số `1`.
- Vừa chín: thư mục `data/raw/mid_ripe/`, nhãn thô `M`, label số `2`.

### File Python

- Script v1/v2 kế thừa giữ nguyên tên hiện có, ví dụ `extract_features.py`, `extract_features_advanced.py`, `train_model_advanced.py`.
- Script cải tiến mới nên dùng suffix mô tả rõ, ví dụ `extract_features_v3_all_columns.py`, `analyze_clipping_v3.py`, `run_signal_normalization_ablation.py`.
- Không ghi đè script kế thừa nếu chưa có lý do rõ ràng.

### Experiment

- Thư mục experiment đặt trong `experiments/v{N}_{short_description}/`.
- Mỗi experiment mới nên có tối thiểu:
  - `snapshot.json`
  - `training_metadata.json`
  - `feature_schema.json`
  - `classification_report.csv`
  - `confusion_matrix_group_cv.png`
  - `fold_assignments.csv`
  - `notes.md`

## Label mapping

```python
LABEL_NAMES = {0: "Xanh", 1: "Chin", 2: "Vua"}
```

## Thư viện chính

- Wavelet: package pip `PyWavelets`, import name `pywt`, wavelet `db2`.
- ML: `scikit-learn`, `xgboost`, `imbalanced-learn`.
- Data: `pandas`, `numpy`, `scipy`.
- Visualization: `matplotlib`, `seaborn`.

## Workflow khi cải tiến model

1. Đọc `docs/README.md`, `docs/risk-mitigation-plan.md`, `docs/experiment-protocol.md`, checklist liên quan và `CURRENT_STATUS.md`.
2. Tạo hoặc sửa script theo phạm vi hẹp, ưu tiên pattern đang dùng trong repo.
3. Không đưa metadata truy vết như `source_file`, `source_column`, `group_id`, `clip_count`, `clip_ratio`, `fruit_id` hoặc metadata thu mẫu vào `X` trừ khi đó là cấu hình chẩn đoán được ghi rõ.
4. Dùng group-level CV cho kết quả chính; hiện tại group tạm là `source_file + source_column`, sau này nếu có `fruit_id` thì dùng `fruit_id`.
5. Lưu artifact thí nghiệm vào `experiments/`.
6. Chạy kiểm tra phù hợp: cú pháp/compile, schema, group overlap, metric artifact.
7. Cập nhật `.ai-context/CURRENT_STATUS.md` nếu trạng thái dự án thay đổi.
8. Ghi nhật ký vào `.ai-context/journal/YYYY-MM-DD.md`.
9. Cập nhật checklist liên quan.

## Quy ước bắt buộc về journal và checklist khi khắc phục từng phần

Mỗi khi hoàn thành một phần cải tiến hoặc khắc phục rủi ro, nhiệm vụ chưa được xem là hoàn thành nếu chưa cập nhật cả journal và checklist liên quan. Journal là tư liệu phục vụ viết báo cáo đề án sau này, nên phải ghi lại quá trình làm, không chỉ ghi kết quả cuối.

Nhật ký cần ghi đủ:

- Đã làm hạng mục nào.
- Vì sao cần làm hạng mục đó.
- Đã sửa/tạo file nào.
- Cách thực hiện chính.
- Lệnh kiểm tra hoặc cách xác minh đã dùng.
- Kết quả đạt được.
- Vấn đề còn tồn đọng hoặc bước tiếp theo.

Checklist liên quan, ví dụ `docs/v3-implementation-checklist.md`, cũng phải được cập nhật để đánh dấu hạng mục đã xong, bổ sung hạng mục mới phát sinh, hoặc ghi rõ hạng mục còn mở.

Nếu có thay đổi trạng thái dự án quan trọng, cập nhật thêm `.ai-context/CURRENT_STATUS.md`. Mục tiêu là để sau vài tháng vẫn đọc lại được quá trình nghiên cứu và dùng làm tư liệu viết báo cáo đề án.
