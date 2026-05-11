# QUICK Run History Index

Generated at: `2026-05-12T00:23:32` local machine time.

Mode folder: `reports/run_history/quick`
Latest report: `reports/run_history/quick/latest.md`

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
| `20260511T192113_quick_be1cba0_web-quick-cuda` | 2026-05-11T19:24:28 | quick | `be1cba0` | XGBoost + SMOTE | 87.67 | 87.67 | 195.18s (3m 15s) | False | `processed-durian-features-v3-all-columns:50dd2ce06137` | `reports/run_history/quick/20260511T192113_quick_be1cba0_web-quick-cuda.md` |
| `20260511T191014_quick_be1cba0_web-quick-cuda` | 2026-05-11T19:13:45 | quick | `be1cba0` | XGBoost + SMOTE | 87.67 | 87.67 | 211.85s (3m 32s) | False | `processed-durian-features-v3-all-columns:50dd2ce06137` | `reports/run_history/quick/20260511T191014_quick_be1cba0_web-quick-cuda.md` |
| `20260511T183701_quick_c730511_smoke-quick` | 2026-05-11T18:37:08 | quick | `c730511` | Random Forest + SMOTE | 53.21 | 53.21 | 6.77s | False | `processed-durian-features-v3-all-columns:50dd2ce06137` | `reports/run_history/quick/20260511T183701_quick_c730511_smoke-quick.md` |

## Latest Same-Mode Pair Comparison

- Prior run: `20260511T191014_quick_be1cba0_web-quick-cuda`
- Current run: `20260511T192113_quick_be1cba0_web-quick-cuda`
- Same comparable group: `True`
- Metric delta: `0.00` percentage points
- Runtime delta: `-16.67s`
- Runtime interpretation: current run was faster by `16.67s`.
- Metric interpretation: current run matched the prior primary metric.
