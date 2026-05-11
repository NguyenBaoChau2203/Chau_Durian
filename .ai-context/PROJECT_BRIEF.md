# 🤖 AI Context — Tóm tắt dự án

> **File này dành cho AI đọc.** Nếu bạn là AI assistant, hãy đọc file này trước tiên để hiểu dự án.

## Dự án là gì?
**Phân loại độ chín sầu riêng bằng Machine Learning** — sử dụng tín hiệu âm thanh gõ vỏ sầu riêng.

## Ba lớp phân loại
- **Xanh (Unripe)** = Label 0
- **Chín (Ripe)** = Label 1  
- **Vừa chín (Mid-ripe)** = Label 2

## Pipeline kỹ thuật
```
Raw CSV (âm thanh gõ) → Windowing (2048 samples) → DWT db2 3-level → 69 features → XGBoost → Prediction
```

## Mô hình hiện tại: v3/v4 — Hardened Pipeline (XGBoost/RF)
- **Status**: Pipeline đã được cứng hóa (hardened) chống data leakage và metadata contamination.
- **Evaluation**: 
  - Group-aware 5-Fold Cross-Validation (trên tập Train).
  - 20% Held-out Test Set (độc lập hoàn toàn theo group).
- **Hardening Features**:
  - Whitelist đặc trưng âm học (`Raw_`, `L1_`, `L2_`, `L3_`).
  - Fail-fast validation cho `NaN` và `Inf`.
  - Chuẩn hóa nhãn `label` đồng bộ với CSV v3.
- **Features**: 69 đặc trưng wavelet nâng cao.
- **SMOTE**: Áp dụng nội bộ trong pipeline (chỉ tập Train).

## Cấu trúc thư mục quan trọng
- `data/Raw/[Xanh|Chin|Vua]/` — CSV gốc (tín hiệu âm thanh)
- `data/Processed/` — CSV đã trích xuất features
- `data/Models/` — Model .pkl đã huấn luyện
- `DataAnalyzer/scripts/feature_extraction/` — Code trích xuất đặc trưng
- `DataAnalyzer/scripts/training/` — Code huấn luyện
- `DataAnalyzer/scripts/prediction/` — Code demo dự đoán
- `DataAnalyzer/ModelHistory/` — Lịch sử các phiên bản model

## Files chính cho AI tham khảo thêm
- `PROJECT.md` — Mô tả chi tiết toàn bộ dự án
- `.ai-context/CURRENT_STATUS.md` — Đang làm gì, ở đâu
- `.ai-context/CONVENTIONS.md` — Quy ước coding
- `.ai-context/journal/` — Nhật ký hàng ngày
- `DataAnalyzer/ModelHistory/CHANGELOG.md` — Lịch sử cải tiến mô hình
