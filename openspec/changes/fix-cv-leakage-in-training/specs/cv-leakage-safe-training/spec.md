## ADDED Requirements

### Requirement: Group-aware cross-validation for training evaluation
The training system MUST evaluate models using group-aware cross-validation so that samples from the same logical source group do not appear in both training and validation folds.

#### Scenario: Same source group stays in one fold
- **WHEN** the dataset contains multiple windows from the same `group_id` or equivalent source grouping
- **THEN** all windows from that group MUST be assigned to the same fold during cross-validation

#### Scenario: Fold assignment preserves evaluation integrity
- **WHEN** cross-validation metrics are computed
- **THEN** validation rows MUST be drawn only from groups not present in the corresponding training split

### Requirement: Fold-local preprocessing and oversampling
The training system MUST apply feature scaling and optional synthetic oversampling only within the training portion of each fold.

#### Scenario: Scaler is trained only on fold training data
- **WHEN** a fold is fit
- **THEN** the feature scaler MUST be fit using only the training split for that fold

#### Scenario: SMOTE is applied only on fold training data
- **WHEN** oversampling is enabled for a model
- **THEN** SMOTE MUST resample only the training split for that fold before model fitting

### Requirement: Pipeline-based estimator construction
The training system MUST construct estimators using `imblearn.pipeline.Pipeline` when oversampling is enabled so that preprocessing and resampling remain leakage-safe under cross-validation.

#### Scenario: Pipeline contains scaler, sampler, and classifier
- **WHEN** a model uses oversampling
- **THEN** the estimator MUST include the scaler, sampler, and classifier in a single `imblearn.pipeline.Pipeline`

#### Scenario: Cross-validation uses pipeline directly
- **WHEN** cross-validation runs
- **THEN** the pipeline object MUST be passed directly to the CV helper without pre-fitting the scaler or sampler
