## Why

The current training workflow uses `StratifiedKFold` together with preprocessing and SMOTE inside model pipelines, which is good for avoiding classic fold leakage. However, the dataset contains repeated windows from the same `source_file` / `group_id`, so a plain stratified split can still leak signal across folds through related samples. This change formalizes a safer cross-validation strategy and reduces overly optimistic validation scores.

## What Changes

- Switch evaluation splits to a group-aware fold strategy so windows from the same source do not appear in both train and validation folds.
- Keep feature scaling and SMOTE inside `imblearn.pipeline.Pipeline` so they are fit only on the training portion of each fold.
- Preserve the current model comparison workflow while updating the CV driver to use the new leakage-safe split logic.
- Update training metadata and experiment notes to reflect the new evaluation protocol.

## Capabilities

### New Capabilities
- `cv-leakage-safe-training`: evaluate models with group-aware cross-validation and fold-local preprocessing/oversampling.

### Modified Capabilities
- None.

## Impact

- Affected code: `src/models/train_model_advanced.py` and related experiment scripts.
- Dependencies: may require `StratifiedGroupKFold` or `GroupKFold` from scikit-learn, plus `imblearn.pipeline` for sampler-safe pipelines.
- Systems: training metrics, experiment outputs, and any downstream comparisons that rely on validation scores.
