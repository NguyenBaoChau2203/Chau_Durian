# Notes - v4 signal quality clipping ablation

- Run date: 2026-05-12T00:48:50
- Main split: group-level 5-fold CV by `existing group_id from feature file`.
- Main model: RandomForestClassifier with balanced class weights.
- Raw CSV files were not read or modified by this script.
- Base feature file was read from `data/processed/durian_features_v3_all_columns.csv`.
- `clip_count`, `clip_ratio`, source metadata, and group metadata were excluded from X except for the diagnostic binary flag in config 03.
- Canonical group-CV confusion matrix: `confusion_matrix_group_cv.png` (from the all-windows primary configuration).
- High clipping threshold: clip_ratio > 5%.
- Runtime: 501.3 seconds.

## Clipping by class

- Xanh: clip_ratio=0.2017%, windows >5%=252/17280 (1.46%), p95_window_clip_ratio=0.0000%.
- Chin: clip_ratio=2.6092%, windows >5%=2266/17280 (13.11%), p95_window_clip_ratio=23.2910%.
- Vua: clip_ratio=1.6433%, windows >5%=1739/17760 (9.79%), p95_window_clip_ratio=16.0156%.

Quick read:

- Highest sample clip ratio: Chin at 2.6092%.
- Lowest sample clip ratio: Xanh at 0.2017%.
- Most high-clipping windows: Chin at 13.11%.

## Metric summary

| Config | Windows | Features | F1-macro mean | Accuracy mean | Balanced accuracy mean | Delta F1 vs all |
|---|---:|---:|---:|---:|---:|---:|
| All windows | 52320 | 69 | 0.8409 +/- 0.0124 | 0.8412 | 0.8405 | +0.0000 |
| Drop clip_ratio > 5% | 48063 | 69 | 0.8327 +/- 0.0120 | 0.8324 | 0.8323 | -0.0081 |
| Keep + high-clip flag | 52320 | 70 | 0.8412 +/- 0.0115 | 0.8415 | 0.8408 | +0.0003 |

## Class metric deltas

- Drop clip_ratio > 5% / Xanh: F1=0.7948 (delta +0.0037), recall_delta=+0.0066.
- Drop clip_ratio > 5% / Chin: F1=0.7805 (delta -0.0222), recall_delta=-0.0232.
- Drop clip_ratio > 5% / Vua: F1=0.9230 (delta -0.0061), recall_delta=-0.0077.
- Keep + high-clip flag / Xanh: F1=0.7920 (delta +0.0009), recall_delta=+0.0011.
- Keep + high-clip flag / Chin: F1=0.8037 (delta +0.0010), recall_delta=+0.0010.
- Keep + high-clip flag / Vua: F1=0.9281 (delta -0.0010), recall_delta=-0.0012.

## Interpretation

- Drop high clipping delta vs all windows: -0.0081 F1-macro. Dropping high-clipping windows changes the main metric only slightly.
- Keep + high-clip flag delta vs all windows: +0.0003 F1-macro. The high-clip flag does not materially improve the main metric in this run.
- Because clipping is uneven by class, it remains a data-quality risk even if filtering does not improve CV.
- Treat results as group-level CV on the current signals, not as an independent fruit/session test.
