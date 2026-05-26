# Claims Checklist for AICON 2026 Paper

Use this file before writing or revising any manuscript section.

Working title:

**Leakage-Aware Acoustic Signal Processing for Non-Destructive Durian Ripeness Classification Using Machine Learning**

---

## 1. Main claim boundary

Preferred central claim:

> The results indicate promising feasibility for non-destructive durian ripeness classification under the current dataset and leakage-aware evaluation protocol.

This is intentionally conservative. The paper should demonstrate a careful experimental protocol and promising signal-processing/ML feasibility, not a finished commercial system.

---

## 2. Claims that are safe

### 2.1 Feasibility

Safe:

> The proposed DWT-based feature engineering pipeline achieved promising classification performance on the current durian tapping-acoustic dataset.

Why safe:

It is limited to the current dataset.

---

### 2.2 Leakage-aware evaluation

Safe:

> The group-aware holdout split and StratifiedGroupKFold protocol reduce the risk of window-level leakage by preventing windows from the same group from being split across training and testing partitions.

Why safe:

It says reduce risk, not eliminate all possible leakage.

---

### 2.3 Group-level generalization

Safe:

> The holdout evaluation measures performance on unseen groups/signals under the current group definition.

Why safe:

The current `group_id` may be based on source file and source column, not verified physical fruit IDs.

---

### 2.4 Model comparison

Safe:

> Under the same group-aware protocol, XGBoost with SMOTE was consistently selected as the best-performing model among Random Forest, SVM-RBF, and XGBoost across five report-grade full GPU runs.

Why safe:

It is restricted to the compared models and the exact protocol.

---

### 2.5 Multi-seed reporting

Safe:

> Across five report-grade full GPU runs, holdout macro-F1 was 87.96 ± 1.06%, while cross-validation macro-F1 was 87.34 ± 0.43%.

Why safe:

It reports the exact observed results.

---

### 2.6 Ablation interpretation

Safe:

> The normalization ablation suggests that amplitude- and energy-related features contribute to performance, while also indicating possible sensitivity to tapping force and recording conditions.

Why safe:

It says suggests and possible sensitivity, not causal proof.

---

## 3. Claims that must be avoided

Do not write:

> We solve durian ripeness classification.

Reason:

The dataset and validation scope are not broad enough.

---

Do not write:

> The system is production-ready.

Reason:

Cross-device, cross-session, field, and fruit-level validation are not complete.

---

Do not write:

> The model generalizes to unseen fruits.

Reason:

Physical fruit IDs are not verified. Use unseen groups/signals instead.

---

Do not write:

> The leakage-aware protocol eliminates leakage.

Reason:

It reduces window-level leakage risk but does not eliminate all possible leakage risk.

---

Do not write:

> DWT directly creates 69 features.

Reason:

DWT decomposes the acoustic window into coefficient bands. The 69 features are handcrafted statistics computed from raw-domain and wavelet-domain representations.

---

Do not write:

> SMOTE is applied before splitting.

Reason:

SMOTE must be applied only inside training folds to avoid leakage.

---

Do not write:

> StandardScaler is fitted on the entire dataset.

Reason:

StandardScaler must be fitted only on training data/folds.

---

## 4. Required wording replacements

| Instead of | Use |
|---|---|
| unseen fruits | unseen groups/signals under the current group definition |
| eliminates leakage | reduces window-level leakage risk |
| production-ready system | prototype / experimental pipeline |
| solves ripeness classification | demonstrates promising feasibility |
| DWT features | DWT-derived statistical features |
| full GPU pipeline | full run with GPU-accelerated XGBoost |

---

## 5. Section-level claim checks

### Abstract

Must include one limitation or bounded phrase such as:

> under the current dataset and group-aware evaluation protocol

### Introduction

Do not overpromise practical deployment.

### Methodology

Must explicitly state:

- feature whitelist excludes metadata-like columns from model input;
- StandardScaler and SMOTE are fitted only within training folds;
- group-aware splitting is used to reduce window-level leakage.

### Experiments

Must state:

- total windows and groups;
- train/test groups;
- model selection metric;
- random states for multi-seed runs.

### Results

Must report mean ± standard deviation, not only the best seed.

### Robustness / Ablation

Must state amplitude dependence as both useful information and a possible limitation.

### Limitations

Must include group_id uncertainty and lack of cross-device/cross-session field validation.

---

## 6. Final pre-submission checklist

Before submission, verify:

- [ ] All numerical claims match `results_summary.md` and run history artifacts.
- [ ] No fake or unsupported citations are included.
- [ ] All related-work citations exist in `references.bib`.
- [ ] No section claims unseen-fruit generalization.
- [ ] No section claims production readiness.
- [ ] No section claims zero leakage risk.
- [ ] The limitations section is explicit and honest.
- [ ] The results section reports multi-seed mean ± std.
- [ ] The methodology section clearly explains fold-local preprocessing.
- [ ] The paper distinguishes fixed-seed reproducibility from multi-seed robustness.
