## ADDED Requirements

### Requirement: pipeline explanation in the demo
The local demo MUST present the training and evaluation pipeline in a way that a reviewer can understand without opening the terminal.

#### Scenario: user opens the demo home screen
- **WHEN** the user views the local demo before running a job
- **THEN** the system SHALL explain the dataset, the group-aware validation approach, the main models, and the meaning of the displayed metrics

### Requirement: explicit run mode warnings
The local demo MUST distinguish quick runs, full runs, and report-grade runs with visible warnings or labels.

#### Scenario: quick run is selected
- **WHEN** the user chooses a quick run
- **THEN** the system SHALL warn that the result is for sanity/repro checks and is not automatically report-grade

#### Scenario: report-grade data is shown
- **WHEN** the demo displays results from a report-grade run
- **THEN** the system SHALL label the run as report-grade and indicate why it is trustworthy

### Requirement: visible loading and error states
The local demo MUST surface loading, success, failure, and stopped states clearly.

#### Scenario: training is running
- **WHEN** a pipeline step is still executing
- **THEN** the system SHALL show a loading state with the current stage and recent log messages

#### Scenario: training fails
- **WHEN** an error occurs during environment check, training, or artifact loading
- **THEN** the system SHALL show a clear error state with the failing step and a readable explanation

### Requirement: run comparison support
The local demo MUST provide a minimal way to compare recent runs for demo and audit purposes.

#### Scenario: two completed runs exist
- **WHEN** the user requests a comparison view
- **THEN** the system SHALL show at least the key metrics, best model, dataset signature, and report-grade status for each run

### Requirement: exportable summary
The local demo MUST make it possible to export or open a concise summary of the selected run.

#### Scenario: a run is selected
- **WHEN** the user asks for a summary
- **THEN** the system SHALL provide a readable artifact or link containing the main metrics, confusion matrix references, and interpretation notes
