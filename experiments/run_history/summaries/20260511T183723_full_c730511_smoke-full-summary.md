# Run Summary: 20260511T183723_full_c730511_smoke-full

## Scope

This summary uses structured metrics and metadata only. It does not include raw CSV rows or raw signal samples.

## Current Run

- Mode: `full`
- Git commit: `c730511`
- Dataset signature: `processed-durian-features-v3-all-columns:50dd2ce06137`
- Best model: `Random Forest + SMOTE`
- Primary metric: `holdout_test_f1_macro` = `53.21`
- Holdout accuracy: `62.85`
- Holdout macro F1: `53.21`

## Comparison

Compared against `historical_full_v4_signal_normalization_ablation`, the primary metric regressed by `-30.8800` percentage points.
Previous primary value: `84.09`.
Comparability note: the best model differs from the prior run, so treat this as a model/protocol comparison rather than a same-model rerun.

## Report Guidance

This run is a smoke test and is not report-grade. Use it only to validate run-history plumbing.

## Next Steps

- Check per-class recall and confusion matrix before claiming improvement.
- Confirm the dataset checksum and evaluation protocol match any prior run used for comparison.
- If this is a promising quick run, repeat it as a full run before using it in the report.
