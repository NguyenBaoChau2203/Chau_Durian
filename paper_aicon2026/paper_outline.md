# AICON 2026 Paper Outline

Working title:

**Leakage-Aware Acoustic Signal Processing for Non-Destructive Durian Ripeness Classification Using Machine Learning**

Target venue:

**EAI AICON 2026 / AI for Communications and AI in Signal Processing direction**

Core positioning:

This paper should be written as an AI-based acoustic signal processing study, not simply as an agricultural application paper. The central technical contribution is a leakage-aware machine-learning evaluation protocol for durian ripeness classification from tapping-acoustic signals using DWT-based handcrafted features.

---

## 1. Abstract

Write last.

Must mention:

- Non-destructive durian ripeness classification from tapping-acoustic signals.
- DWT-based multi-resolution feature engineering.
- Leakage-aware evaluation using group-aware splitting.
- Comparison among Random Forest, SVM-RBF, and XGBoost.
- Best report-grade multi-seed result using XGBoost with SMOTE.
- Careful claim: promising feasibility under the current dataset and protocol.

Avoid:

- Production-ready claims.
- Generalization to unseen physical fruits unless fruit-level IDs are verified.
- Claims that leakage is fully eliminated.

---

## 2. Introduction

Purpose:

Introduce the problem, why acoustic signals are relevant, why non-destructive classification is useful, and why naive ML evaluation can be misleading when windows from the same source signal are split across train/test.

Suggested contribution bullets:

1. A DWT-based acoustic feature engineering pipeline for durian tapping signals.
2. A leakage-aware evaluation protocol using group-aware holdout and group-aware cross-validation.
3. A comparative ML evaluation of Random Forest, SVM-RBF, and XGBoost under the same protocol.
4. A multi-seed report-grade analysis showing consistent selection of XGBoost with SMOTE and moderate holdout variability.
5. A robustness discussion including normalization ablation and clipping analysis.

---

## 3. Related Work

Write after real papers have been collected in Zotero.

Subsections to prepare:

### 3.1 Non-destructive fruit ripeness assessment

Cover methods such as acoustic sensing, spectroscopy, imaging, electronic nose, and other non-destructive approaches. Keep the focus on how acoustic tapping differs from other modalities.

### 3.2 Acoustic signal processing for agricultural products

Look for studies using tapping, vibration, resonance, or acoustic impulse response for ripeness, firmness, maturity, or internal quality assessment.

### 3.3 Wavelet-based feature extraction and machine learning

Cover DWT or wavelet packet features for audio/vibration classification tasks.

### 3.4 Evaluation leakage and grouped validation

Cover leakage risks in windowed signal classification and the need for group-aware splitting.

### 3.5 Imbalanced classification and SMOTE

Use carefully. Explain that SMOTE is applied only within training folds to avoid information leakage.

---

## 4. Methodology

This should be written first because it is the strongest technical section.

Subsections:

### 4.1 Overview of the proposed pipeline

Raw CSV acoustic signals -> full signal-column loading -> 2048-sample windowing -> DWT db2 with 3 levels -> 69 handcrafted features -> feature whitelist -> group-aware evaluation -> model comparison.

### 4.2 Signal windowing

Describe how continuous or column-wise acoustic signals are converted into fixed-length windows of 2048 samples.

### 4.3 DWT-based feature engineering

Explain DWT decomposition using db2 and 3 levels, producing cA3, cD3, cD2, and cD1 coefficient bands. Then clarify that the final feature vector is computed from statistics over raw samples and DWT coefficients.

### 4.4 Leakage-aware feature construction

Explain feature whitelist and removal of metadata-like columns from model input.

### 4.5 Group-aware evaluation protocol

Explain group-aware holdout, StratifiedGroupKFold on training data, and fold-local preprocessing.

### 4.6 Model training and selection

Explain RF, SVM-RBF, XGBoost, StandardScaler, SMOTE, macro-F1 model selection, final training, and holdout testing.

---

## 5. Experiments

Subsections:

### 5.1 Dataset summary

- Total windows: 52,320
- Total groups: 545
- Train: 41,856 windows / 436 groups
- Test: 10,464 windows / 109 groups
- Classes: Xanh, Chín, Vừa chín

### 5.2 Evaluation metrics

Use accuracy, macro-F1, per-class precision/recall/F1, confusion matrix.

Macro-F1 should be emphasized because the task has class imbalance.

### 5.3 Compared models

- Random Forest
- SVM with RBF kernel
- XGBoost

### 5.4 Reproducibility protocol

Report only `report_grade=True` runs with no warnings. Multi-seed results use random states 42, 2026, 2203, 1512, and 999.

---

## 6. Results

Subsections:

### 6.1 Main model comparison

Report that XGBoost with SMOTE is consistently selected as the best-performing model across report-grade full GPU runs.

### 6.2 Multi-seed stability

Report:

- Holdout Accuracy: 87.94 ± 1.10%
- Holdout Macro-F1: 87.96 ± 1.06%
- CV Accuracy: 87.35 ± 0.43%
- CV Macro-F1: 87.34 ± 0.43%

Safe interpretation:

The moderate holdout variation suggests that group-aware holdout evaluation is sensitive to selected signal groups. This supports repeated-seed reporting rather than relying on a single split.

### 6.3 Confusion matrix and class-level behavior

Use available confusion matrix artifacts from the best run.

### 6.4 Feature importance

Use XGBoost or Random Forest feature importance carefully. Avoid overinterpreting feature importance as causal evidence.

---

## 7. Robustness and Ablation

Include existing normalization ablation:

| Setting | Holdout macro-F1 (%) |
|---|---:|
| Original features | 84.09 |
| Remove DC | 84.01 |
| RMS normalization | 80.54 |
| Peak normalization | 79.79 |
| 23 amplitude-independent features | 77.96 |

Interpretation:

The model uses amplitude/energy information. This is useful under the current dataset but may be sensitive to tapping force, microphone position, device characteristics, and recording conditions.

Include clipping analysis:

| Class | Clipping rate (%) |
|---|---:|
| Xanh | 1.46 |
| Chín | 13.11 |
| Vừa chín | 9.79 |

Interpretation:

Clipping is not uniformly distributed across classes, so future data collection should control signal quality more carefully.

---

## 8. Limitations

Must state honestly:

1. Current groups may correspond to source file + source column rather than verified physical fruit IDs.
2. The correct claim is generalization to unseen groups/signals, not necessarily unseen physical fruits.
3. The dataset is closer to a controlled/provided dataset than a broad field deployment dataset.
4. The model partially depends on amplitude/energy information.
5. Clipping is class-dependent.
6. Cross-device, cross-session, and field validation are still needed.
7. The system is not production-ready.
8. The protocol reduces window-level leakage but does not eliminate all possible leakage risk.

---

## 9. Conclusion

Keep concise.

Should say:

The study demonstrates promising feasibility for leakage-aware acoustic durian ripeness classification using DWT-based handcrafted features and group-aware ML evaluation. XGBoost with SMOTE achieved the best results across report-grade multi-seed runs. Future work should verify fruit-level grouping, collect cross-device/cross-session field data, and improve signal quality control.
