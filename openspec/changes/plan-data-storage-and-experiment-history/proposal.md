## Why

The project has already pushed several large CSV files to GitHub, but many are above GitHub's recommended 50 MB size and future data growth can quickly hit the 100 MB hard limit. The team also needs a reliable experiment-history system because past model runs were not recorded with enough metrics, configuration, dataset version, and analysis for thesis/report comparison.

## What Changes

- Define a data artifact storage strategy so GitHub remains usable for code, specs, reports, and lightweight manifests while large raw/processed datasets and archives live in an external storage layer.
- Compare candidate storage approaches such as Git LFS, DVC with a remote, shared cloud drive, Hugging Face Datasets, and cloud object storage, then recommend the best fit for the current student/team workflow.
- Introduce an experiment run history structure with separate quick-run history, full-run history, and AI-assisted summary outputs.
- Require each model run to capture reproducibility metadata: dataset version, command/config, model parameters, metrics, confusion matrices, classification reports, feature importance, runtime, environment, output artifacts, warnings, and notes.
- Define an AI comparison summary workflow that compares the latest run against prior runs and highlights metric changes, reliability concerns, and report-ready findings.

## Capabilities

### New Capabilities
- `data-artifact-storage`: Stores and restores large datasets/artifacts outside normal Git history while keeping repo-local manifests and teammate setup instructions.
- `experiment-run-history`: Records quick and full model run outputs in a consistent folder structure with machine-readable metadata and report-friendly artifacts.
- `experiment-comparison-summary`: Produces AI-assisted comparisons between the latest model run and previous runs, including metric deltas, interpretation, and recommendations for thesis/report usage.

### Modified Capabilities
- None.

## Impact

- Affected files and folders: `.gitignore`, `data/`, `docs/`, `experiments/`, `models/`, `reports/`, `src/models/train_model_advanced.py`, experiment scripts, and possible helper scripts under `tools/`.
- External systems: GitHub repository size, team data sharing workflow, and whichever data storage backend is selected.
- Dependencies: may introduce DVC/Git LFS/storage SDKs for data artifacts and pandas/SQLite/DuckDB or JSON/CSV manifests for run indexing.
- Team workflow: contributors should clone a lightweight repo, restore data through documented commands/links, and compare model runs from structured history rather than scattered files.
