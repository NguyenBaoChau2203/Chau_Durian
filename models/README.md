# Models

Use this folder to organize saved model artifacts without mixing exploratory and final checkpoints.

- `checkpoints/` is for experimental models produced during iteration, including quick and smoke-test runs.
- `final/` is for selected models that are ready for academic reporting or deployment consideration.
- `model_registry.csv` tracks model versions, feature files, metrics, artifact paths, status, and notes.

Suggested status values: `draft`, `candidate`, `rejected`, `final`.

Do not treat a model as final until group-level leakage risk, class imbalance, holdout performance, and per-class metrics have been reviewed.
