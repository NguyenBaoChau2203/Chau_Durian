# Run Summary: 20260526T225544_full_52bce1c_web-full_gpu

## Scope

This summary is generated from structured run-history data. It avoids raw CSV dumps and raw signal samples.

## Current Run

- Run ID: `20260526T225544_full_52bce1c_web-full_gpu`
- Train profile: `full_gpu`
- Speed mode: `full`
- Device mode: `gpu`
- Selected models: `rf,svm,xgb`
- XGBoost device: `cuda`
- Mode: `full`
- Run tier: `full`
- Git commit: `52bce1c`
- Dataset signature: `processed-durian-features-v3-all-columns:50dd2ce06137`
- Split protocol: `group-aware-holdout-and-group-kfold-cv`
- Best model: `XGBoost + SMOTE`
- Holdout accuracy: `87.61`
- Holdout macro F1: `87.67`
- Runtime seconds: `1577.12`
- Report-grade: `True`
- Warnings: `-`
- Notes: `Started from local web demo: Train full GPU`

## Comparison

- [strict] Compared with `20260520T234658_full_2903bab_web-full_gpu`: primary metric delta `0.0000`.
- [strict] Compared with `20260526T205146_full_52bce1c_web-full_gpu`: primary metric delta `0.0000`.
- [strict] Compared with `20260526T212433_full_52bce1c_web-full_gpu`: primary metric delta `0.0000`.
- [strict] Compared with `20260526T215342_full_52bce1c_web-full_gpu`: primary metric delta `0.0000`.
- [strict] Compared with `20260526T222100_full_52bce1c_web-full_gpu`: primary metric delta `0.0000`.
- [contextual] Compared with `20260520T230903_quick_2903bab_web-quick_cpu`: primary metric delta `0.1100`. Not a confirmed improvement.
- [contextual] Compared with `20260520T231404_quick_2903bab_web-quick_gpu`: primary metric delta `0.0000`. Not a confirmed improvement.
- [contextual] Compared with `20260520T231942_full_2903bab_web-full_cpu`: primary metric delta `0.1100`. Not a confirmed improvement.
- [contextual] Compared with `20260521T001947_quick_2903bab_web-quick_cpu`: primary metric delta `0.1100`. Not a confirmed improvement.
- [contextual] Compared with `20260521T002320_quick_2903bab_web-quick_gpu`: primary metric delta `0.0000`. Not a confirmed improvement.

## Report Guidance

This run is report-grade because it is a full run with complete audit metadata, dataset checksums, split protocol, and evaluation artifacts recorded.

Warning for reporting: 87.67% hiện tại đến từ quick GPU runs, chưa phải report-grade.
Pipeline note: the pipeline has guardrails chống leakage in the code path, but that does not imply zero risk.

## Next Steps

- Check per-class recall and confusion matrix before claiming improvement.
- Confirm the dataset signature, split protocol, and best model match any prior run used for comparison.
- Repeat promising quick runs as full runs before using them in the report.
