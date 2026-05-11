# 🍈 Nghiên cứu phân loại độ chín sầu riêng bằng Machine Learning

## 1. Thông tin chung

| Mục | Chi tiết |
|-----|---------|
| **Đề tài** | Phân loại độ chín sầu riêng dựa trên tín hiệu âm thanh gõ sử dụng Machine Learning |
| **Phương pháp** | Thu âm thanh gõ vỏ sầu riêng → Biến đổi Wavelet (DWT) → Trích xuất đặc trưng → Huấn luyện mô hình ML |
| **Trạng thái** | Đang cải tiến — luồng chính hiện là v3/v4 với feature all-columns, group-level CV và các ablation tín hiệu |
| **Tác giả** | Nguyễn Bảo Châu |
| **Trường** | TDMU (Thủ Dầu Một University) |

---

## 2. Mô tả nghiên cứu

### 2.1 Bài toán
Phân loại **không phá hủy** (non-destructive) độ chín sầu riêng thành 3 nhóm:
- **Xanh (Unripe)** — Label 0
- **Chín (Ripe)** — Label 1
- **Vừa chín (Mid-ripe)** — Label 2

### 2.2 Phương pháp thu thập dữ liệu
- **Thiết bị**: Cảm biến gia tốc / microphone ghi lại tín hiệu rung khi gõ vào vỏ sầu riêng
- **Dạng dữ liệu**: File CSV thô trong `data/raw/[unripe|ripe|mid_ripe]/`; pipeline v3 đọc toàn bộ cột tín hiệu hợp lệ thay vì chỉ cột đầu tiên
- **Tần số lấy mẫu**: Thu liên tục, mỗi file chứa hàng trăm nghìn đến hàng triệu mẫu

### 2.3 Pipeline xử lý

```
┌─────────────┐    ┌──────────────┐    ┌───────────────────┐    ┌──────────────┐    ┌──────────────┐
│  Raw Audio   │───▶│  Windowing   │───▶│  DWT (Wavelet)    │───▶│  Feature     │───▶│  ML Model    │
│  CSV Files   │    │  (2048 pts)  │    │  db2, 3 levels    │    │  Extraction  │    │  XGBoost     │
└─────────────┘    └──────────────┘    └───────────────────┘    │  69 features │    │  Prediction  │
                                                                 └──────────────┘    └──────────────┘
```

1. **Đọc raw CSV** từ `data/raw/[unripe|ripe|mid_ripe]/`
2. **Windowing**: Chia tín hiệu dài thành các cửa sổ 2048 samples
3. **DWT (Discrete Wavelet Transform)**: Biến đổi wavelet bằng `db2` (Daubechies-2)
   - v1: 1 level → cA, cD
   - v2: 3 levels → cA3, cD3, cD2, cD1
4. **Trích xuất đặc trưng**: Từ mỗi hệ số wavelet → tính các đặc trưng thống kê
   - v1: 6 features (Entropy, Mean, Variance, StdDev, Max, Min)
   - v2/v3: 69 features (15 features/coefficient × 4 coefficients + 5 raw + 4 energy ratios); v3 bổ sung metadata truy vết như `source_file`, `source_column`, `group_id`, `clip_ratio`
5. **Huấn luyện mô hình**: 
   - v1: Random Forest (100 trees), hold-out 80/20
   - v2: XGBoost (500 trees) + SMOTE + Stratified 5-Fold CV, dùng làm mốc kế thừa
   - v3/v4: đánh giá chính bằng group-level CV theo `group_id`; metadata không được đưa vào `X`

---

## 3. Cấu trúc thư mục

```
D:\NguyenBaoChau_DurianSoundAI\
├── README.md                           ← Hướng dẫn chung
├── PROJECT.md                          ← 📄 File này — mô tả chi tiết dự án
├── requirements.txt                    ← Danh sách thư viện cần thiết
├── .gitignore                          ← Các file không đưa lên Git
│
├── .ai-context/                        ← 🤖 Hệ thống context cho AI
│   ├── PROJECT_BRIEF.md
│   ├── CURRENT_STATUS.md
│   ├── CONVENTIONS.md
│   └── journal/                        ← Nhật ký phát triển
│
├── data/                               ← 📊 Toàn bộ dữ liệu
│   ├── raw/                            ← Dữ liệu thô (CSV âm thanh)
│   │   ├── ripe/                       ← 4 files (chín)
│   │   ├── mid_ripe/                   ← 5 files (vừa chín)
│   │   └── unripe/                     ← 9 files (xanh)
│   ├── processed/                      ← Dữ liệu đã trích xuất features
│   │   ├── durian_features_v3_all_columns.csv  ← Feature file chính v3/v4
│   │   ├── durian_features_advanced.csv        ← Feature file kế thừa/v2
│   │   └── durian_features_windowed.csv        ← Feature file kế thừa/v1
│   └── external/                       ← Dữ liệu từ nguồn khác (Matlab cũ)
│       ├── matlab_scripts/
│       └── matlab_data/
│
├── src/                                ← 🐍 Mã nguồn Python (Python source)
│   ├── features/                       ← Trích xuất đặc trưng (DWT, Entropy...)
│   ├── models/                         ← Huấn luyện mô hình (RF, XGBoost...)
│   ├── inference/                      ← Dự đoán và Demo live
│   └── utils/                          ← Các công cụ hỗ trợ
│
├── models/                             ← 🧠 File model đã huấn luyện (.pkl)
│   ├── best_durian_model_advanced.pkl  ← v2 XGBoost (tốt nhất)
│   ├── rf_durian_model.pkl             ← v1 Random Forest
│   └── training_metadata.json          ← Thông số huấn luyện
│
├── experiments/                        ← 🧪 Lịch sử các phiên bản thử nghiệm
│   ├── v1_baseline_rf/
│   ├── v2_advanced_xgboost/             ← Kế thừa/v2
│   ├── v4_signal_quality_ablation/      ← Clipping/quality ablation
│   └── v4_signal_normalization_ablation/ ← Normalization ablation
│
├── reports/                            ← 📈 Kết quả và Tài liệu báo cáo
│   ├── figures/                        ← Biểu đồ kết quả (Confusion Matrix...)
│   └── thesis/                         ← Các file Đề án tốt nghiệp (.docx)
│
├── references/                         ← 📚 Tài liệu tham khảo
│   ├── papers/                         ← Bài báo khoa học (.pdf)
│   └── presentations/                  ← Slide báo cáo (.pptx)
│
├── notebooks/                          ← 📓 Jupyter Notebooks (nếu có)
└── archive/                            ← 📦 Lưu trữ file cũ/không dùng
```

---

## 4. Kết quả đạt được

Các bảng v1/v2 dưới đây là mốc kế thừa. Kết luận hiện tại nên dựa trên feature file v3 và các experiment v4 dùng group-level CV trong `experiments/`.

### So sánh 2 phiên bản mô hình kế thừa

| Metric | v1 (Baseline RF) | v2 (XGBoost + SMOTE) | Cải thiện |
|--------|------------------|----------------------|-----------|
| **Thuật toán** | Random Forest (100 trees) | XGBoost (500 trees) | Upgraded |
| **Số features** | 6 | 69 | +63 (+1050%) |
| **DWT Levels** | 1 | 3 | +2 levels |
| **Accuracy** | ~91% (hold-out) | 93.30% ± 2.06% (5-fold CV) | +~2.3% |
| **F1-Macro** | N/A | 90.46% ± 3.62% | New metric |
| **Cân bằng dữ liệu** | Không | SMOTE | Added |
| **Đánh giá** | Hold-out 80/20 | Stratified 5-Fold CV | More robust |

### Kết quả so sánh 3 thuật toán (v2)

| Model | Accuracy (CV) | F1-Macro (CV) |
|-------|---------------|---------------|
| Random Forest + SMOTE | 91.51% ± 2.62% | 88.58% ± 3.89% |
| SVM (RBF) + SMOTE | 67.85% ± 6.35% | 66.00% ± 5.43% |
| **XGBoost + SMOTE** | **93.30% ± 2.06%** | **90.46% ± 3.62%** |

---

## 5. Dữ liệu hiện có

### Phân bố file CSV gốc

| Loại | Thư mục | Số files | Tổng dung lượng (ước lượng) |
|------|---------|----------|----------------------------|
| Xanh (Unripe) | `data/raw/unripe/` | 9 files | ~325 MB |
| Chín (Ripe) | `data/raw/ripe/` | 4 files | ~303 MB |
| Vừa (Mid-ripe) | `data/raw/mid_ripe/` | 5 files | ~265 MB |

### Phân bố mẫu sau windowing (v2)

| Label | Số windows (trước SMOTE) | Sau SMOTE |
|-------|--------------------------|-----------|
| Xanh | 480 | 480 |
| Chín | 96 | 480 |
| Vừa | 96 | 480 |

---

## 6. Dependencies

```
numpy
pandas
PyWavelets   # Biến đổi wavelet
scipy         # Shannon entropy, thống kê
scikit-learn  # ML models, metrics, pipeline
xgboost       # XGBoost classifier
imbalanced-learn  # SMOTE
matplotlib    # Visualization
seaborn       # Heatmaps
joblib        # Model serialization
```

---

## 7. Cách chạy

### Luồng chính v3/v4
Chạy từ thư mục gốc `D:\NguyenBaoChau_DurianSoundAI`. Feature file chính được tạo tại `data/processed/durian_features_v3_all_columns.csv`.

```bash
python src/features/extract_features_v3_all_columns.py
python src/utils/analyze_clipping_v3.py
python experiments/v4_signal_normalization_ablation/run_signal_normalization_ablation.py
```

### Pipeline kế thừa/v2
Các script dưới đây chỉ dùng để tham khảo lịch sử hoặc đối chiếu, không phải luồng mặc định và không phải kết quả kết luận chính:

```bash
python src/features/extract_features_advanced.py
python src/models/train_model_advanced.py
python src/inference/predict_live_advanced.py
```

---

## 8. Hướng phát triển tiếp theo

1. **Metadata theo trái/source** — bổ sung `fruit_id` để group-level CV gần hơn với kiểm thử độc lập thật sự
2. **So sánh leakage** — đối chiếu window-level CV với group-level CV để lượng hóa mức chênh lệch
3. **Feature Selection / SHAP** — giảm từ 69 xuống nhóm feature ổn định hơn
4. **Hyperparameter Tuning** — GridSearchCV hoặc Optuna trên protocol v3/v4
5. **Thêm dữ liệu** — thu thập thêm mẫu Chín và Vừa

---

## 9. Tài liệu tham khảo chính

- `Document/Artificial_Intelligence-Based_Non-Invasive_Durian_Classification_Uses_Knocking_Sounds_and_Vibration_Signals.pdf`
- `Document/Durian_Ripeness_Classification_from_the_Knocking_Sounds_Using_Convolutional_Neural_Network.pdf`
- `Document/Durian ripeness prediction through knocking sound.pdf`
- `Document/bài đăng tdmu_tapchi.pdf` — Bài đăng tạp chí TDMU
