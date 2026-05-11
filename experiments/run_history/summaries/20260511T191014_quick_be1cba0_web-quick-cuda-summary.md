# Run Summary: 20260511T191014_quick_be1cba0_web-quick-cuda

## Scope

This summary uses structured metrics and metadata only. It does not include raw CSV rows or raw signal samples.

## Current Run

- Mode: `quick`
- Git commit: `be1cba0`
- Dataset signature: `processed-durian-features-v3-all-columns:50dd2ce06137`
- Best model: `XGBoost + SMOTE`
- Primary metric: `holdout_test_f1_macro` = `87.67`
- Holdout accuracy: `87.61`
- Holdout macro F1: `87.67`

## Comparison

Compared against `20260511T183701_quick_c730511_smoke-quick`, the primary metric improved by `34.4600` percentage points.
Previous primary value: `53.21`.
Comparability note: the best model differs from the prior run, so treat this as a model/protocol comparison rather than a same-model rerun.

## Report Guidance

This run is not automatically report-grade. Use it for exploration unless the missing metadata is resolved.

## Next Steps

- Check per-class recall and confusion matrix before claiming improvement.
- Confirm the dataset checksum and evaluation protocol match any prior run used for comparison.
- If this is a promising quick run, repeat it as a full run before using it in the report.
