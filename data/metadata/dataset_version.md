# Dataset Version

## Version
- Dataset version: `v0.1-template`
- Update date: `YYYY-MM-DD`

## Current Pipeline Context
- Main processed feature file used by the advanced training script: `data/processed/durian_features_v3_all_columns.csv`.
- Current v3 feature extraction baseline: 2048-sample windows, DWT wavelet `db2`, max level `3`.
- Current label mapping in the v3 extractor: `0 = Xanh/unripe`, `1 = Chin/ripe`, `2 = Vua/mid_ripe`.

## Dataset Summary
- Number of raw recordings/files: `TBD`
- Number of `fruit_id` values: `TBD`
- Number of leakage groups (`group_id`): `TBD`
- Number of classes: `3` or `TBD if labels change`
- Classes: `unripe/Xanh`, `ripe/Chin`, `mid_ripe/Vua`

## Split and Cross-Validation Notes
- Prefer group-level train/test split and group-level cross-validation using `group_id`.
- If source metadata is available, `fruit_id` should be used to construct `group_id`; otherwise the current v3 fallback is `source_file + source_column`.
- Do not use windows from the same fruit, source file, or recording in both train and test folds.
- Window-level cross-validation can overestimate performance when multiple windows come from the same fruit or recording.
- Record any changes to labels, excluded files, class definitions, devices, or acquisition sessions in this file.
