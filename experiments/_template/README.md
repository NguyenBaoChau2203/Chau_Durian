# Experiment Template

Use this folder as a safe starting point for a new experiment. It is intentionally a wrapper/template and does not replace the current pipeline.

1. Copy `experiments/_template/` to a dated folder, for example `experiments/2026-05-17_xgboost_group_cv/`.
2. Edit `config.yaml` with the dataset version, feature file, model, cross-validation, and output paths.
3. Prefer the existing pipeline scripts first:
   - Feature extraction: `src/features/extract_features_v3_all_columns.py`
   - Leakage-aware training: `src/models/train_model_advanced.py`
4. Use `run.py` only as experiment-specific glue code if needed. Avoid changing the main scripts unless the experiment requires it.
5. Save outputs as `results.csv`, `classification_report.csv`, figures under `figures/`, and notes in `notes.md`.
6. Add a row to `models/model_registry.csv` if the experiment saves a model artifact.
