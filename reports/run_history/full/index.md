# FULL Run History Index

Generated at: `2026-05-12T00:23:32` local machine time.

Mode folder: `reports/run_history/full`
Latest report: `reports/run_history/full/latest.md`

## How To Read This Report

- `quick` means a fast exploration/demo run. Do not use it as the final report conclusion.
- `full` means a complete training run and can become a report-grade candidate.
- `report-grade` means the run has enough audit metadata, dataset provenance, and warnings review for formal reporting.
- `Holdout F1-macro` is the most useful single score here because it balances performance across classes.
- `Dataset signature` is the fingerprint proving which processed dataset produced the result.
- Same-mode comparisons are safer than mixing quick and full runs.

## Runs

| Run | Finished at | Mode | Commit | Best model | Primary metric | Holdout F1 | Runtime | Report-grade | Dataset | Run report |
|---|---|---|---|---|---:|---:|---:|---|---|---|
| `20260511T183723_full_c730511_smoke-full` | 2026-05-11T18:37:31 | full | `c730511` | Random Forest + SMOTE | 53.21 | 53.21 | 8.06s | False | `processed-durian-features-v3-all-columns:50dd2ce06137` | `reports/run_history/full/20260511T183723_full_c730511_smoke-full.md` |
| `historical_full_v2_advanced_xgboost` | 2026-05-11T18:26:37 | full | `c730511` | XGBoost + SMOTE | 90.46 | - | - | False | `processed-durian-features-v3-all-columns:50dd2ce06137` | `reports/run_history/full/historical_full_v2_advanced_xgboost.md` |
| `historical_full_v4_signal_quality_ablation` | 2026-05-11T18:26:37 | full | `c730511` | RandomForestClassifier | 84.09 | - | 337.30s (5m 37s) | False | `processed-durian-features-v3-all-columns:50dd2ce06137` | `reports/run_history/full/historical_full_v4_signal_quality_ablation.md` |
| `historical_full_v4_signal_normalization_ablation` | 2026-05-11T18:26:37 | full | `c730511` | RandomForestClassifier | 84.09 | - | 1373.12s (22m 53s) | False | `processed-durian-features-v3-all-columns:50dd2ce06137` | `reports/run_history/full/historical_full_v4_signal_normalization_ablation.md` |

## Latest Same-Mode Pair Comparison

- Prior run: `historical_full_v2_advanced_xgboost`
- Current run: `20260511T183723_full_c730511_smoke-full`
- Same comparable group: `False`
- Metric delta: `-37.25` percentage points
- Runtime delta: `unknown`
- Metric interpretation: current run regressed on the primary metric.
- Comparability warning: dataset, mode, tier, model, or split protocol differs. Treat the comparison as contextual only.
