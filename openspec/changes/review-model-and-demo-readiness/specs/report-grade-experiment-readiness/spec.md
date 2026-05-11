## ADDED Requirements

### Requirement: report-grade classification
The system MUST classify each experiment run as one of `smoke`, `quick`, `full`, or `report-grade` based on the completeness of its metadata, split protocol, artifact set, and validation outputs.

#### Scenario: full run becomes report-grade only when complete
- **WHEN** a run uses the intended full evaluation protocol and all required metadata and artifacts are present
- **THEN** the system SHALL mark the run as `report-grade`

#### Scenario: incomplete run remains non-report-grade
- **WHEN** a run is missing required metadata, dataset signature, or validation outputs
- **THEN** the system SHALL keep the run in a non-report-grade state

### Requirement: group-aware validation
The system MUST use group-aware validation for both cross-validation and holdout evaluation when group identifiers are available.

#### Scenario: group identifiers are present
- **WHEN** the dataset contains `group_id` or an equivalent group field
- **THEN** the system SHALL use group-aware splitting so that a group cannot appear in both train and test partitions

#### Scenario: group integrity violation is detected
- **WHEN** a split candidate would place the same group in both train and test
- **THEN** the system SHALL reject the split and raise an error or equivalent blocking condition

### Requirement: leakage-safe oversampling
The system MUST apply oversampling only inside the training side of each validation fold and MUST NOT oversample the full dataset before splitting.

#### Scenario: SMOTE is enabled
- **WHEN** SMOTE is used for an experiment
- **THEN** the system SHALL place SMOTE inside the training pipeline so that synthetic samples are created only from training data in that fold

#### Scenario: oversampling would occur before split
- **WHEN** oversampling would be applied to the full dataset prior to cross-validation or holdout splitting
- **THEN** the system SHALL block the run or mark it invalid for report-grade use

### Requirement: required audit metadata
The system MUST store enough metadata to reconstruct a run decision and its evaluation context.

#### Scenario: a run finishes successfully
- **WHEN** the run is finalized
- **THEN** the system SHALL persist at minimum the command, git commit, dataset signature or checksum, seed, split strategy, model list, runtime, environment, artifact paths, and report-grade flag

#### Scenario: metadata is incomplete
- **WHEN** any required audit field is missing
- **THEN** the system SHALL record the missing field explicitly and SHALL NOT promote the run to report-grade
