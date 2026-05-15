# Run Summary: 20260512T012012_full_3a4034e_web-full-cuda

## Scope

This summary is generated from structured run-history data. It avoids raw CSV dumps and raw signal samples.

## Current Run

- Mode: `full`
- Run tier: `full`
- Git commit: `3a4034e`
- Dataset signature: `processed-durian-features-v3-all-columns:50dd2ce06137`
- Best model: `XGBoost + SMOTE`
- Primary metric: `holdout_test_f1_macro` = `87.67`
- Holdout accuracy: `87.61`
- Holdout macro F1: `87.67`
- Runtime seconds: `1496.51`
- Report-grade: `True`

## Comparison

No directly comparable prior run was found with the same dataset signature and protocol.
Treat this run as a baseline candidate, not as a proven improvement.

## Report Guidance

This run is report-grade because it is a full run with complete audit metadata, dataset checksums, split protocol, and evaluation artifacts recorded.

Warning for reporting: 87.67% hiện tại đến từ quick GPU runs, chưa phải report-grade.
Pipeline note: the pipeline has guardrails chống leakage in the code path, but that does not imply zero risk.

## Next Steps

- Check per-class recall and confusion matrix before claiming improvement.
- Confirm the dataset signature, split protocol, and best model match any prior run used for comparison.
- Repeat promising quick runs as full runs before using them in the report.
