# 🍈 Non-Destructive Durian Ripeness Classification via Acoustic Knocking & Vibration Signals
## 🔬 Phân Loại Độ Chín Sầu Riêng Bằng Âm Thanh Gõ — Phương Pháp Không Phá Hủy Sử Dụng Machine Learning

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white">
  <img src="https://img.shields.io/badge/scikit--learn-1.3%2B-F7931E?style=for-the-badge&logo=scikit-learn&logoColor=white">
  <img src="https://img.shields.io/badge/XGBoost-2.0%2B-red?style=for-the-badge&logo=xgboost&logoColor=white">
  <img src="https://img.shields.io/badge/PyWavelets-1.4%2B-8B5CFM?style=for-the-badge&logo=python&logoColor=white">
  <img src="https://img.shields.io/badge/build-passing-brightgreen?style=for-the-badge">
  <img src="https://img.shields.io/badge/Academic-Research-blue?style=for-the-badge">
  <img src="https://img.shields.io/badge/License-MIT-yellow?style=for-the-badge">
</p>

---

## 📖 Abstract / Tóm tắt đề tài

### English
Determining the ripeness of durian (*Durio zibethinus*) has traditionally relied on destructive techniques (e.g., cutting, pressing, or plug sampling) or highly subjective manual inspection by experienced sorters. This research presents a **rigorous, non-destructive machine learning pipeline** that classifies durian ripeness into three distinct developmental stages: **Unripe (Xanh)**, **Ripe (Chín)**, and **Mid-ripe (Vừa chín)** using transient acoustic knocking and vibration signals.

By utilizing **Discrete Wavelet Transform (DWT)** for joint time-frequency localized feature extraction, combined with a **leakage-aware Group-Level Cross-Validation (StratifiedGroupKFold)** evaluation protocol and a **SMOTE-balanced ensemble framework**, our model achieves high diagnostic accuracy on unseen fruits. This repository serves as a production-grade and scientifically sound implementation of this pipeline, complete with ablation studies on signal quality, normalization dependencies, and an interactive diagnostic dashboard.

### Tiếng Việt
Xác định độ chín sầu riêng theo phương pháp truyền thống thường dựa trên các kỹ thuật phá hủy cơ học (như cắt vỏ, bấm thử) hoặc đánh giá thủ công mang tính cảm quan từ những người thợ lành nghề. Nghiên cứu này đề xuất một **quy trình Machine Learning hoàn chỉnh và không phá hủy (non-destructive)** để phân loại độ chín sầu riêng thành ba nhóm: **Xanh**, **Chín**, và **Vừa chín** dựa trên phân tích tín hiệu âm thanh gõ và rung động tức thời.

Bằng việc kết hợp **Biến đổi Wavelet rời rạc (DWT)** để trích xuất đặc trưng định vị thời gian-tần số, giao thức đánh giá **Group-Level Cross-Validation (StratifiedGroupKFold)** chống rò rỉ dữ liệu (data leakage) giữa các quả sầu riêng, và mô hình **XGBoost/Random Forest tích hợp SMOTE**, hệ thống đạt độ chính xác phân loại cao đối với các trái sầu riêng hoàn toàn chưa từng thấy trong tập huấn luyện. Đây là kho lưu trữ mã nguồn chuẩn học thuật và ứng dụng thực tiễn của đề tài, đi kèm các phân tích thực nghiệm loại trừ (ablation studies) và giao diện dashboard trực quan.

---

## 🇻🇳 Xem tài liệu bằng Tiếng Việt
> [!NOTE]
> Bảng tiếng Việt đầy đủ và chi tiết đã được tích hợp sẵn ở cuối tài liệu này. Bạn có thể nhấp vào nút dưới đây hoặc cuộn xuống để đọc bản dịch chuyên ngành.
>
> *The comprehensive Vietnamese documentation is fully integrated in a collapsible section at the bottom of this page. You can jump directly to it using the link below.*
> 
> 👉 **[Chuyển đến phần tài liệu Tiếng Việt](#-tài-liệu-tiếng-việt-bản-đầy-đủ)**

---

## 🧬 Scientific & Technical Highlights

This project addresses key scientific challenges in acoustic-based agricultural inspection:

1. **Transient Wavelet Analysis**: Acoustic knocking signals are highly transient (short-lived impulse signals). While classical Fast Fourier Transform (FFT) reveals overall spectral density, it discards temporal progression. We apply **DWT with Daubechies-2 (`db2`) wavelets** at **3 decomposition levels**, yielding approximation ($cA_3$) and detail coefficients ($cD_3, cD_2, cD_1$) that optimally isolate high-frequency resonance shifts and low-frequency dampening as the durian flesh softens.
2. **Feature Engineering (69 Features)**: For each sliding window of 2048 samples, we compute 15 robust statistics (including Shannon Entropy, MAD, and IQR) across the DWT coefficients, supplemented by raw time-domain features and **Energy Ratio metrics** across sub-bands to trace spectral energy migration.
3. **Leakage-Aware Validation Protocol**: In signal-windowing pipelines, splitting overlapping windows from the same recording session randomly between train/test partitions creates a severe *data leakage* issue, resulting in falsely inflated accuracies. We solve this by enforcing **StratifiedGroupKFold**, grouping windows by `group_id` (derived from the distinct recording channel and fruit/source file). This guarantees the model is evaluated on *completely unseen fruits*, verifying true generalization.
4. **Scale-Invariant & Volume Ablation Studies**: To ensure the model is genuinely learning the physical changes of ripeness (e.g., changes in acoustic impedance due to air cavities between the pulp and shell) rather than superficial variables like knocking force or microphone gain, we perform thorough **signal normalization ablation studies** (comparing RMS, peak, and DC removal vs. raw scaling).

---

## 📊 Pipeline Architecture

```mermaid
flowchart TD
    A[Raw Knock Signal: CSV Files] --> B[Quality & Clipping Inspection]
    B --> C[Windowing: 2048 samples with overlap]
    C --> D[Multi-level DWT Decomposition: db2, 3 Levels]
    D --> E[Sub-band Coefficients: cA3, cD3, cD2, cD1]
    E --> F[Feature Extraction: 69 Acoustic/Vibration Features]
    F --> G[Group-aware Holdout Train/Test Split]
    G --> H1[Train Partition: 80% groups]
    G --> H2[Test Partition: 20% unseen groups]
    H1 --> I[StratifiedGroupKFold 5-Fold CV Pipeline]
    I --> J1[StandardScaler Normalization]
    I --> J2[SMOTE Over-sampling]
    I --> J3[Ensemble Classifiers: XGBoost / RF / SVM]
    J3 --> K[Model Comparison & Validation metrics]
    K --> L[Save Best Model: XGBoost + SMOTE]
    L --> M[Generalization Evaluation on Holdout Partition]
```

---

## 📂 Repository Structure

The codebase follows the industry-standard cookiecutter-data-science template, modified for academic rigor:

```
 NguyenBaoChau_DurianSoundAI
 ├── 📁 .ai-context/                # AI system context, journals & briefs
 ├── 📁 configs/                    # Model configuration YAML files
 ├── 📁 data/                       # Experimental Data Repository
 │   ├── 📁 raw/                    # Raw knocking signals (Unripe, Ripe, Mid-ripe CSVs)
 │   └── 📁 processed/              # Extracted feature sets (durian_features_v3_all_columns.csv)
 ├── 📁 docs/                       # Project documentations
 ├── 📁 experiments/                # Chronological Ablation Studies & Trials (v1 to v4)
 │   ├── 📁 v1_baseline_rf/         # Level-1 DWT, Random Forest holdout
 │   ├── 📁 v2_advanced_xgboost/    # Level-3 DWT, 69 features, SMOTE, XGBoost 5-fold CV
 │   ├── 📁 v4_signal_quality_ablation/ # Signal clipping analysis with Group CV
 │   └── 📁 v4_signal_normalization_ablation/ # RMS/Peak scaling impact on generalizability
 ├── 📁 models/                     # Saved trained models (.pkl) & metadata
 ├── 📁 references/                 # Academic references, journal papers & slides
 ├── 📁 reports/                    # Analysis results & reports
 │   ├── 📁 figures/                # Confusion Matrices & Feature Importance plots
 │   └── 📁 thesis/                 # Graduate Thesis drafts (.docx)
 ├── 📁 src/                        # Modulized Python Source Code
 │   ├── 📁 features/               # Wavelet feature engineering pipelines
 │   ├── 📁 models/                 # Model training, comparison and tuning pipelines
 │   ├── 📁 inference/              # Live prediction & validation modules
 │   └── 📁 utils/                  # Signal clipping & run history trackers
 ├── 📁 tests/                      # Pytest suites for data & signal pipelines
 ├── 📁 tools/                      # Graphical User Interfaces & Dashboards
 ├── 📄 requirements.txt            # Python library dependencies
 └── 📄 README.md                   # Project portal
```

---

## 🧬 Feature Engineering Breakdown (69 Features)

For each signal segment, **69 hand-crafted features** are computed to capture transient mechanics:

| Band / Component | Feature Dimensions | Formula / Description |
|------------------|--------------------|-----------------------|
| **Raw Time Signal** | 5 features | `Raw_Energy`, `Raw_RMS`, `Raw_ZCR`, `Raw_Skewness`, `Raw_Kurtosis` |
| **DWT Coefficients**<br>(`L3_cA`, `L3_cD`, `L2_cD`, `L1_cD`) | 15 features per band<br>($15 \times 4 = 60$) | **Basic Stats**: `Mean`, `Variance`, `StdDev`, `Max`, `Min`, `Median`<br>**Advanced Metrics**: `Shannon Entropy`, `Energy`, `RMS`, `Peak-to-Peak`, `Zero Crossing Rate`<br>**Distribution Metrics**: `Skewness`, `Kurtosis`, `MAD` (Median Absolute Deviation), `IQR` (Interquartile Range) |
| **Energy Distribution** | 4 features | Ratio of energy in each individual DWT sub-band to the total decomposition energy. Tracks the resonance shift. |

---

## 📊 Experimental Results & Benchmarks

### 1. Model Selection Benchmark (Stratified 5-Fold Cross-Validation - v2 legacy)
Initially evaluated on a window-split stratified 5-fold CV:

| Classifier | Preprocessing | Accuracy | F1-Macro |
|:---|:---|:---:|:---:|
| **Random Forest** | StandardScaler + SMOTE | 91.51% ± 2.62% | 88.58% ± 3.89% |
| **Support Vector Machine (RBF)** | StandardScaler + SMOTE | 67.85% ± 6.35% | 66.00% ± 5.43% |
| **🏆 XGBoost (Best Model)** | **StandardScaler + SMOTE** | **93.30% ± 2.06%** | **90.46% ± 3.62%** |

### 2. Normalization Ablation Study (Group-Level CV - v4 current standard)
Evaluated on **StratifiedGroupKFold** to measure model sensitivity to signal scaling (e.g., knocking force):

| Preprocessing Configuration | Number of Features | F1-Macro (Group CV) | Accuracy (Group CV) | Scientific Insight |
|:---|:---:|:---:|:---:|:---|
| **Original Features (Baseline)** | 69 | **0.8409** | **0.8412** | Raw amplitude information retained. |
| **Remove DC Offset** | 69 | 0.8401 | 0.8404 | Zero-centering signal. Minimal impact. |
| **RMS Normalization** | 69 | 0.8054 | 0.8035 | Scales amplitude by signal energy. Slight drop. |
| **Peak Normalization** | 69 | 0.7979 | 0.7959 | Scales amplitude by peak value. Performance drop. |
| **Scale-Independent Features only** | 23 | 0.7796 | 0.7774 | Ignores all absolute scale features. Critical fallback benchmark. |

> [!WARNING]
> The performance drop under RMS/Peak normalization indicates the classifiers rely partially on vibrational amplitude (sound energy). In professional settings, this highlights the necessity of controlling experimental knocking forces or using a strict scale-independent feature subset (23 features) for high environmental robustness.

---

## 🚀 Getting Started

### 1. Setup Environment
Cloning and installing required scientific Python packages:
```bash
git clone https://github.com/NguyenBaoChau2203/Chau_Durian.git
cd Chau_Durian
pip install -r requirements.txt
```

*Required packages: `numpy`, `pandas`, `PyWavelets`, `scipy`, `scikit-learn`, `xgboost`, `imbalanced-learn`, `matplotlib`, `seaborn`, `joblib`, `pytest`.*

### 2. Run Feature Extraction
Processes the raw vibrational CSV signals and generates DWT features across all recorded channels:
```bash
python src/features/extract_features_v3_all_columns.py
```

### 3. Model Training & Comparison
Executes the model training, compares RF, SVM, and XGBoost, performs Group CV, and saves the best pipeline:
```bash
# Smoke test (quick check on a small data group to verify pipeline)
python src/models/train_model_advanced.py --smoke-test --smoke-groups-per-label 6

# Full training with RF and XGBoost and GPU acceleration
python src/models/train_model_advanced.py --models rf,xgb --run-mode full --xgb-device cuda
```

### 4. Run Quality & Normalization Ablations
Recreate the scientific ablation studies:
```bash
# Analyze signal clipping effects
python src/utils/analyze_clipping_v3.py

# Run normalization validation experiment
python experiments/v4_signal_normalization_ablation/run_signal_normalization_ablation.py
```

### 5. Launch the Diagnostic Dashboard
An interactive UI to visualize signals, run real-time inference, and inspect DWT coefficients:
```bash
python tools/local_demo_app.py --port 8765
```
Access the dashboard at `http://127.0.0.1:8765`.

---

## 🤝 Academic References & Citations

If you are using this pipeline for academic research or a thesis, please cite our reference literature or the local university research context:
1. *Artificial Intelligence-Based Non-Invasive Durian Classification Using Knocking Sounds and Vibration Signals* (TDMU Journal of Science)
2. *Durian Ripeness Classification from the Knocking Sounds Using Convolutional Neural Network*
3. *Durian Ripeness Prediction Through Knocking Sound*

**Academic Advisor Context**:
* **Author**: Nguyễn Bảo Châu
* **Affiliation**: Thủ Dầu Một University (TDMU), Binh Duong, Vietnam.
* **Focus**: Non-destructive AgriTech automation.

---

## 📜 License
This research codebase is licensed under the MIT License. Academic and commercial reuse is permitted with appropriate attribution to the authors and institution.

---

<br>
<br>

# 🇻🇳 TÀI LIỆU TIẾNG VIỆT (BẢN ĐẦY ĐỦ)
<details>
<summary><b>Nhập vào đây để xem chi tiết bằng Tiếng Việt (Click to expand)</b></summary>

## 🍈 Phân loại độ chín sầu riêng không phá hủy bằng Machine Learning sử dụng tín hiệu âm thanh và rung động

Đây là kho lưu trữ mã nguồn nghiên cứu khoa học chuyên sâu về **phương pháp phân loại độ chín sầu riêng không phá hủy (non-destructive)** bằng cách xử lý tín hiệu âm thanh gõ và dao động cơ học. Hệ thống áp dụng các mô hình Machine Learning tiên tiến kết hợp với quy trình xử lý tín hiệu số nghiêm ngặt, đảm bảo độ tin cậy khoa học và ứng dụng thực tiễn cao.

### 📌 Điểm nhấn Khoa học & Kỹ thuật của Đề tài

1. **Phân tích Thời gian - Tần số với Biến đổi Wavelet (DWT)**: 
   Âm thanh gõ vào vỏ quả sầu riêng là dạng tín hiệu xung tức thời (transient). Biến đổi Fourier nhanh (FFT) thông thường chỉ phân tích được mật độ phổ tần số mà bỏ qua tính chất thay đổi theo thời gian. Đề tài sử dụng **Biến đổi Wavelet rời rạc (DWT)** với wavelet mẹ **Daubechies-2 (`db2`) ở 3 mức phân rã**, trích xuất các hệ số Approximation ($cA_3$) và Detail ($cD_3, cD_2, cD_1$) để cô lập hiệu quả sự thay đổi tần số cộng hưởng và sự suy hao năng lượng khi múi sầu riêng mềm đi theo độ chín.
   
2. **Kỹ nghệ Đặc trưng (69 Features)**:
   Với mỗi cửa sổ trích xuất 2048 mẫu, hệ thống trích xuất 15 đặc trưng thống kê (như Shannon Entropy, MAD, IQR) trên 4 băng hệ số wavelet, kết hợp các đặc trưng thời gian thô và **Tỷ lệ Năng lượng (Energy Ratio)** giữa các băng tần.
   
3. **Đánh giá Chống rò rỉ dữ liệu (Leakage-Aware Protocol)**:
   Trong xử lý tín hiệu chia khung (windowing), việc chia ngẫu nhiên các khung từ cùng một tệp âm thanh vào cả tập train và test là một lỗi nghiêm trọng (**Data Leakage**), dẫn đến độ chính xác ảo. Đề tài giải quyết triệt để vấn đề này bằng cách sử dụng **StratifiedGroupKFold** với `group_id` được định nghĩa theo kênh thu âm và quả cụ thể. Mô hình bắt buộc phải được đánh giá trên những quả sầu riêng **hoàn toàn mới**, mô phỏng chính xác điều kiện kiểm định thực tế.
   
4. **Nghiên cứu Thực nghiệm Loại trừ (Ablation Studies)**:
   Để chứng minh mô hình thực sự học sự thay đổi vật lý của sầu riêng (khoảng rỗng giữa vỏ và cơm khi chín) chứ không học lực gõ hay độ nhạy mic, đề tài đã thực hiện nghiên cứu loại trừ đối với việc **chuẩn hóa tín hiệu** (RMS, Peak Normalization, DC removal).

---

### 📊 Quy trình Xử lý Hệ thống (Pipeline)

```
┌──────────────┐      ┌───────────────────┐      ┌─────────────────┐      ┌─────────────────────┐
│ Tín hiệu thô │ ───> │ Windowing (2048)  │ ───> │   DWT db2 (L3)  │ ───> │ 69 Đặc trưng/Window │
└──────────────┘      └───────────────────┘      └─────────────────┘      └─────────────────────┘
                                                                                     │
┌──────────────┐      ┌───────────────────┐      ┌─────────────────┐                 │
│ Dự đoán Demo │ <─── │ Mô hình tốt nhất  │ <─── │   SMOTE + ML    │ <─── [Group-aware Split]
└──────────────┘      │  (XGBoost saved)  │      │ (Group-level CV)│
                      └───────────────────┘      └─────────────────┘
```

---

### 📂 Sơ đồ Thư mục Dự án

```
 NguyenBaoChau_DurianSoundAI
 ├── 📁 .ai-context/                # Context hệ thống cho AI hỗ trợ phát triển
 ├── 📁 data/                       # Kho lưu trữ dữ liệu
 │   ├── raw/                       # File CSV tín hiệu thô (unripe/ripe/mid_ripe)
 │   └── processed/                 # File đặc trưng v3 trích xuất từ tất cả các cột
 ├── 📁 experiments/                # Nhật ký các thử nghiệm qua các phiên bản
 │   ├── v1_baseline_rf/            # Mô hình cơ sở Random Forest
 │   ├── v2_advanced_xgboost/       # Nâng cấp XGBoost + 69 đặc trưng DWT + SMOTE
 │   └── v4_signal_normalization/   # Thử nghiệm loại trừ về chuẩn hóa biên độ
 ├── 📁 models/                     # File mô hình (.pkl) huấn luyện hoàn chỉnh
 ├── 📁 references/                 # Các bài báo khoa học và slide báo cáo
 ├── 📁 reports/                    # Luận văn tốt nghiệp và biểu đồ kết quả
 ├── 📁 src/                        # Mã nguồn Python chính
 │   ├── features/                  # Trích xuất đặc trưng DWT
 │   ├── models/                    # Huấn luyện và đánh giá chéo
 │   └── utils/                     # Công cụ hỗ trợ và phân tích clipping
 ├── 📁 tests/                      # Bộ kiểm thử pytest tự động
 └── 📁 tools/                      # Dashboard demo trực quan cho đề tài
```

---

### 📊 Kết quả Thử nghiệm & Đối sánh

#### 1. So sánh thuật toán (5-Fold CV có SMOTE - v2 legacy)
Đánh giá trên mô hình phân đoạn (window-level stratified 5-fold CV):

* **Random Forest + SMOTE**: Accuracy = 91.51% ± 2.62% | F1-Macro = 88.58% ± 3.89%
* **SVM (RBF) + SMOTE**: Accuracy = 67.85% ± 6.35% | F1-Macro = 66.00% ± 5.43%
* **🏆 XGBoost + SMOTE (Tốt nhất)**: **Accuracy = 93.30% ± 2.06% | F1-Macro = 90.46% ± 3.62%**

#### 2. Nghiên cứu thực nghiệm loại trừ chuẩn hóa tín hiệu (Group-level CV - v4 current standard)
Đo lường sự phụ thuộc của mô hình vào thang đo lực gõ sử dụng **StratifiedGroupKFold**:

| Cấu hình thử nghiệm | Số đặc trưng | F1-Macro (Group CV) | Accuracy (Group CV) | Ý nghĩa Khoa học |
|:---|:---:|:---:|:---:|:---|
| **Feature gốc đầy đủ (Baseline)** | 69 | **0.8409** | **0.8412** | Giữ nguyên biên độ thực tế. |
| **Loại bỏ thành phần DC (Remove DC)**| 69 | 0.8401 | 0.8404 | Khử nhiễu dịch chuyển DC. Không đổi nhiều. |
| **Chuẩn hóa RMS (RMS Norm)** | 69 | 0.8054 | 0.8035 | Triệt tiêu ảnh hưởng năng lượng gõ. Giảm nhẹ. |
| **Chuẩn hóa đỉnh (Peak Norm)** | 69 | 0.7979 | 0.7959 | Chuẩn hóa theo biên độ cực đại. Giảm trung bình. |
| **Chỉ dùng đặc trưng độc lập thang đo**| 23 | 0.7796 | 0.7774 | Loại bỏ hoàn toàn đặc trưng biên độ. |

> [!TIP]
> Việc suy giảm F1-score khi chuẩn hóa RMS/Peak chứng minh mô hình có sử dụng thông tin năng lượng âm thanh của lực gõ. Kết quả nghiên cứu đề xuất rằng trong môi trường thực tiễn, việc chuẩn hóa lực gõ hoặc sử dụng tập đặc trưng độc lập biên độ (23 features) sẽ giúp tăng độ bền vững (robustness) của mô hình.

---

### 🚀 Hướng dẫn Chạy Hệ thống

#### 1. Cài đặt môi trường
```bash
pip install -r requirements.txt
```

#### 2. Trích xuất đặc trưng v3
```bash
python src/features/extract_features_v3_all_columns.py
```

#### 3. Huấn luyện mô hình & so sánh Group CV
```bash
# Chạy thử nghiệm nhanh (Smoke-test)
python src/models/train_model_advanced.py --smoke-test --smoke-groups-per-label 6

# Huấn luyện mô hình hoàn chỉnh XGBoost trên GPU
python src/models/train_model_advanced.py --models rf,xgb --run-mode full --xgb-device cuda
```

#### 4. Chạy phân tích ablation thực nghiệm
```bash
python src/utils/analyze_clipping_v3.py
python experiments/v4_signal_normalization_ablation/run_signal_normalization_ablation.py
```

#### 5. Mở Dashboard chẩn đoán
```bash
python tools/local_demo_app.py --port 8765
```
Truy cập tại địa chỉ web: `http://127.0.0.1:8765`.

---

### 👤 Tác giả & Đơn vị Nghiên cứu
* **Tác giả**: Nguyễn Bảo Châu
* **Đơn vị**: Đại học Thủ Dầu Một (TDMU), Bình Dương, Việt Nam.
* **Lĩnh vực**: Nông nghiệp công nghệ cao (AgriTech) & Xử lý tín hiệu số.

</details>
