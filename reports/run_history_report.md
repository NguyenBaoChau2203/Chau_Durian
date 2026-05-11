# Run History Report

Source: `experiments/run_history/index.csv` plus per-run `run.json` metadata when available.

## Scope

This report is generated from structured run-history metadata only. It does not read raw signal samples or raw CSV rows.

## Filters

- Mode: `all`
- Report-grade: `all`

## Latest Run

- Run ID: `20260511T192113_quick_be1cba0_web-quick-cuda`
- Mode: `quick`
- Git commit: `be1cba0`
- Best model: `XGBoost + SMOTE`
- Primary metric: `holdout_test_f1_macro` = `87.67`
- Holdout F1-macro: `87.67`
- Runtime seconds: `195.18`
- Report-grade: `False`
- Dataset signature: `processed-durian-features-v3-all-columns:50dd2ce06137`

> Warning: the latest run is not report-grade. Use it for demo/exploration unless a full report-grade run is available.

## Recent Runs

| Run | Mode | Commit | Best model | Metric | Runtime (s) | Report-grade | Dataset |
|---|---|---|---|---:|---:|---|---|
| `20260511T192113_quick_be1cba0_web-quick-cuda` | quick | `be1cba0` | XGBoost + SMOTE | 87.67 | 195.18 | False | `processed-durian-features-v3-all-columns:50dd2ce06137` |
| `20260511T191014_quick_be1cba0_web-quick-cuda` | quick | `be1cba0` | XGBoost + SMOTE | 87.67 | 211.85 | False | `processed-durian-features-v3-all-columns:50dd2ce06137` |
| `20260511T183723_full_c730511_smoke-full` | full | `c730511` | Random Forest + SMOTE | 53.21 | 8.06 | False | `processed-durian-features-v3-all-columns:50dd2ce06137` |
| `20260511T183701_quick_c730511_smoke-quick` | quick | `c730511` | Random Forest + SMOTE | 53.21 | 6.77 | False | `processed-durian-features-v3-all-columns:50dd2ce06137` |
| `historical_full_v2_advanced_xgboost` | full | `c730511` | XGBoost + SMOTE | 90.46 | - | False | `processed-durian-features-v3-all-columns:50dd2ce06137` |
| `historical_full_v4_signal_quality_ablation` | full | `c730511` | RandomForestClassifier | 84.09 | 337.2964 | False | `processed-durian-features-v3-all-columns:50dd2ce06137` |
| `historical_full_v4_signal_normalization_ablation` | full | `c730511` | RandomForestClassifier | 84.09 | 1373.1171 | False | `processed-durian-features-v3-all-columns:50dd2ce06137` |

## Latest Pair Comparison

- Prior run: `20260511T191014_quick_be1cba0_web-quick-cuda`
- Current run: `20260511T192113_quick_be1cba0_web-quick-cuda`
- Same comparable group: `True`
- Metric delta: `0.0`
- Runtime delta seconds: `-16.669999999999987`

## Report Guidance

- Quick runs are useful for demo and sanity checks, but they are not final report conclusions.
- Report-grade claims should come from full runs with complete audit metadata and resolved warnings.
- The pipeline has leakage guardrails in code paths, but this is not a proof of zero hidden dataset leakage.
