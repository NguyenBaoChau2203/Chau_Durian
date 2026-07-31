# 📋 CHANGELOG — Nhật ký cải tiến mô hình phân loại sầu riêng

> Tài liệu này ghi lại toàn bộ quá trình phát triển mô hình ML,
> từ phiên bản cơ bản đầu tiên đến các lần nâng cấp.

---

## [v4] — 2026-05-04 — Signal normalization ablation

### 🎯 Mục tiêu
Kiểm tra rủi ro mô hình học nhầm âm lượng, lực gõ, gain hoặc biên độ tuyệt đối thay vì độ chín sầu riêng.

### ✅ Thay đổi chính

- Tạo experiment mới: `experiments/v4_signal_normalization_ablation/`.
- Dùng `data/processed/durian_features_v3_all_columns.csv` làm feature gốc và tái trích feature từ raw signal cho các cấu hình normalization.
- Đánh giá chính bằng group-level 5-fold CV theo `group_id = source_file + source_column`.
- Không đưa metadata như `source_file`, `source_column`, `group_id`, `clip_count`, `clip_ratio` vào `X`.
- Model ablation: Random Forest balanced, 100 trees.

### 📊 Kết quả group-level CV

| Cấu hình | Features | F1-Macro | Accuracy |
|---------|---------:|---------:|---------:|
| Feature gốc đầy đủ | 69 | 0.8409 | 0.8412 |
| Remove DC | 69 | 0.8401 | 0.8404 |
| RMS normalization | 69 | 0.8054 | 0.8035 |
| Peak normalization | 69 | 0.7979 | 0.7959 |
| Bỏ feature phụ thuộc thang đo | 23 | 0.7796 | 0.7774 |

### ⚠️ Kết luận tạm thời

- Remove DC gần như không làm đổi kết quả.
- RMS/peak normalization và bỏ feature phụ thuộc thang đo làm giảm F1-macro.
- Kết quả này là cảnh báo rằng mô hình có thể đang dựa đáng kể vào biên độ/năng lượng/gain/lực gõ.
- Chưa dùng làm kết luận cuối cùng nếu chưa có test set độc lập theo trái, phiên thu hoặc điều kiện thu.

---

## [v2] — 2026-04-21 — XGBoost + SMOTE + Multi-level DWT

### 🎯 Mục tiêu
Nâng cao độ tin cậy và chính xác của mô hình, áp dụng các kỹ thuật ML tiên tiến 
để kết quả đủ thuyết phục cho bài nghiên cứu khoa học.

### ✅ Thay đổi chính

#### Feature Engineering
- **Multi-level DWT**: Mở rộng từ 1 level → 3 levels (cA3, cD3, cD2, cD1)
- **Trích xuất từ cả cA và cD**: Trước chỉ trích từ cA (Approximation), nay trích cả Detail coefficients
- **15 features/coefficient**: Entropy, Mean, Variance, StdDev, Max, Min, Median, Energy, RMS, PeakToPeak, ZCR, Skewness, Kurtosis, MAD, IQR
- **5 features từ Raw signal**: Raw_Energy, Raw_RMS, Raw_ZCR, Raw_Skewness, Raw_Kurtosis
- **4 Energy Ratio features**: Tỷ lệ năng lượng giữa các level DWT
- **Tổng**: 6 features → **69 features** (tăng 11.5x)

#### Model Training
- **So sánh 3 thuật toán**: Random Forest, SVM (RBF), XGBoost
- **SMOTE**: Tạo mẫu tổng hợp để cân bằng dữ liệu (Xanh 480 vs Chín 96 vs Vừa 96)
- **StandardScaler**: Chuẩn hóa features (quan trọng cho SVM)
- **Pipeline**: Wrap Scaler + SMOTE + Classifier trong pipeline tránh data leakage
- **Stratified 5-Fold CV**: Thay thế simple train/test split

#### Code Architecture
- Tách riêng `extract_features_advanced.py` và `train_model_advanced.py` (không ghi đè bản gốc)
- Thêm `predict_live_advanced.py` với `predict_proba()` hiển thị xác suất
- Lưu metadata JSON tự động

### 📊 Kết quả

| Model | Accuracy (CV) | F1-Macro (CV) |
|-------|---------------|---------------|
| Random Forest + SMOTE | 91.51% ± 2.62% | 88.58% ± 3.89% |
| SVM (RBF) + SMOTE | 67.85% ± 6.35% | 66.00% ± 5.43% |
| **XGBoost + SMOTE** | **93.30% ± 2.06%** | **90.46% ± 3.62%** |

### 📈 So sánh với v1
| Metric | v1 (Baseline) | v2 (Advanced) | Thay đổi |
|--------|--------------|--------------|----------|
| Features | 6 | 69 | +63 features |
| DWT Levels | 1 | 3 | +2 levels |
| Thuật toán | RF (100 trees) | XGBoost (500 trees) | Upgraded |
| Accuracy | ~91% (hold-out) | 93.30% (5-fold CV) | +~2.3% |
| F1-Macro | N/A | 90.46% | New metric |
| Data Balancing | None | SMOTE | Added |
| Evaluation | Hold-out 80/20 | Stratified 5-Fold CV | More robust |

### ⚠️ Lưu ý
- Confusion matrix trên full data (100%) là để minh họa, không phải kết quả đánh giá
- Kết quả CV mới là metric đáng tin cậy
- SVM không phù hợp cho bài toán này (67.85%)

---

## [v1] — 2026-04-20 — Baseline Random Forest

### 🎯 Mục tiêu 
Xây dựng mô hình phân loại sầu riêng đầu tiên từ dữ liệu âm thanh gõ.

### ✅ Thay đổi chính
- Pipeline: CSV → DWT (db2, Level-1) → 6 features (Entropy, Mean, Var, Std, Max, Min)
- Random Forest với 100 cây, không tuning
- Train/Test split 80/20, random_state=42
- Windowing: 2048 samples/window

### 📊 Kết quả
- **Accuracy (hold-out)**: ~91%
- **Confusion Matrix**: 
  - Xanh: 94/100 đúng (6 lẫn sang Chín)
  - Chín: 9/13 đúng (4 lẫn sang Xanh)
  - Vừa: 20/22 đúng (2 lẫn sang Xanh)

### ⚠️ Hạn chế
- Chỉ 6 features, 1 level DWT, 1 thuật toán
- Không xử lý data imbalance
- Đánh giá bằng hold-out → kết quả có thể không ổn định
- Thiếu F1-Score, Precision, Recall

---

## 📝 Ghi chú cho lần cải tiến tiếp theo (v3)

### Hướng cải tiến tiềm năng:
1. **Feature Selection**: Dùng RFE hoặc SHAP để loại bỏ features không quan trọng (giảm từ 69 xuống ~20-30)
2. **Hyperparameter Tuning**: GridSearchCV hoặc Optuna để tối ưu XGBoost params
3. **Thêm dữ liệu**: Thu thập thêm mẫu Chín và Vừa để giảm imbalance tự nhiên
4. **Deep Learning**: Thử CNN 1D trực tiếp trên tín hiệu raw
5. **Ensemble Methods**: Stacking hoặc Voting classifier kết hợp RF + XGBoost
6. **MFCC Features**: Bổ sung Mel-frequency cepstral coefficients
