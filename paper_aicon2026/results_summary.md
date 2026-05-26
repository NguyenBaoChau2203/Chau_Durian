# Results Summary for AICON 2026 Paper

This file stores paper-ready result statements for the DurianSoundAI / Chau_Durian AICON 2026 manuscript.

Working title:

**Leakage-Aware Acoustic Signal Processing for Non-Destructive Durian Ripeness Classification Using Machine Learning**

---

## 1. Evaluation protocol summary

The report-grade pipeline uses a leakage-aware evaluation protocol:

```text
Raw CSV acoustic signals
-> full signal-column loading
-> 2048-sample windowing
-> DWT db2, 3 levels
-> 69 handcrafted acoustic features
-> feature whitelist to prevent metadata leakage
-> group-aware 80/20 holdout split
-> 5-fold StratifiedGroupKFold cross-validation on the training set
-> StandardScaler and SMOTE fitted only inside each training fold
-> Random Forest / SVM-RBF / XGBoost comparison
-> model selection by macro-F1
-> final training
-> holdout evaluation
-> artifact and run metadata logging
```

Important wording:

- Use **unseen groups/signals**, not **unseen fruits**, unless physical fruit IDs are verified.
- Say the protocol **reduces window-level leakage risk**, not that it eliminates all leakage risk.
- Explain that `full_gpu` means GPU acceleration is used for XGBoost; RF, SVM, and preprocessing may remain CPU-based.

---

## 2. Dataset summary

| Item | Value |
|---|---:|
| Total windows | 52,320 |
| Total groups | 545 |
| Training windows | 41,856 |
| Training groups | 436 |
| Holdout test windows | 10,464 |
| Holdout test groups | 109 |
| Number of classes | 3 |

Classes:

- Xanh
- Chín
- Vừa chín

---

## 3. Feature summary

Total features: **69**

| Feature group | Count | Description |
|---|---:|---|
| Raw-domain features | 5 | Energy, RMS, ZCR, Skewness, Kurtosis |
| DWT coefficient statistics | 60 | 4 DWT bands × 15 statistics per band |
| Energy-ratio features | 4 | Relative energy distribution across DWT bands |

DWT configuration:

- Wavelet: `db2`
- Decomposition levels: 3
- Coefficient bands: `cA3`, `cD3`, `cD2`, `cD1`

Paper wording:

> DWT is used to decompose each acoustic window into multi-resolution coefficient bands, and handcrafted statistics are then computed from these coefficients to form the final feature vector. The DWT itself does not directly produce 69 features; the features are derived from raw-domain and wavelet-domain statistics.

---

## 4. Main report-grade run

Reference full GPU run with seed 42:

| Item | Value |
|---|---|
| Run ID | `20260520T234658_full_2903bab_web-full_gpu` |
| Random state | 42 |
| Best model | XGBoost + SMOTE |
| Holdout Accuracy | 87.61% |
| Holdout Macro-F1 | 87.67% |
| CV Macro-F1 | 87.57% |
| Report-grade | True |
| Warnings | None |

CPU consistency reference:

| Item | Value |
|---|---|
| Run ID | `20260520T231942_full_2903bab_web-full_cpu` |
| Best model | XGBoost + SMOTE |
| Holdout Accuracy | 87.50% |
| Holdout Macro-F1 | 87.56% |
| CV Macro-F1 | 87.63% |
| Report-grade | True |
| Warnings | None |

---

## 5. Fixed-seed reproducibility check

Five repeated full GPU runs using seed 42 produced identical results:

| Metric | Value |
|---|---:|
| Holdout Accuracy | 87.61% |
| Holdout Macro-F1 | 87.67% |
| CV Macro-F1 | 87.57% |

Correct interpretation:

> These repeated fixed-seed runs verify deterministic reproducibility under the same random state and environment. They should not be described as multi-seed robustness.

---

## 6. Multi-seed report-grade full GPU results

| Random state | Run ID | Best model | Holdout Accuracy (%) | Holdout Macro-F1 (%) | CV Accuracy (%) | CV Macro-F1 (%) |
|---:|---|---|---:|---:|---:|---:|
| 42 | `20260520T234658_full_2903bab_web-full_gpu` | XGBoost + SMOTE | 87.61 | 87.67 | N/A | 87.57 |
| 2026 | `20260527T020124_full_d11c898_web-full_gpu` | XGBoost + SMOTE | 86.70 | 86.71 | 87.43 | 87.39 |
| 2203 | `20260527T023358_full_9035dbc_web-full_gpu` | XGBoost + SMOTE | 89.43 | 89.39 | 86.66 | 86.66 |
| 1512 | `20260527T030516_full_8a115b7_web-full_gpu` | XGBoost + SMOTE | 87.31 | 87.37 | 87.79 | 87.79 |
| 999 | `20260527T033429_full_37ea070_web-full_gpu` | XGBoost + SMOTE | 88.67 | 88.64 | 87.29 | 87.29 |

Aggregate summary:

| Metric | Mean ± Std (%) | Min (%) | Max (%) |
|---|---:|---:|---:|
| Holdout Accuracy | 87.94 ± 1.10 | 86.70 | 89.43 |
| Holdout Macro-F1 | 87.96 ± 1.06 | 86.71 | 89.39 |
| CV Accuracy | 87.35 ± 0.43 | 86.66 | 87.79 |
| CV Macro-F1 | 87.34 ± 0.43 | 86.66 | 87.79 |

Paper-ready wording:

> Across five report-grade full GPU runs with random states 42, 2026, 2203, 1512, and 999, XGBoost with SMOTE was consistently selected as the best-performing model. The holdout macro-F1 achieved 87.96 ± 1.06%, while the cross-validation macro-F1 achieved 87.34 ± 0.43%. The moderate variation in holdout performance suggests that group-aware holdout evaluation is sensitive to the selected signal groups, reinforcing the importance of repeated-seed reporting.

---

## 7. Normalization ablation

| Setting | Holdout macro-F1 (%) |
|---|---:|
| Original features | 84.09 |
| Remove DC | 84.01 |
| RMS normalization | 80.54 |
| Peak normalization | 79.79 |
| 23 amplitude-independent features | 77.96 |

Safe interpretation:

> The normalization ablation suggests that amplitude- and energy-related information contributes to model performance. This is useful under the current dataset but may also introduce sensitivity to tapping force, microphone position, device characteristics, and recording conditions.

Avoid:

> Normalization proves that amplitude always determines durian ripeness.

---

## 8. Clipping analysis

| Class | Clipping rate (%) |
|---|---:|
| Xanh | 1.46 |
| Chín | 13.11 |
| Vừa chín | 9.79 |

Safe interpretation:

> Clipping is not uniformly distributed across classes. This indicates that signal quality should be controlled more carefully in future data collection and cross-session validation.

Avoid:

> Clipping is the only reason the model works.

---

## 9. Claims allowed in the paper

Allowed:

> The results indicate promising feasibility under the current dataset and leakage-aware evaluation protocol.

Allowed:

> The evaluation protocol reduces the risk of window-level leakage by ensuring that windows from the same group are not split between training and testing.

Allowed:

> XGBoost with SMOTE was consistently selected as the best model across five report-grade full GPU runs.

Not allowed:

> The method solves durian ripeness classification.

Not allowed:

> The system is production-ready.

Not allowed:

> The model generalizes to unseen fruits.

Not allowed:

> The pipeline eliminates all leakage risk.
