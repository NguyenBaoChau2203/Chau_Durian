# 📊 Model History — Lịch sử phát triển mô hình phân loại sầu riêng

## Mục đích
Thư mục này lưu trữ **toàn bộ lịch sử các lần chạy mô hình và cải tiến** để:
- Đối chiếu kết quả từ phiên bản cũ → mới
- Truy vết quyết định thiết kế (design decisions)
- Cung cấp dữ liệu cho phần "Kết quả và Thảo luận" trong bài nghiên cứu

## 📁 Cấu trúc thư mục

```
ModelHistory/
├── README.md                     ← File này
├── CHANGELOG.md                  ← Nhật ký thay đổi chi tiết
├── v1_baseline_rf/               ← Phiên bản 1: Random Forest gốc
│   ├── snapshot.json             ← Metadata: cấu hình, kết quả, hạn chế
│   └── confusion_matrix_results.png
├── v2_advanced_xgboost/          ← Phiên bản 2: XGBoost + SMOTE nâng cao
│   ├── snapshot.json             ← Metadata: cấu hình, kết quả, cải tiến
│   ├── confusion_matrix_advanced.png
│   ├── model_comparison.png
│   ├── feature_importance.png
│   └── training_metadata.json
└── v3_xxx/                       ← (Tương lai) Phiên bản tiếp theo
    └── snapshot.json
```

## 🔖 Tóm tắt các phiên bản

| Version | Ngày | Thuật toán | Features | Accuracy (CV) | F1-Macro (CV) |
|---------|------|-----------|----------|---------------|---------------|
| **v1** | 2026-04-20 | Random Forest (100 trees) | 6 | ~91% (hold-out) | N/A |
| **v2** | 2026-04-21 | XGBoost + SMOTE (500 trees) | 69 | 93.30% ± 2.06% | 90.46% ± 3.62% |

## 📝 Quy ước thêm phiên bản mới

Khi bạn tiến hành cải tiến mô hình lần tiếp theo:

1. Tạo thư mục mới: `v3_ten_mo_ta/`
2. Copy file `snapshot.json` từ phiên bản trước, cập nhật nội dung
3. Copy các biểu đồ kết quả vào thư mục
4. Cập nhật file `CHANGELOG.md`

### Template cho snapshot.json:
```json
{
  "version": "v3",
  "name": "Mô tả ngắn",
  "date": "YYYY-MM-DD",
  "description": "Mô tả thay đổi chính",
  "feature_engineering": { ... },
  "model": { ... },
  "dataset": { ... },
  "results": { ... },
  "improvements_over_previous": [ ... ],
  "scripts": { ... },
  "artifacts": [ ... ]
}
```

## Training Profile Run History

New training runs from `src/models/train_model_advanced.py` are grouped by
`train_profile` under `experiments/run_history/<train_profile>/<run_id>/`.
The four valid profiles are:

| train_profile | run_mode | xgb_device | speed_mode | device_mode | Use |
|---|---|---|---|---|---|
| `quick_cpu` | `quick` | `cpu` | `quick` | `cpu` | Fast exploratory CPU training |
| `quick_gpu` | `quick` | `cuda` | `quick` | `gpu` | Fast exploratory GPU/CUDA training |
| `full_cpu` | `full` | `cpu` | `full` | `cpu` | Full/report-candidate CPU training |
| `full_gpu` | `full` | `cuda` | `full` | `gpu` | Full/report-candidate GPU/CUDA training |

Example invocations:

```powershell
python src/models/train_model_advanced.py --train-profile quick_cpu
python src/models/train_model_advanced.py --train-profile quick_gpu
python src/models/train_model_advanced.py --train-profile full_cpu
python src/models/train_model_advanced.py --train-profile full_gpu
```

`smoke` remains a separate plumbing mode and is not a training profile. Smoke
runs should omit `--train-profile` and continue to write under
`experiments/run_history/smoke/<run_id>/`.
