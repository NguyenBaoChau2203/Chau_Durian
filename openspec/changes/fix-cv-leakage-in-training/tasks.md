## 1. CV split hardening

- [x] 1.1 Identify the canonical grouping column for fold isolation (`group_id` or `source_file`)
- [x] 1.2 Replace plain `StratifiedKFold` evaluation with `StratifiedGroupKFold` when available, otherwise `GroupKFold`
- [x] 1.3 Update `cross_validate` and `cross_val_predict` calls to pass `groups` explicitly

## 2. Leakage-safe preprocessing pipeline

- [x] 2.1 Ensure every oversampled model uses `imblearn.pipeline.Pipeline`
- [x] 2.2 Keep `StandardScaler` inside the pipeline before SMOTE and the classifier
- [x] 2.3 Verify no scaler or sampler is fit outside the CV loop

## 3. Validation and reporting

- [x] 3.1 Regenerate metrics and confusion matrices using the new group-aware evaluation
- [x] 3.2 Update training metadata and notes to document the evaluation protocol change
- [x] 3.3 Sanity-check fold label distribution and group separation after the change
