# DurianSoundAI — Code and Paper Submission

This branch/archive is a curated source snapshot for the DurianSoundAI research project. It contains project code, tests, experiment outputs, trained model artifacts, and the submitted AICON 2026 paper. Development-assistant configuration, review logs, caches, and raw research-library material are intentionally excluded.

## Scientific scope

- Classes: `unripe`, `mid_ripe`, and `ripe`.
- The current fallback `group_id` is derived from `source_file + source_column`.
- A group represents a signal group, not a verified physical fruit, device, recording session, operator, or location.
- Reported CV and holdout metrics are window-level unless a result explicitly states another aggregation unit.
- XGBoost + SMOTE is the best pipeline only among the models compared under the documented protocol.

## Included content

- `src/`: feature extraction, training, evaluation, and inference code.
- `tests/`: automated tests.
- `tools/`: local utilities and demo application.
- `configs/`: ML configuration files.
- `experiments/`: curated experiment outputs supporting the project.
- `models/`: trained artifacts and metadata.
- `paper_aicon2026/latex/`: LaTeX source and compiled paper.
- `paper_aicon2026/final_package/`: final paper package.

## Dataset

The large raw and processed datasets are not embedded in this source-only branch/archive. To rerun the pipeline, copy the original dataset into these Git-tracked paths:

```text
data/raw/
data/Processed/
```

The repository includes only `data/metadata/` templates and dataset notes. Acquisition metadata is unavailable unless supplied separately.

## Setup

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
```

## Canonical entry points

```bash
# Extract features
python src/features/extract_features_v3_all_columns.py

# Train and evaluate
python src/models/train_model_advanced.py --models rf,xgb --run-mode full

# Run the inference demonstration
python src/inference/predict_live_advanced.py

# Run tests
python -m pytest -q
```

The current primary files are:

- Feature extractor: `src/features/extract_features_v3_all_columns.py`
- Trainer: `src/models/train_model_advanced.py`
- Inference demo: `src/inference/predict_live_advanced.py`
- Manuscript: `paper_aicon2026/latex/main.tex`
- Compiled manuscript: `paper_aicon2026/latex/main.pdf`

## Model artifact safety

The `.pkl` files are included for the project demonstration. Python pickle/joblib artifacts can execute code when loaded; use only artifacts obtained from this trusted project snapshot.
