# Run Report: 20260511T191014_quick_be1cba0_web-quick-cuda

Generated at: `2026-05-12T00:23:32` local machine time.

Mode index: `reports/run_history/quick/index.md`
Master report: `reports/run_history_report.md`

## How To Read This Report

- `quick` means a fast exploration/demo run. Do not use it as the final report conclusion.
- `full` means a complete training run and can become a report-grade candidate.
- `report-grade` means the run has enough audit metadata, dataset provenance, and warnings review for formal reporting.
- `Holdout F1-macro` is the most useful single score here because it balances performance across classes.
- `Dataset signature` is the fingerprint proving which processed dataset produced the result.
- Same-mode comparisons are safer than mixing quick and full runs.

## Run Detail

### Identity

- Run ID: `20260511T191014_quick_be1cba0_web-quick-cuda`
- Mode / tier: `quick` / `quick`
- Status: `completed`
- Report-grade: `False`
- Git commit: `be1cba0`
- Notes: Started from local web demo: Train nhanh GPU

### Timing

- Started at: `2026-05-11T19:10:14`
- Finished at: `2026-05-11T19:13:45`
- Runtime: `211.85s (3m 32s)`

### Training Setup

- Best model: `XGBoost + SMOTE`
- Selected models: `rf, xgb`
- XGBoost device: `cuda`
- CV folds: `5`
- Random state: `42`
- Holdout test size: `0.2`
- Smoke test: `False`
- Python: `3.14.4`
- Platform: `Windows-11-10.0.26200-SP0`

### Metrics

| Item | Field | Value | Meaning |
|---|---|---:|---|
| Primary metric | `holdout_test_f1_macro` | 87.67 | Main score used to rank this run. |
| CV accuracy mean | `cv_accuracy_mean` | 87.59 | Average accuracy across cross-validation folds. |
| CV F1-macro mean | `cv_f1_macro_mean` | 87.57 | Average macro F1 across cross-validation folds. |
| CV predict accuracy | `cv_predict_accuracy` | 87.59 | Out-of-fold prediction accuracy used for audit. |
| CV predict F1-macro | `cv_predict_f1_macro` | 87.57 | Out-of-fold macro F1 used for audit. |
| Holdout accuracy | `holdout_test_accuracy` | 87.61 | Accuracy on the held-out group split. |
| Holdout F1-macro | `holdout_test_f1_macro` | 87.67 | Balanced F1 across classes on the held-out group split. |
| Runtime | `runtime_seconds` | 211.85s (3m 32s) | Wall-clock training time recorded for this run. |

### Data Volume

| Item | Value |
|---|---:|
| Total samples | 52320 |
| Train samples | 41856 |
| Test samples | 10464 |
| Total groups | 545 |
| Train groups | 436 |
| Test groups | 109 |

### Dataset Provenance

- Dataset signature: `processed-durian-features-v3-all-columns:50dd2ce06137`

| Artifact | Local path | Size | SHA256 |
|---|---|---:|---|
| `processed-durian-features-v3-all-columns` | `data/processed/durian_features_v3_all_columns.csv` | 69.53 MB | `50dd2ce061374aa58936dfece26e2a2a26b3581b5a863da27093b19d50f52c58` |

### Command

```powershell
python.exe src/models/train_model_advanced.py --models rf,xgb --xgb-device cuda --run-mode quick --experiment-slug web-quick-cuda --run-note Started from local web demo: Train nhanh GPU
```

### Output Artifacts

| Artifact | Path |
|---|---|
| `model_path` | `models/best_durian_model_advanced.pkl` |
| `metadata_path` | `models/training_metadata.json` |
| `model_comparison_plot` | `reports/figures/model_comparison.png` |
| `confusion_matrix_cv_plot` | `reports/figures/confusion_matrix_cv_advanced.png` |
| `confusion_matrix_holdout_plot` | `reports/figures/confusion_matrix_holdout_test.png` |
| `feature_importance_plot` | `reports/figures/feature_importance.png` |
| `run_metrics` | `experiments/run_history/quick/20260511T191014_quick_be1cba0_web-quick-cuda/metrics_summary.csv` |
| `run_json` | `experiments/run_history/quick/20260511T191014_quick_be1cba0_web-quick-cuda/run.json` |

### Warnings And Audit Notes

- No run warnings were recorded.
- No missing metadata fields were recorded.
- This run is not report-grade, so use it for demo/exploration unless a full report-grade run is available.

## Previous Same-Mode Run Comparison

- Prior run: `20260511T183701_quick_c730511_smoke-quick`
- Current run: `20260511T191014_quick_be1cba0_web-quick-cuda`
- Same comparable group: `False`
- Metric delta: `34.46` percentage points
- Runtime delta: `205.08s (3m 25s)`
- Runtime interpretation: current run was slower by `205.08s (3m 25s)`.
- Metric interpretation: current run improved on the primary metric.
- Comparability warning: dataset, mode, tier, model, or split protocol differs. Treat the comparison as contextual only.

## Suggested Questions For AI Review

- Are this run and the previous same-mode run directly comparable?
- Did primary metric, holdout F1, holdout accuracy, or runtime materially change?
- Is the run quick-only exploration or a full report-grade candidate?
- Are there any leakage, split, dataset, or provenance risks to mention before reporting?
- What should be the next experiment step?
