# Run Summary: 20260512T020016_quick_3a4034e_web-quick-cpu

## Scope

This summary is generated from structured run-history data. It avoids raw CSV dumps and raw signal samples.

## Current Run

- Mode: `quick`
- Run tier: `quick`
- Git commit: `3a4034e`
- Dataset signature: `processed-durian-features-v3-all-columns:50dd2ce06137`
- Best model: `XGBoost + SMOTE`
- Primary metric: `holdout_test_f1_macro` = `87.56`
- Holdout accuracy: `87.5`
- Holdout macro F1: `87.56`
- Runtime seconds: `189.31`
- Report-grade: `False`

## Comparison

Compared against `20260512T015622_quick_3a4034e_web-quick-cuda`, the primary metric regressed by `-0.1100` points.
Previous primary value: `87.67`.

## Report Guidance

This run is not report-grade. Use it for exploration or demo purposes unless the missing metadata is resolved.

Warning for reporting: 87.67% hiện tại đến từ quick GPU runs, chưa phải report-grade.
Pipeline note: the pipeline has guardrails chống leakage in the code path, but that does not imply zero risk.

## Next Steps

- Check per-class recall and confusion matrix before claiming improvement.
- Confirm the dataset signature, split protocol, and best model match any prior run used for comparison.
- Repeat promising quick runs as full runs before using them in the report.
