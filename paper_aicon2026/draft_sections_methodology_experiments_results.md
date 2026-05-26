# Initial Draft Sections: Methodology, Experiments, and Results

Working title:

**Leakage-Aware Acoustic Signal Processing for Non-Destructive Durian Ripeness Classification Using Machine Learning**

Status: initial manuscript draft. These sections should later be converted into LaTeX.

---

## 3. Methodology

### 3.1 Overview

This study proposes a leakage-aware acoustic signal processing pipeline for non-destructive durian ripeness classification from tapping-acoustic signals. The pipeline converts raw CSV-based acoustic recordings into fixed-length signal windows, extracts handcrafted time-domain and wavelet-domain features, and evaluates machine-learning models under a group-aware protocol designed to reduce window-level data leakage.

The complete processing flow is as follows: raw acoustic signal columns are loaded from CSV files, segmented into 2048-sample windows, transformed using a three-level discrete wavelet transform (DWT) with the Daubechies-2 (`db2`) wavelet, and represented by a 69-dimensional handcrafted feature vector. A feature whitelist is then applied to ensure that only acoustic features are used as model inputs, while metadata-like columns are excluded from the feature matrix. The resulting dataset is evaluated using a group-aware holdout split and five-fold StratifiedGroupKFold cross-validation on the training partition. Standardization and SMOTE-based resampling are applied only within training folds to avoid information leakage.

### 3.2 Acoustic Windowing

The raw input data consist of acoustic signals produced by tapping durian shells. Each signal source is represented as numerical samples stored in CSV columns. Instead of using only a small subset of signal columns, the current pipeline loads all valid signal columns and segments them into fixed-length windows of 2048 samples. Windowing increases the number of training examples while preserving a consistent input length for feature extraction.

Because multiple windows may originate from the same source signal or column, random window-level splitting can lead to overly optimistic performance estimates. To address this issue, each window is associated with a group identifier, and subsequent train/test splitting and cross-validation are performed in a group-aware manner.

### 3.3 DWT-Based Feature Engineering

For each 2048-sample acoustic window, the pipeline applies a three-level DWT using the `db2` wavelet. This decomposition produces one approximation coefficient band and three detail coefficient bands, denoted as `cA3`, `cD3`, `cD2`, and `cD1`. These bands provide a multi-resolution representation of the tapping signal, allowing the model to capture both lower-frequency structural patterns and higher-frequency transient components.

The DWT itself does not directly produce the final 69 features. Instead, it decomposes each acoustic window into coefficient bands, and handcrafted statistics are computed from both the raw-domain signal and the DWT coefficient bands. The final feature vector contains 5 raw-domain features, 60 DWT coefficient statistics, and 4 energy-ratio features. The raw-domain features are Energy, RMS, Zero-Crossing Rate, Skewness, and Kurtosis. The DWT features are computed as 15 statistical descriptors for each of the four coefficient bands. The energy-ratio features describe the relative energy distribution across the wavelet bands.

### 3.4 Leakage-Aware Feature Selection

To reduce metadata leakage, the model input matrix is built using a feature whitelist. Only acoustic features derived from the raw signal and DWT coefficients are included in the training matrix. Columns that encode labels, source identifiers, group identifiers, file names, or other metadata are excluded from the model input. This design is important because metadata-like fields may correlate with class labels or data collection conditions without representing genuine acoustic information.

### 3.5 Group-Aware Evaluation Protocol

The evaluation protocol is designed to reduce window-level leakage. First, an 80/20 group-aware holdout split is used so that windows from the same group do not appear in both the training and holdout test partitions. The training partition is then evaluated using five-fold StratifiedGroupKFold cross-validation. This preserves class balance as much as possible while maintaining group separation between folds.

Preprocessing is also performed in a fold-local manner. StandardScaler is fitted only on the training portion of each fold and then applied to the corresponding validation fold. Similarly, SMOTE is applied only to the training portion of each fold and is never fitted on validation or holdout test data. This prevents synthetic samples or scaling statistics from carrying information from validation or test data into the training process.

### 3.6 Machine-Learning Models

Three machine-learning models are compared under the same evaluation protocol: Random Forest, SVM with an RBF kernel, and XGBoost. Random Forest serves as a strong and interpretable ensemble baseline. SVM-RBF provides a classical nonlinear comparator that can capture non-linear class boundaries in the engineered feature space. XGBoost is included as a gradient-boosted tree model capable of modeling nonlinear feature interactions and handling tabular handcrafted features effectively.

The best model is selected according to macro-F1 score, which gives equal importance to all classes and is more informative than accuracy when class distribution is imbalanced. After cross-validation-based model selection, the selected model is trained on the full training partition and evaluated on the group-aware holdout test set.

---

## 4. Experiments

### 4.1 Dataset and Classes

The dataset contains 52,320 acoustic windows generated from 545 groups. The group-aware 80/20 holdout split produces 41,856 training windows from 436 groups and 10,464 holdout test windows from 109 groups. The classification task contains three ripeness classes: `Xanh`, `Chín`, and `Vừa chín`.

The current group definition is based on available signal-source information and should be interpreted carefully. Unless physical fruit identifiers are verified, the holdout test set should be described as containing unseen groups or unseen signals rather than unseen physical fruits.

### 4.2 Compared Methods

The experiments compare the following model families:

1. Random Forest, used as a robust ensemble baseline for handcrafted tabular features.
2. SVM with an RBF kernel, used as a classical nonlinear machine-learning comparator.
3. XGBoost, used as a gradient-boosted tree model for nonlinear feature interactions.

For model variants that use SMOTE, synthetic oversampling is applied only within training folds. No validation or holdout test data are used during SMOTE fitting.

### 4.3 Evaluation Metrics

The main model-selection metric is macro-F1. Macro-F1 is emphasized because it averages F1 scores equally across classes and is therefore suitable when class imbalance may affect accuracy. Accuracy, cross-validation macro-F1, holdout macro-F1, confusion matrices, and feature importance artifacts are also recorded for analysis.

Only report-grade runs are used for final paper claims. A report-grade run must complete the full evaluation pipeline, save the expected artifacts and metadata, and contain no warnings that invalidate the evaluation.

### 4.4 Reproducibility and Multi-Seed Protocol

The study distinguishes between fixed-seed reproducibility and multi-seed robustness. Repeating the full GPU run multiple times with the same random state verifies deterministic reproducibility under a fixed configuration. In contrast, multi-seed reporting evaluates whether the conclusion remains stable across different random states.

The report-grade multi-seed analysis uses five random states: 42, 2026, 2203, 1512, and 999. The same model comparison and group-aware evaluation protocol are applied for each random state.

---

## 5. Results

### 5.1 Main Result

Across the report-grade full GPU runs, XGBoost with SMOTE was consistently selected as the best-performing model among the compared methods. For the reference seed-42 full GPU run, XGBoost with SMOTE achieved 87.61% holdout accuracy, 87.67% holdout macro-F1, and 87.57% cross-validation macro-F1. A corresponding full CPU run produced similar results, with 87.50% holdout accuracy, 87.56% holdout macro-F1, and 87.63% cross-validation macro-F1.

These results suggest that the best-model conclusion is not specific to GPU execution. In this context, `full_gpu` indicates that GPU acceleration is used for XGBoost; preprocessing and the other model families may still use CPU-based execution.

### 5.2 Multi-Seed Report-Grade Results

Across five report-grade full GPU runs with random states 42, 2026, 2203, 1512, and 999, XGBoost with SMOTE was consistently selected as the best-performing model. The holdout macro-F1 achieved 87.96 ± 1.06%, while the cross-validation macro-F1 achieved 87.34 ± 0.43%. Holdout accuracy reached 87.94 ± 1.10%, and cross-validation accuracy reached 87.35 ± 0.43%.

The holdout macro-F1 ranged from 86.71% to 89.39% across random states. This moderate variation suggests that group-aware holdout evaluation is sensitive to the selected signal groups, reinforcing the importance of repeated-seed reporting instead of relying on a single split.

### 5.3 Interpretation

The results indicate promising feasibility under the current dataset and leakage-aware evaluation protocol. The consistent selection of XGBoost with SMOTE suggests that boosted tree models are well suited to the extracted DWT-based handcrafted features in this dataset. However, the findings should not be interpreted as evidence of production readiness or guaranteed generalization to unseen physical fruits. The current evaluation supports generalization to unseen groups or unseen signals under the available group definition.

### 5.4 Robustness and Ablation Summary

The normalization ablation indicates that amplitude- and energy-related information contributes to the model's performance. The original feature configuration achieved 84.09% holdout macro-F1 in the ablation setting, while RMS normalization, peak normalization, and amplitude-independent features reduced performance. This suggests that amplitude information is useful in the current dataset, but it may also make the model sensitive to tapping force, microphone position, recording device, or session-specific conditions.

The clipping analysis further shows that clipping is not uniformly distributed across classes. The observed clipping rates are 1.46% for `Xanh`, 13.11% for `Chín`, and 9.79% for `Vừa chín`. This class-dependent clipping pattern should be treated as a signal-quality limitation and addressed in future data collection.
