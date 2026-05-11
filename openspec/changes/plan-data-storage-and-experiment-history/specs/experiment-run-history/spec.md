## ADDED Requirements

### Requirement: Separate quick and full run history
The system SHALL store quick model runs and full model runs in separate run-history locations so exploratory checks do not get mixed with report-grade evaluations.

#### Scenario: Quick run completes
- **WHEN** a quick model run finishes
- **THEN** its metadata and artifacts are stored under the quick run-history area

#### Scenario: Full run completes
- **WHEN** a full model run finishes
- **THEN** its metadata and artifacts are stored under the full run-history area

### Requirement: Complete run metadata
The system SHALL record enough metadata for each run to reproduce and interpret the result, including run ID, timestamp, mode, Git commit, command, configuration, dataset artifact IDs, dataset checksums, model parameters, split protocol, metrics, runtime, environment, warnings, and output artifact paths.

#### Scenario: Report needs metric provenance
- **WHEN** a report table uses a metric from a recorded run
- **THEN** the run record identifies which dataset version, code version, and evaluation protocol produced that metric

### Requirement: Standard run artifacts
The system SHALL store standard artifacts for each completed run, including structured metrics, per-class classification results, confusion matrix data or image, feature importance when available, training metadata, and a human-readable note file.

#### Scenario: Run artifact folder is opened
- **WHEN** a user opens a run folder
- **THEN** they can inspect both machine-readable metrics and report-friendly visual artifacts

### Requirement: Run index
The system SHALL maintain an index of recorded runs that supports filtering by mode, date, dataset version, model type, primary metric, and report-grade status.

#### Scenario: User compares previous full runs
- **WHEN** a user filters the run index for full runs
- **THEN** the index lists comparable run IDs and their primary metrics

### Requirement: Backfill prior important runs
The system SHALL allow important prior experiment outputs to be backfilled into the run-history format with missing fields marked explicitly instead of guessed.

#### Scenario: Historical metadata is incomplete
- **WHEN** a previous run lacks a recorded command or dataset checksum
- **THEN** the backfilled record marks that field as unknown rather than inventing a value
