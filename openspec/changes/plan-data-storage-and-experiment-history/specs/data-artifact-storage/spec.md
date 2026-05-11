## ADDED Requirements

### Requirement: Large data artifacts stay out of normal Git history
The system SHALL define and enforce a repository policy that prevents large raw datasets, processed feature tables, compressed archives, and generated model artifacts from being added to normal Git history when they exceed the configured size threshold.

#### Scenario: Large archive is present locally
- **WHEN** a local archive file exceeds the configured Git threshold
- **THEN** the file remains available locally or in external storage but is excluded from normal Git commits

#### Scenario: Repo is pushed to GitHub
- **WHEN** the repository is pushed to GitHub
- **THEN** no newly introduced file exceeds GitHub's 100 MB hard limit

### Requirement: Data artifact catalog
The system SHALL maintain a repo-local artifact catalog for every externalized dataset or model artifact, including artifact ID, logical role, local path, storage URI, file size, checksum, version, privacy level, and restore instructions.

#### Scenario: Teammate needs a dataset
- **WHEN** a teammate opens the artifact catalog after cloning the repo
- **THEN** they can identify which external artifacts are required and where to retrieve them

#### Scenario: Artifact is updated
- **WHEN** an external dataset or model artifact changes
- **THEN** the catalog records a new version or checksum so old and new runs can be distinguished

### Requirement: Restore workflow for teammates
The system SHALL provide a documented restore workflow that lets teammates recreate the expected local data layout from a fresh clone without committing the large files to Git.

#### Scenario: Fresh clone without data files
- **WHEN** a teammate clones the repository on a new machine
- **THEN** they can follow the restore workflow to place required data files in the expected paths

### Requirement: Storage backend recommendation
The system SHALL document the evaluated storage options, the selected primary backend, the fallback backend, and the rationale for the choice.

#### Scenario: Team reviews storage decision
- **WHEN** the team reviews the data storage plan
- **THEN** the plan explains why the selected backend is better than rejected alternatives for this project

### Requirement: Artifact integrity validation
The system SHALL validate restored artifacts against recorded checksums before report-grade training runs.

#### Scenario: Checksum mismatch
- **WHEN** a restored dataset does not match the catalog checksum
- **THEN** the system reports the mismatch and prevents the run from being treated as report-grade
