# Run Report: 20260511T183723_full_c730511_smoke-full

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

- Run ID: `20260511T183723_full_c730511_smoke-full`
- Mode / tier: `full` / `full`
- Status: `completed`
- Report-grade: `False`
- Git commit: `c730511`
- Notes: Smoke test full run-history validation

### Timing

- Started at: `2026-05-11T18:37:23`
- Finished at: `2026-05-11T18:37:31`
- Runtime: `8.06s`

### Training Setup

- Best model: `Random Forest + SMOTE`
- Selected models: `rf`
- XGBoost device: `cpu`
- CV folds: `2`
- Random state: `42`
- Holdout test size: `0.2`
- Smoke test: `True`
- Python: `3.14.4`
- Platform: `Windows-11-10.0.26200-SP0`

### Metrics

| Item | Field | Value | Meaning |
|---|---|---:|---|
| Primary metric | `holdout_test_f1_macro` | 53.21 | Main score used to rank this run. |
| CV accuracy mean | `cv_accuracy_mean` | 38.57 | Average accuracy across cross-validation folds. |
| CV F1-macro mean | `cv_f1_macro_mean` | 35.09 | Average macro F1 across cross-validation folds. |
| CV predict accuracy | `cv_predict_accuracy` | 38.89 | Out-of-fold prediction accuracy used for audit. |
| CV predict F1-macro | `cv_predict_f1_macro` | 34.38 | Out-of-fold macro F1 used for audit. |
| Holdout accuracy | `holdout_test_accuracy` | 62.85 | Accuracy on the held-out group split. |
| Holdout F1-macro | `holdout_test_f1_macro` | 53.21 | Balanced F1 across classes on the held-out group split. |
| Runtime | `runtime_seconds` | 8.06s | Wall-clock training time recorded for this run. |

### Data Volume

| Item | Value |
|---|---:|
| Total samples | 1152 |
| Train samples | 864 |
| Test samples | 288 |
| Total groups | 12 |
| Train groups | 9 |
| Test groups | 3 |

### Dataset Provenance

- Dataset signature: `processed-durian-features-v3-all-columns:50dd2ce06137`

| Artifact | Local path | Size | SHA256 |
|---|---|---:|---|
| `processed-durian-features-v3-all-columns` | `data/processed/durian_features_v3_all_columns.csv` | 69.53 MB | `50dd2ce061374aa58936dfece26e2a2a26b3581b5a863da27093b19d50f52c58` |

### Command

```powershell
python.exe src\models\train_model_advanced.py --models rf --run-mode full --smoke-test --smoke-groups-per-label 4 --experiment-slug smoke-full --run-note Smoke test full run-history validation
```

### Output Artifacts

| Artifact | Path |
|---|---|
| `model_path` | `experiments/run_history/full/20260511T183723_full_c730511_smoke-full/artifacts/models/best_durian_model_advanced.pkl` |
| `metadata_path` | `experiments/run_history/full/20260511T183723_full_c730511_smoke-full/artifacts/models/training_metadata.json` |
| `model_comparison_plot` | `experiments/run_history/full/20260511T183723_full_c730511_smoke-full/artifacts/figures/model_comparison.png` |
| `confusion_matrix_cv_plot` | `experiments/run_history/full/20260511T183723_full_c730511_smoke-full/artifacts/figures/confusion_matrix_cv_advanced.png` |
| `confusion_matrix_holdout_plot` | `experiments/run_history/full/20260511T183723_full_c730511_smoke-full/artifacts/figures/confusion_matrix_holdout_test.png` |
| `feature_importance_plot` | `experiments/run_history/full/20260511T183723_full_c730511_smoke-full/artifacts/figures/feature_importance.png` |
| `run_metrics` | `experiments/run_history/full/20260511T183723_full_c730511_smoke-full/metrics_summary.csv` |
| `run_json` | `experiments/run_history/full/20260511T183723_full_c730511_smoke-full/run.json` |

### Warnings And Audit Notes

- No run warnings were recorded.
- No missing metadata fields were recorded.
- This run is not report-grade, so use it for demo/exploration unless a full report-grade run is available.

## Previous Same-Mode Run Comparison

- Prior run: `historical_full_v2_advanced_xgboost`
- Current run: `20260511T183723_full_c730511_smoke-full`
- Same comparable group: `False`
- Metric delta: `-37.25` percentage points
- Runtime delta: `unknown`
- Metric interpretation: current run regressed on the primary metric.
- Comparability warning: dataset, mode, tier, model, or split protocol differs. Treat the comparison as contextual only.

## Suggested Questions For AI Review

- Are this run and the previous same-mode run directly comparable?
- Did primary metric, holdout F1, holdout accuracy, or runtime materially change?
- Is the run quick-only exploration or a full report-grade candidate?
- Are there any leakage, split, dataset, or provenance risks to mention before reporting?
- What should be the next experiment step?
