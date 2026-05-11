# Run Summary: historical_full_v2_advanced_xgboost

## Scope

This summary uses structured metrics and metadata only. It does not include raw CSV rows or raw signal samples.

## Current Run

- Mode: `full`
- Git commit: `c730511`
- Dataset signature: `processed-durian-features-v3-all-columns:50dd2ce06137`
- Best model: `XGBoost + SMOTE`
- Primary metric: `cv_f1_macro_mean` = `90.46`
- Holdout accuracy: `None`
- Holdout macro F1: `None`

## Comparison

Compared against `historical_full_v4_signal_normalization_ablation`, the primary metric improved by `89.6191` percentage points.
Previous primary value: `0.8409`.
Comparability note: the best model differs from the prior run, so treat this as a model/protocol comparison rather than a same-model rerun.

## Report Guidance

This run is not automatically report-grade. Use it for exploration unless the missing metadata is resolved.

## Next Steps

- Check per-class recall and confusion matrix before claiming improvement.
- Confirm the dataset checksum and evaluation protocol match any prior run used for comparison.
- If this is a promising quick run, repeat it as a full run before using it in the report.
