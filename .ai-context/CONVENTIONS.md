# Quy ước dự án

## Đường dẫn chuẩn

Đường dẫn phải khớp đúng chữ hoa/thường để chạy trên Linux/CI.

| Đường dẫn | Nội dung |
|---|---|
| `data/raw/[unripe|ripe|mid_ripe]/` | CSV tín hiệu thô; không sửa trực tiếp. |
| `data/Processed/` | Inventory và feature CSV được Git theo dõi với chữ `P` hoa. |
| `data/metadata/` | Metadata có kiểm chứng; các template rỗng không phải dữ liệu thu nhận. |
| `src/features/` | Trích xuất đặc trưng; pipeline chính là `extract_features_v3_all_columns.py`. |
| `src/models/` | Huấn luyện; pipeline báo cáo hiện tại là `train_model_advanced.py`. |
| `src/inference/` | Demo dự đoán; không phải đánh giá độc lập. |
| `experiments/` | Artifact và lịch sử thí nghiệm. |
| `models/` | Model được promote và metadata đi kèm. |
| `.ai-context/` | Trạng thái, quy tắc và nhật ký nghiên cứu. |

Không dùng các đường dẫn cũ `DataAnalyzer/`, `data/Models/`, `ModelHistory/` hoặc `Document/`.

## Nhãn và group

```python
LABEL_NAMES = {0: "Xanh", 1: "Chin", 2: "Vua"}
```

- Group hiện tại là `source_file + source_column` vì chưa có `fruit_id` được kiểm chứng.
- Group này đại diện cho một tín hiệu/cột nguồn, không đại diện cho trái, file, thiết bị, phiên, người gõ hoặc địa điểm.
- Không đưa `label`, `source_file`, `source_column`, `group_id`, `fruit_id`, `recording_id`, chỉ số window hoặc chỉ số clipping vào `X`.

## Thí nghiệm và artifact

- Chọn model/hyperparameter/seed bằng group-aware CV trên tập train; không xếp hạng bằng holdout đã xem nhiều lần.
- Mọi scaler, selector, sampler và SMOTE phải được fit bên trong từng fold.
- Không cho phép fallback sang window-level split đối với run dùng để báo cáo.
- Run report-grade phải lưu bundle bất biến: resolved config, seed, dependency versions, dataset checksum, feature schema, fold/split assignments, metrics, predictions cần thiết, model checksum và notes.
- Chỉ promote một bundle sang `models/` bằng bước có chủ đích; run history không được chỉ trỏ tới file model dùng chung có thể bị ghi đè.
- Phân biệt metric window-level với quyết định majority-vote ở signal/group level.

## Workflow

1. Đọc `AGENTS.md`, `.ai-context/EXPERIMENT_RULES.md` và trạng thái liên quan.
2. Giữ phạm vi thay đổi hẹp và không ghi đè script legacy nếu chưa có lý do rõ ràng.
3. Chạy kiểm tra schema, group overlap, feature parity, metric artifact và test phù hợp.
4. Cập nhật `.ai-context/CURRENT_STATUS.md` và journal khi trạng thái nghiên cứu thực sự thay đổi.
5. Tách rõ kết quả đã chạy khỏi đề xuất hoặc future work chưa chạy.
