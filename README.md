<p align="center">
  <img src="https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white">
  <img src="https://img.shields.io/badge/scikit--learn-1.3%2B-F7931E?logo=scikit-learn&logoColor=white">
  <img src="https://img.shields.io/badge/XGBoost-2.0%2B-red?logo=xgboost&logoColor=white">
  <img src="https://img.shields.io/badge/PyWavelets-1.4%2B-8B5CFM?logo=python&logoColor=white">
  <img src="https://img.shields.io/badge/build-passing-brightgreen">
  <img src="https://img.shields.io/badge/License-MIT-yellow">
</p>

<h1 align="center">🍈 Durian Ripeness Classification<br>
<span style="font-size:0.7em;">Phân Loại Độ Chín Sầu Riêng Bằng Âm Thanh Gõ</span></h1>

<p align="center">
  <b>Non-destructive ripeness classification via knocking sound & vibration signals</b><br>
  <i>Phương pháp không phá hủy — dùng tín hiệu âm thanh gõ và rung động để phân loại độ chín sầu riêng</i>
</p>

---

## 📌 About the Project — Giới Thiệu

**English:** This research develops a machine learning pipeline to classify durian ripeness into three categories — **Unripe (xanh)**, **Ripe (chín)**, and **Mid-ripe (vừa chín)** — by analyzing knocking sound and vibration signals. The system applies **Discrete Wavelet Transform (DWT)** for feature extraction and **XGBoost / Random Forest / SVM** for classification with **SMOTE** oversampling and **group-level cross-validation** to prevent data leakage.

**Tiếng Việt:** Nghiên cứu này xây dựng quy trình machine learning để phân loại độ chín sầu riêng thành ba nhóm — **Xanh**, **Chín** và **Vừa chín** — dựa trên tín hiệu âm thanh gõ và rung động. Hệ thống sử dụng **biến đổi Wavelet rời rạc (DWT)** để trích xuất đặc trưng và các thuật toán **XGBoost / Random Forest / SVM** để phân loại, kết hợp **SMOTE** cân bằng dữ liệu và **group-level cross-validation** chống rò rỉ dữ liệu.

| Label | Class | Độ chín |
|-------|-------|---------|
| 0 | 🟢 Unripe | Xanh |
| 1 | 🟡 Ripe | Chín |
| 2 | 🟠 Mid-ripe | Vừa chín |

---

## 🧬 Pipeline — Quy Trình Xử Lý

```
┌────────────┐    ┌───────────┐    ┌───────────────┐    ┌─────────────┐    ┌────────────┐
│ Raw Signal │───▶│ Windowing │───▶│ DWT db2       │───▶│ 69 Features │───▶│  XGBoost   │
│ CSV Files  │    │ 2048 pts  │    │ 3 levels      │    │ Statistical │    │  /RF /SVM  │
└────────────┘    └───────────┘    └───────────────┘    └─────────────┘    └────────────┘
```

| Stage — Bước | Description — Mô tả |
|-------------|---------------------|
| **Signal acquisition** — Thu tín hiệu | Accelerometer / microphone records knock vibrations → raw CSV |
| **Windowing** — Phân đoạn | Split long signals into 2048-sample windows with overlap |
| **Wavelet decomposition** — Biến đổi Wavelet | `pywt` DWT, Daubechies-2, 3 decomposition levels → cA3, cD3, cD2, cD1 |
| **Feature extraction** — Trích đặc trưng | 15 statistical features × 4 coefficients + 5 raw + 4 energy ratios = **69 features/window** |
| **Classification** — Phân loại | XGBoost / Random Forest / SVM + SMOTE → ripeness prediction |

---

## 📂 Directory Structure — Cấu Trúc Thư Mục

```
📦 NguyenBaoChau_DurianSoundAI
├── 📁 src/                         # Mã nguồn Python
│   ├── 📁 features/                # Trích xuất đặc trưng DWT (v1/v2/v3)
│   ├── 📁 models/                  # Huấn luyện mô hình (RF, XGBoost, SVM)
│   ├── 📁 inference/               # Dự đoán và demo live
│   ├── 📁 evaluation/              # Group CV, kiểm tra rò rỉ, metrics
│   └── 📁 utils/                   # Phân tích clipping, run history
├── 📁 data/
│   ├── 📁 raw/                     # Tín hiệu CSV thô (unripe/ripe/mid_ripe)
│   └── 📁 processed/               # Feature đã trích xuất
├── 📁 models/                      # Model .pkl đã huấn luyện
├── 📁 experiments/                 # Kết quả thí nghiệm (v1–v4)
├── 📁 configs/                     # Cấu hình YAML
├── 📁 tests/                       # Kiểm thử pytest
├── 📁 tools/                       # Dashboard web, tiện ích
├── 📁 reports/                     # Biểu đồ, luận văn
└── 📁 references/                  # Bài báo, slide
```

---

## 🚀 Getting Started — Bắt Đầu

### Installation — Cài đặt

```bash
pip install -r requirements.txt
```

**Dependencies — Thư viện:** `numpy` • `pandas` • `PyWavelets` • `scipy` • `scikit-learn` • `xgboost` • `imbalanced-learn` • `matplotlib` • `seaborn` • `joblib`

### Pipeline Commands — Các Lệnh Chạy

#### Current Pipeline (v3/v4) — Luồng Chính

| Step — Bước | Command — Lệnh |
|-------------|----------------|
| Extract 69 DWT features from all signal columns | `python src/features/extract_features_v3_all_columns.py` |
| Clipping quality ablation with group-level CV | `python src/utils/analyze_clipping_v3.py` |
| Signal normalization ablation with group-level CV| `python experiments/v4_signal_normalization_ablation/run_signal_normalization_ablation.py` |
| Train & compare models | `python src/models/train_model_advanced.py` |

#### Legacy Pipeline (v1/v2) — Tham Khảo

```bash
python src/features/extract_features_advanced.py
python src/models/train_model_advanced.py
python src/inference/predict_live_advanced.py
```

#### Testing & Tools — Kiểm Thử & Công Cụ

| Command — Lệnh | Purpose — Mục đích |
|----------------|-------------------|
| `pytest tests/` | Run all unit tests — Chạy kiểm thử |
| `python tools/local_demo_app.py --port 8765` | Launch web dashboard — Mở dashboard tại `http://127.0.0.1:8765` |

---

## 📊 Results — Kết Quả

### v2 — Model Comparison (Stratified 5-Fold CV)

| Model | Accuracy | F1-Macro |
|-------|----------|----------|
| Random Forest + SMOTE | 91.51% ± 2.62% | 88.58% ± 3.89% |
| SVM (RBF) + SMOTE | 67.85% ± 6.35% | 66.00% ± 5.43% |
| **🏆 XGBoost + SMOTE** | **93.30% ± 2.06%** | **90.46% ± 3.62%** |

### v4 — Group-Level CV (Current Evaluation Standard)

Current evaluation uses **group-level cross-validation** to prevent data leakage. See `experiments/v4_*/` for full ablation results.

> *Hiện tại, đánh giá chính dùng group-level CV để chống rò rỉ dữ liệu. Xem chi tiết trong `experiments/v4_*/`.*

---

## 🧪 Experiment History — Lịch Sử Thí Nghiệm

| Version | Focus — Trọng tâm |
|---------|-------------------|
| **v1** | Baseline: RF, 6 features, 1-level DWT, hold-out 80/20 |
| **v2** | Advanced: XGBoost vs RF vs SVM, 69 features, 5-fold CV, SMOTE |
| **v4 (Quality)** | Clipping ablation: group CV, clipped vs raw signal comparison |
| **v4 (Norm)** | Normalization ablation: DC removal, RMS/Peak norm, feature subset |

Detailed changelog — Nhật ký chi tiết: [`experiments/CHANGELOG.md`](experiments/CHANGELOG.md)

---

## 🛠️ Development Options — Tùy Chọn Phát Triển

```bash
# Quick smoke test
python src/models/train_model_advanced.py --smoke-test --smoke-groups-per-label 6

# Full training with RF + XGBoost
python src/models/train_model_advanced.py --models rf,xgb --run-mode full

# GPU-accelerated XGBoost
python src/models/train_model_advanced.py --models xgb --xgb-device cuda
```

---

## 📄 Documentation — Tài Liệu

| File | Description — Mô tả |
|------|---------------------|
| [`PROJECT.md`](PROJECT.md) | 📄 Full project documentation (Vietnamese) — Tài liệu đầy đủ bằng tiếng Việt |
| [`experiments/CHANGELOG.md`](experiments/CHANGELOG.md) | 📋 Experiment version history — Lịch sử phiên bản thí nghiệm |

---

## 👤 Author — Tác Giả

**Nguyễn Bảo Châu** — Thu Dau Mot University (TDMU)

---

## 📚 References — Tài Liệu Tham Khảo

- *Artificial Intelligence-Based Non-Invasive Durian Classification Using Knocking Sounds and Vibration Signals*
- *Durian Ripeness Classification from the Knocking Sounds Using Convolutional Neural Network*
- *Durian Ripeness Prediction Through Knocking Sound*
- *Bài đăng tạp chí TDMU*

---

## 📜 License — Giấy Phép

Academic research project — Đề tài nghiên cứu học thuật.
