# Run Report: historical_full_v2_advanced_xgboost

Generated at: `2026-05-12T00:23:32` local machine time.

Mode index: `reports/run_history/full/index.md`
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

- Run ID: `historical_full_v2_advanced_xgboost`
- Mode / tier: `full` / `full`
- Status: `completed`
- Report-grade: `False`
- Git commit: `c730511`
- Notes: Backfilled from existing experiment artifacts. Unknown fields are marked explicitly.

### Timing

- Started at: `2026-05-11T18:26:37`
- Finished at: `2026-05-11T18:26:37`
- Runtime: `-`

### Training Setup

- Best model: `XGBoost + SMOTE`
- Selected models: `-`
- XGBoost device: `-`
- CV folds: `-`
- Random state: `-`
- Holdout test size: `-`
- Smoke test: `-`
- Python: `3.11.9`
- Platform: `Windows-10-10.0.26200-SP0`

### Metrics

| Item | Field | Value | Meaning |
|---|---|---:|---|
| Primary metric | `cv_f1_macro_mean` | 90.46 | Main score used to rank this run. |
| CV accuracy mean | `cv_accuracy_mean` | 93.30 | Average accuracy across cross-validation folds. |
| CV F1-macro mean | `cv_f1_macro_mean` | 90.46 | Average macro F1 across cross-validation folds. |
| CV predict accuracy | `cv_predict_accuracy` | - | Out-of-fold prediction accuracy used for audit. |
| CV predict F1-macro | `cv_predict_f1_macro` | - | Out-of-fold macro F1 used for audit. |
| Holdout accuracy | `holdout_test_accuracy` | - | Accuracy on the held-out group split. |
| Holdout F1-macro | `holdout_test_f1_macro` | - | Balanced F1 across classes on the held-out group split. |
| Runtime | `runtime_seconds` | - | Wall-clock training time recorded for this run. |

### Data Volume

| Item | Value |
|---|---:|
| Total samples | - |
| Train samples | - |
| Test samples | - |
| Total groups | - |
| Train groups | - |
| Test groups | - |

### Dataset Provenance

- Dataset signature: `processed-durian-features-v3-all-columns:50dd2ce06137`

| Artifact | Local path | Size | SHA256 |
|---|---|---:|---|
| `processed-durian-features-v3-all-columns` | `data/processed/durian_features_v3_all_columns.csv` | 69.53 MB | `50dd2ce061374aa58936dfece26e2a2a26b3581b5a863da27093b19d50f52c58` |

### Command

```powershell
python.exe tools\backfill_run_history.py --force
```

### Output Artifacts

| Artifact | Path |
|---|---|
| `confusion_matrix_advanced` | `experiments/v2_advanced_xgboost/confusion_matrix_advanced.png` |
| `confusion_matrix_cv_advanced` | `experiments/v2_advanced_xgboost/confusion_matrix_cv_advanced.png` |
| `feature_importance` | `experiments/v2_advanced_xgboost/feature_importance.png` |
| `model_comparison` | `experiments/v2_advanced_xgboost/model_comparison.png` |
| `snapshot` | `experiments/v2_advanced_xgboost/snapshot.json` |
| `training_metadata` | `experiments/v2_advanced_xgboost/training_metadata.json` |

### Warnings And Audit Notes

- `Backfilled historical run; some provenance fields may be unknown.`
- Missing metadata fields: `holdout_test_accuracy, holdout_test_f1_macro, runtime_seconds`
- This run is not report-grade, so use it for demo/exploration unless a full report-grade run is available.

## Previous Same-Mode Run Comparison

- Prior run: `historical_full_v4_signal_quality_ablation`
- Current run: `historical_full_v2_advanced_xgboost`
- Same comparable group: `False`
- Metric delta: `6.37` percentage points
- Runtime delta: `unknown`
- Metric interpretation: current run improved on the primary metric.
- Comparability warning: dataset, mode, tier, model, or split protocol differs. Treat the comparison as contextual only.

## Suggested Questions For AI Review

- Are this run and the previous same-mode run directly comparable?
- Did primary metric, holdout F1, holdout accuracy, or runtime materially change?
- Is the run quick-only exploration or a full report-grade candidate?
- Are there any leakage, split, dataset, or provenance risks to mention before reporting?
- What should be the next experiment step?
