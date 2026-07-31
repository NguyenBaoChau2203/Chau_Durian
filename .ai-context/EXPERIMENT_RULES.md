# Experiment Rules

These rules protect the Durian ripeness research pipeline from data leakage and make results easier to reproduce.

## Current Main Pipeline
- Treat the current main pipeline as the existing v3/v4 leakage-aware flow centered on `src/features/extract_features_v3_all_columns.py` and `src/models/train_model_advanced.py`.
- The current v3 feature extractor uses non-overlapping 2048-sample windows, DWT wavelet `db2`, max level `3`, and writes `data/Processed/durian_features_v3_all_columns.csv`.
- Current v3 labels are numeric: `0 = Xanh/unripe`, `1 = Chin/ripe`, `2 = Vua/mid_ripe`.
- Do not rewrite the main algorithm or move raw data files as part of routine experiment setup.

## Data Leakage Guardrails
- Main evaluation should use group-level cross-validation or group-aware holdout split using `group_id`.
- If verified source metadata exists, prefer constructing `group_id` from `fruit_id`; otherwise the current v3 fallback `source_file + source_column` is acceptable only for unseen-signal-group conclusions.
- Windows sharing the same `group_id` must never cross a split. The current fallback does not separate physical fruits, files, devices, sessions, operators, or locations.
- Do not select a model, hyperparameter set, or random seed by the repeatedly inspected holdout. Use training-only group-aware CV and document historical holdout reuse.
- Never include metadata or target columns in the feature matrix `X`.
- Forbidden columns for `X`: `label`, `source_file`, `source_column`, `group_id`, `fruit_id`, `recording_id`, `raw_label`, `window_id`, `start_sample`, `end_sample`, `clip_count`, `clip_ratio`.
- Acoustic feature columns in the current advanced trainer are whitelisted by prefixes: `Raw_`, `L1_`, `L2_`, `L3_`.

## Metrics
- Main metric: macro-F1.
- Secondary metrics: accuracy, per-class precision, per-class recall, per-class F1, and confusion matrix.
- Always inspect class imbalance before making a strong conclusion.

## Required Experiment Artifacts
Every experiment should save:
- A resolved configuration snapshot, including the random seed and exact split definition.
- `results.csv` with fold-level and summary metrics.
- `classification_report.csv` when labels and predictions are available.
- `confusion_matrix.png` when plotting is available.
- `fold_assignments.csv`, feature schema, dependency versions, dataset checksum, and model checksum for report-grade runs.
- `notes.md` describing goal, hypothesis, observations, anomalies, conclusion, and next action.

## Conclusion Guardrail
Do not conclude that a model is good before checking leakage risk, class imbalance, group split validity, and per-class performance.
