## ADDED Requirements

### Requirement: comparable experiment records
The system MUST store experiment records in a format that supports side-by-side comparison across runs.

#### Scenario: run history index is updated
- **WHEN** a run completes
- **THEN** the system SHALL append or update an index entry containing run id, mode, timestamp, commit, dataset signature, best model, primary metric, holdout metrics, report-grade status, and summary path

### Requirement: consistent comparison artifacts
The system MUST generate a consistent set of comparison artifacts for each completed run.

#### Scenario: run finalization succeeds
- **WHEN** the run is finalized successfully
- **THEN** the system SHALL write the classification report, confusion matrix, model comparison, and training metadata in predictable locations

### Requirement: report-oriented summary export
The system MUST be able to export a concise summary suitable for inclusion in a report or slide deck.

#### Scenario: a user requests a report summary
- **WHEN** the system exports a summary for a completed run
- **THEN** the summary SHALL include the primary metric, holdout metric, class-level performance, the selected best model, and the main interpretation note

### Requirement: fair comparison context
The system MUST include the comparison context needed to judge whether two runs are comparable.

#### Scenario: two runs are compared
- **WHEN** the user compares two runs
- **THEN** the system SHALL expose any differences in dataset signature, split protocol, model set, run mode, or report-grade status that affect fairness
