# Run Summary: 20260521T002320_quick_2903bab_web-quick_gpu

## Scope

This summary is generated from structured run-history data. It avoids raw CSV dumps and raw signal samples.

## Current Run

- Run ID: `20260521T002320_quick_2903bab_web-quick_gpu`
- Train profile: `quick_gpu`
- Speed mode: `quick`
- Device mode: `gpu`
- Selected models: `rf,xgb`
- XGBoost device: `cuda`
- Mode: `quick`
- Run tier: `quick`
- Git commit: `2903bab`
- Dataset signature: `processed-durian-features-v3-all-columns:50dd2ce06137`
- Split protocol: `group-aware-holdout-and-group-kfold-cv`
- Best model: `XGBoost + SMOTE`
- Holdout accuracy: `87.61`
- Holdout macro F1: `87.67`
- Runtime seconds: `173.06`
- Report-grade: `False`
- Warnings: `-`
- Notes: `Started from local web demo: Train nhanh GPU`

## Comparison

- [strict] Compared with `20260520T231404_quick_2903bab_web-quick_gpu`: primary metric delta `0.0000`.
- [contextual] Compared with `20260520T230903_quick_2903bab_web-quick_cpu`: primary metric delta `0.1100`. Not a confirmed improvement.
- [contextual] Compared with `20260520T231942_full_2903bab_web-full_cpu`: primary metric delta `0.1100`. Not a confirmed improvement.
- [contextual] Compared with `20260520T234658_full_2903bab_web-full_gpu`: primary metric delta `0.0000`. Not a confirmed improvement.
- [contextual] Compared with `20260521T001947_quick_2903bab_web-quick_cpu`: primary metric delta `0.1100`. Not a confirmed improvement.

## Report Guidance

This run is not report-grade. Use it for exploration or demo purposes unless the missing metadata is resolved.

Warning for reporting: 87.67% hiện tại đến từ quick GPU runs, chưa phải report-grade.
Pipeline note: the pipeline has guardrails chống leakage in the code path, but that does not imply zero risk.

## Next Steps

- Check per-class recall and confusion matrix before claiming improvement.
- Confirm the dataset signature, split protocol, and best model match any prior run used for comparison.
- Repeat promising quick runs as full runs before using them in the report.
