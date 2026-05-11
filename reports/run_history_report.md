# Run History Report

Generated at: `2026-05-12T00:23:32` local machine time.

Source: `experiments/run_history/index.csv` plus per-run `run.json` metadata when available.

## Scope

This report is generated from structured run-history metadata only. It does not read raw signal samples or raw CSV rows.

## How To Read This Report

- `quick` means a fast exploration/demo run. Do not use it as the final report conclusion.
- `full` means a complete training run and can become a report-grade candidate.
- `report-grade` means the run has enough audit metadata, dataset provenance, and warnings review for formal reporting.
- `Holdout F1-macro` is the most useful single score here because it balances performance across classes.
- `Dataset signature` is the fingerprint proving which processed dataset produced the result.
- Same-mode comparisons are safer than mixing quick and full runs.

## Report File Structure

- Master report: `reports/run_history_report.md`
- Quick report index: `reports/run_history/quick/index.md`
- Full report index: `reports/run_history/full/index.md`
- Per-run reports: `reports/run_history/<mode>/<run_id>.md`

## Filters

- Mode: `all`
- Report-grade: `all`
- Completed runs included: `7`

## Latest Run Detail

### Identity

- Run ID: `20260511T192113_quick_be1cba0_web-quick-cuda`
- Mode / tier: `quick` / `quick`
- Status: `completed`
- Report-grade: `False`
- Git commit: `be1cba0`
- Notes: Started from local web demo: Train nhanh GPU

### Timing

- Started at: `2026-05-11T19:21:13`
- Finished at: `2026-05-11T19:24:28`
- Runtime: `195.18s (3m 15s)`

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
| Runtime | `runtime_seconds` | 195.18s (3m 15s) | Wall-clock training time recorded for this run. |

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
| `run_metrics` | `experiments/run_history/quick/20260511T192113_quick_be1cba0_web-quick-cuda/metrics_summary.csv` |
| `run_json` | `experiments/run_history/quick/20260511T192113_quick_be1cba0_web-quick-cuda/run.json` |

### Warnings And Audit Notes

- No run warnings were recorded.
- No missing metadata fields were recorded.
- This run is not report-grade, so use it for demo/exploration unless a full report-grade run is available.

## Recent Runs

| Run | Finished at | Mode | Commit | Best model | Primary metric | Holdout F1 | Runtime | Report-grade | Dataset | Run report |
|---|---|---|---|---|---:|---:|---:|---|---|---|
| `20260511T192113_quick_be1cba0_web-quick-cuda` | 2026-05-11T19:24:28 | quick | `be1cba0` | XGBoost + SMOTE | 87.67 | 87.67 | 195.18s (3m 15s) | False | `processed-durian-features-v3-all-columns:50dd2ce06137` | `reports/run_history/quick/20260511T192113_quick_be1cba0_web-quick-cuda.md` |
| `20260511T191014_quick_be1cba0_web-quick-cuda` | 2026-05-11T19:13:45 | quick | `be1cba0` | XGBoost + SMOTE | 87.67 | 87.67 | 211.85s (3m 32s) | False | `processed-durian-features-v3-all-columns:50dd2ce06137` | `reports/run_history/quick/20260511T191014_quick_be1cba0_web-quick-cuda.md` |
| `20260511T183723_full_c730511_smoke-full` | 2026-05-11T18:37:31 | full | `c730511` | Random Forest + SMOTE | 53.21 | 53.21 | 8.06s | False | `processed-durian-features-v3-all-columns:50dd2ce06137` | `reports/run_history/full/20260511T183723_full_c730511_smoke-full.md` |
| `20260511T183701_quick_c730511_smoke-quick` | 2026-05-11T18:37:08 | quick | `c730511` | Random Forest + SMOTE | 53.21 | 53.21 | 6.77s | False | `processed-durian-features-v3-all-columns:50dd2ce06137` | `reports/run_history/quick/20260511T183701_quick_c730511_smoke-quick.md` |
| `historical_full_v2_advanced_xgboost` | 2026-05-11T18:26:37 | full | `c730511` | XGBoost + SMOTE | 90.46 | - | - | False | `processed-durian-features-v3-all-columns:50dd2ce06137` | `reports/run_history/full/historical_full_v2_advanced_xgboost.md` |
| `historical_full_v4_signal_quality_ablation` | 2026-05-11T18:26:37 | full | `c730511` | RandomForestClassifier | 84.09 | - | 337.30s (5m 37s) | False | `processed-durian-features-v3-all-columns:50dd2ce06137` | `reports/run_history/full/historical_full_v4_signal_quality_ablation.md` |
| `historical_full_v4_signal_normalization_ablation` | 2026-05-11T18:26:37 | full | `c730511` | RandomForestClassifier | 84.09 | - | 1373.12s (22m 53s) | False | `processed-durian-features-v3-all-columns:50dd2ce06137` | `reports/run_history/full/historical_full_v4_signal_normalization_ablation.md` |

## Latest Same-Mode Pair Comparison

- Prior run: `20260511T191014_quick_be1cba0_web-quick-cuda`
- Current run: `20260511T192113_quick_be1cba0_web-quick-cuda`
- Same comparable group: `True`
- Metric delta: `0.00` percentage points
- Runtime delta: `-16.67s`
- Runtime interpretation: current run was faster by `16.67s`.
- Metric interpretation: current run matched the prior primary metric.

## Report Guidance

- Quick runs are useful for demo and sanity checks, but they are not final report conclusions.
- Full runs are the right candidates for report-grade claims, but still require complete metadata and warning review.
- Report-grade claims should come from full runs with complete audit metadata and resolved warnings.
- The pipeline has leakage guardrails in code paths, but this is not a proof of zero hidden dataset leakage.
- When presenting to an instructor, cite the run ID, mode, dataset signature, git commit, and whether the run is report-grade.
