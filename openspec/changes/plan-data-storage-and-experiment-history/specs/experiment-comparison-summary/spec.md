## ADDED Requirements

### Requirement: Compare latest run to prior runs
The system SHALL compare a newly recorded run against relevant prior runs using structured metrics and metadata from the run-history index.

#### Scenario: Comparable prior runs exist
- **WHEN** a new run completes and prior runs share a compatible dataset and evaluation protocol
- **THEN** the comparison identifies metric deltas and per-class changes against those prior runs

#### Scenario: Prior runs are not comparable
- **WHEN** prior runs use different datasets, split protocols, or feature sets
- **THEN** the comparison flags the limitation instead of presenting the delta as a direct improvement

### Requirement: AI-assisted summary output
The system SHALL produce a human-readable AI-assisted summary for each analyzed run, including key metric changes, likely interpretation, reliability concerns, and report-ready findings.

#### Scenario: Summary is generated
- **WHEN** the AI comparison step runs
- **THEN** a summary file is saved under the summaries area and linked from the run record

### Requirement: Evidence-based analysis
The system SHALL base AI summaries on recorded metrics, artifacts, configuration, and notes, and MUST NOT require sending raw dataset rows or raw signal files to the AI model.

#### Scenario: AI prompt is prepared
- **WHEN** the system prepares context for AI comparison
- **THEN** it includes metrics and metadata but excludes raw CSV rows and raw signal samples

### Requirement: Report recommendation
The system SHALL recommend whether a run is suitable for thesis/report use and identify which metrics, plots, or caveats should be cited.

#### Scenario: Full run improves headline metric
- **WHEN** a full run improves the primary metric over comparable prior runs
- **THEN** the summary states the improvement and lists the supporting evidence needed for the report

### Requirement: Next-step guidance
The system SHALL include practical next-step recommendations after each comparison, such as rerun needed, inspect class confusion, test another preprocessing option, or promote the run as the current baseline.

#### Scenario: Run regresses on a class
- **WHEN** the latest run improves overall accuracy but reduces recall for an important class
- **THEN** the summary highlights the class-level regression and suggests follow-up checks
