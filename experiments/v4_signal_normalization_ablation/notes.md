# Notes - v4 signal normalization ablation

- Run date: 2026-05-11T02:39:21
- Main split: group-level 5-fold CV by `existing group_id from feature file`.
- Main model: RandomForestClassifier with balanced class weights.
- Metadata columns, including `clip_count` and `clip_ratio`, were not used as features.
- Canonical group-CV confusion matrix: `confusion_matrix_group_cv.png` (from the primary original-full configuration).
- Raw data files were read only; no raw CSV or v3 result was overwritten.
- Runtime: 1373.1 seconds.

## Metric summary

| Config | Features | F1-macro mean | Accuracy mean | Balanced accuracy mean | Delta F1 vs original |
|---|---:|---:|---:|---:|---:|
| Original full features | 69 | 0.8409 +/- 0.0124 | 0.8412 | 0.8405 | +0.0000 |
| Remove DC before features | 69 | 0.8401 +/- 0.0091 | 0.8404 | 0.8398 | -0.0008 |
| RMS normalization | 69 | 0.8054 +/- 0.0198 | 0.8035 | 0.8035 | -0.0355 |
| Peak normalization | 69 | 0.7979 +/- 0.0177 | 0.7959 | 0.7959 | -0.0430 |
| Drop scale-dependent features | 23 | 0.7796 +/- 0.0194 | 0.7774 | 0.7775 | -0.0613 |

## Quick interpretation

- Best group-level CV F1-macro: `Original full features` at `0.8409`.
- Drop scale-dependent features delta vs original: `-0.0613` F1-macro.
- Khi bỏ các feature phụ thuộc thang đo, F1-macro giảm hơn 5 điểm phần trăm so với feature gốc. Đây là tín hiệu cần thận trọng: mô hình có thể đang dựa đáng kể vào biên độ/năng lượng tuyệt đối.
- Confusion matrices and feature-importance tables were generated per configuration.

## Caveats

- This is still cross-validation over current signals, not an independent fruit/session test set.
- `RMS normalization` and `peak normalization` normalize each window independently, so they test gain/force sensitivity at window level.
- The drop-feature config is intentionally stricter than dropping only `*_Energy` and `*_RMS`; it also removes other scale-dependent amplitude statistics.
