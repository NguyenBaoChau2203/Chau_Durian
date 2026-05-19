# Requirements Document

## Introduction

The DurianSoundAI training script `src/models/train_model_advanced.py` currently exposes two
loosely related CLI flags for selecting how a training run executes: `--run-mode`
(`smoke|quick|full`) and `--xgb-device` (`cpu|cuda`). Each combination of these two flags
represents a distinct *training profile* that we want to track and compare consistently.

This feature introduces a single, named **training profile** abstraction with exactly four
canonical values:

1. `quick_cpu` — fast exploratory training using CPU for XGBoost
2. `quick_gpu` — fast exploratory training using GPU/CUDA for XGBoost
3. `full_cpu`  — full / report-candidate training using CPU for XGBoost
4. `full_gpu`  — full / report-candidate training using GPU/CUDA for XGBoost

Every training run MUST be persisted automatically in the run history grouped by its
profile, the run history schema MUST capture enough metadata to compare runs strictly only
within the same profile, and cross-profile comparisons MUST be allowed but flagged as
**contextual** rather than as strict improvements. Backward compatibility with existing
`--run-mode` / `--xgb-device` flags and existing run history records (which do not have a
`train_profile` field) is mandatory. The implementation MUST stay lightweight (Python
stdlib + pandas only) and MUST NOT delete, move, or modify existing run history, raw data,
or large artifacts.

## Glossary

- **Trainer_CLI**: the command-line interface of `src/models/train_model_advanced.py`,
  including argument parsing and validation.
- **Train_Profile**: a single value identifying a training profile. Allowed values:
  `quick_cpu`, `quick_gpu`, `full_cpu`, `full_gpu`.
- **Speed_Mode**: derived run intensity. Allowed values: `quick`, `full`.
- **Device_Mode**: derived hardware target for XGBoost. Allowed values: `cpu`, `gpu`.
- **Run_Mode**: existing flag name. Allowed values: `smoke`, `quick`, `full`.
- **Xgb_Device**: existing flag name. Allowed values: `cpu`, `cuda`.
- **Run_History_Store**: the utility module `src/utils/run_history.py` together with the
  `experiments/run_history/` directory tree.
- **Run_Record**: the per-run `run.json` document plus the matching row in
  `experiments/run_history/index.csv`.
- **Run_Summary_Generator**: the part of `Run_History_Store` that emits the per-run
  Markdown summary in `experiments/run_history/summaries/<run_id>-summary.md`.
- **Comparison_Engine**: the comparison helpers in `Run_History_Store` that decide whether
  two runs are strictly comparable.
- **Strict_Comparable**: two runs are strict-comparable if and only if they share the same
  `dataset_signature`, `split_protocol`, `train_profile`, `best_model`, and evaluation
  protocol.
- **Contextual_Comparable**: two runs that share `dataset_signature` and `split_protocol`
  but differ on `train_profile`, `best_model`, or evaluation protocol.
- **Legacy_Run**: any pre-existing run whose `run.json` or `index.csv` row was written
  before this feature and therefore lacks `train_profile`, `speed_mode`, or `device_mode`.
- **Profile_Folder**: one of `experiments/run_history/quick_cpu/`,
  `experiments/run_history/quick_gpu/`, `experiments/run_history/full_cpu/`,
  `experiments/run_history/full_gpu/`.
- **Legacy_Folder**: one of `experiments/run_history/quick/`,
  `experiments/run_history/full/`, `experiments/run_history/smoke/`.
- **Test_Suite**: pytest tests under `tests/`, in particular the new files
  `tests/test_train_profiles.py` and `tests/test_run_history_profiles.py`.
- **Project_Docs**: the Markdown files `experiments/README.md` and
  `reports/experiment_logs/README.md`.
- **Work_Journal**: the directory `.ai-context/journal/`.

## Requirements

### Requirement 1: Training profile CLI argument

**User Story:** As a researcher running `train_model_advanced.py`, I want a single
`--train-profile` flag that picks one of four named training profiles, so that I do not
have to remember the right combination of `--run-mode` and `--xgb-device`.

#### Acceptance Criteria

1. THE Trainer_CLI SHALL accept a CLI argument named `--train-profile` whose allowed
   values are exactly `quick_cpu`, `quick_gpu`, `full_cpu`, and `full_gpu`.
2. WHEN `--train-profile` is supplied with any value outside the allowed set, THE
   Trainer_CLI SHALL reject the invocation with a non-zero exit code and an error message
   that lists the four allowed values.
3. WHERE `--train-profile` is omitted, THE Trainer_CLI SHALL preserve the existing
   behaviour driven by `--run-mode` and `--xgb-device`, while still recording an
   inferred Train_Profile in the Run_Record per Requirement 13.

### Requirement 2: Profile-to-config derivation

**User Story:** As a researcher, I want `--train-profile` to deterministically expand into
the underlying training configuration, so that each profile corresponds to exactly one
documented combination of run mode, device, speed mode, and device mode.

#### Acceptance Criteria

1. WHEN `--train-profile=quick_cpu` is supplied, THE Trainer_CLI SHALL set Run_Mode to
   `quick`, Xgb_Device to `cpu`, Speed_Mode to `quick`, and Device_Mode to `cpu`.
2. WHEN `--train-profile=quick_gpu` is supplied, THE Trainer_CLI SHALL set Run_Mode to
   `quick`, Xgb_Device to `cuda`, Speed_Mode to `quick`, and Device_Mode to `gpu`.
3. WHEN `--train-profile=full_cpu` is supplied, THE Trainer_CLI SHALL set Run_Mode to
   `full`, Xgb_Device to `cpu`, Speed_Mode to `full`, and Device_Mode to `cpu`.
4. WHEN `--train-profile=full_gpu` is supplied, THE Trainer_CLI SHALL set Run_Mode to
   `full`, Xgb_Device to `cuda`, Speed_Mode to `full`, and Device_Mode to `gpu`.

### Requirement 3: Backward compatibility and conflict detection

**User Story:** As a researcher with existing scripts, I want the old `--run-mode` and
`--xgb-device` flags to keep working and to fail clearly when they conflict with
`--train-profile`, so that I do not silently get a profile that disagrees with the flags I
passed.

#### Acceptance Criteria

1. WHERE `--train-profile` is omitted, THE Trainer_CLI SHALL accept any combination of
   `--run-mode` and `--xgb-device` that was previously valid, with no change in behaviour.
2. WHEN `--train-profile` and `--run-mode` are both supplied with values that disagree
   according to the mapping in Requirement 2, THE Trainer_CLI SHALL reject the invocation
   with a non-zero exit code and an error message that names the offending flag pair and
   lists the expected `--run-mode` for the chosen profile.
3. WHEN `--train-profile` and `--xgb-device` are both supplied with values that disagree
   according to the mapping in Requirement 2, THE Trainer_CLI SHALL reject the invocation
   with a non-zero exit code and an error message that names the offending flag pair and
   lists the expected `--xgb-device` for the chosen profile.
4. WHEN `--train-profile` is supplied together with `--run-mode` and / or `--xgb-device`
   values that match the mapping in Requirement 2, THE Trainer_CLI SHALL accept the
   invocation and proceed with the derived configuration.
5. IF `--train-profile` is supplied with `--run-mode=smoke`, THEN THE Trainer_CLI SHALL
   reject the invocation with a non-zero exit code and an error message stating that
   `smoke` is not a valid Run_Mode for any Train_Profile.

### Requirement 4: Run record fields

**User Story:** As a researcher reviewing run history, I want every newly written run
record to carry the new profile-related fields together with the key metrics, so that I
can filter and compare runs by training profile from `index.csv` without opening every
`run.json`.

#### Acceptance Criteria

1. WHEN a new training run is finalized, THE Run_History_Store SHALL write a `run.json`
   that contains the fields `train_profile`, `speed_mode`, `device_mode`,
   `selected_models`, `xgb_device`, `cv_accuracy_mean`, `cv_f1_macro_mean`,
   `cv_f1_macro_std`, `holdout_accuracy`, `holdout_f1_macro`, `runtime_seconds`,
   `report_grade`, `notes`, and `warnings`.
2. WHEN a new training run is finalized, THE Run_History_Store SHALL append one row to
   `experiments/run_history/index.csv` whose columns include `train_profile`,
   `speed_mode`, `device_mode`, `selected_models`, `xgb_device`, `cv_accuracy_mean`,
   `cv_f1_macro_mean`, `cv_f1_macro_std`, `holdout_accuracy`, `holdout_f1_macro`,
   `runtime_seconds`, `report_grade`, `notes`, and `warnings` in addition to the existing
   columns.
3. WHEN a list of selected model keys is written to a Run_Record, THE Run_History_Store
   SHALL serialize the list using a stable, comma-separated representation that survives
   a CSV round-trip.

### Requirement 5: Schema migration and profile inference for legacy runs

**User Story:** As a researcher with existing run history, I want the loaders, comparison
helpers, and CSV index to keep working on Legacy_Runs, so that adding the new fields does
not break old data.

#### Acceptance Criteria

1. THE Run_History_Store SHALL extend `INDEX_COLUMNS` to include the new columns listed in
   Requirement 4 while preserving the existing columns and their order for backward
   compatibility of downstream readers.
2. WHEN a Legacy_Run row that lacks `train_profile`, `speed_mode`, or `device_mode` is
   read, THE Run_History_Store SHALL infer those fields using the rules:
   `(run_mode=quick, xgb_device=cpu) → quick_cpu`,
   `(run_mode=quick, xgb_device=cuda) → quick_gpu`,
   `(run_mode=full,  xgb_device=cpu) → full_cpu`,
   `(run_mode=full,  xgb_device=cuda) → full_gpu`,
   any other combination → `unknown`.
3. WHEN a Legacy_Run is loaded, THE Run_History_Store SHALL NOT raise an exception on
   account of the missing new fields and SHALL return a record where the missing fields
   are filled by the inference rules in clause 5.2.
4. WHEN inference yields the value `unknown`, THE Run_History_Store SHALL set
   `speed_mode` and `device_mode` to the literal string `unknown` rather than to the
   empty string or to `None`.
5. WHEN the index.csv on disk has the old column set, THE Run_History_Store SHALL rewrite
   it with the new column set on the next finalize call without losing existing rows or
   reordering them.

### Requirement 6: Folder organization for new and legacy runs

**User Story:** As a researcher, I want new runs to be organized by training profile while
existing folders stay untouched, so that I can find runs by profile without losing
historical artifacts.

#### Acceptance Criteria

1. WHEN a new training run is created with a known Train_Profile (supplied explicitly
   via `--train-profile` OR inferred per Requirement 13), THE Run_History_Store SHALL
   place the run directory at `experiments/run_history/<train_profile>/<run_id>/`,
   where `<train_profile>` is one of `quick_cpu`, `quick_gpu`, `full_cpu`, or `full_gpu`.
2. THE Run_History_Store SHALL NOT delete, move, rename, or modify any pre-existing
   directory or file under `experiments/run_history/quick/`,
   `experiments/run_history/full/`, or `experiments/run_history/smoke/`.
3. WHEN reading run history, THE Run_History_Store SHALL discover Run_Records under both
   the new Profile_Folder layout and the existing Legacy_Folder layout and SHALL return
   them through the same loader API.
4. IF a run is created with `--run-mode=smoke` and no `--train-profile`, THEN THE
   Run_History_Store SHALL preserve the existing `experiments/run_history/smoke/`
   placement and SHALL set `train_profile` to `unknown`.

### Requirement 7: Strict-vs-contextual comparison rules

**User Story:** As a researcher comparing runs, I want comparisons to be flagged as
strict only when every protocol axis matches, so that I do not mistake a CPU run for an
improvement over a GPU run on a different model.

#### Acceptance Criteria

1. THE Comparison_Engine SHALL classify two runs as Strict_Comparable if and only if
   they share the same `dataset_signature`, `split_protocol`, `train_profile`,
   `best_model`, and evaluation protocol.
2. WHEN two runs differ on any of `train_profile`, `best_model`, or evaluation protocol
   but share the same `dataset_signature` and `split_protocol`, THE Comparison_Engine
   SHALL classify the comparison as Contextual_Comparable.
3. WHEN a Run_Summary_Generator emits a comparison for the current run, THE
   Run_Summary_Generator SHALL label every comparison entry as either `strict` or
   `contextual` and SHALL NOT report a contextual delta as a confirmed improvement.
4. IF the only available prior runs are Contextual_Comparable, THEN THE
   Run_Summary_Generator SHALL state explicitly that no strict comparison was possible
   and SHALL include the contextual delta with a label warning that it is not a
   confirmed improvement.
5. WHEN a Legacy_Run with `train_profile=unknown` is considered, THE Comparison_Engine
   SHALL classify any comparison involving it as Contextual_Comparable.

### Requirement 8: Run summary Markdown content

**User Story:** As a researcher reading a run summary, I want to see the profile metadata
and the strict-vs-contextual flag on every comparison, so that I can interpret the result
without opening multiple files.

#### Acceptance Criteria

1. WHEN a run summary is written, THE Run_Summary_Generator SHALL include the following
   fields about the current run, each on its own line and labelled by name:
   `train_profile`, `speed_mode`, `device_mode`, `selected_models`, `xgb_device`,
   `dataset_signature`, `split_protocol`, `best_model`, holdout accuracy, holdout
   macro-F1, `runtime_seconds`, `report_grade`, warnings, and notes.
2. WHEN a run summary contains a comparison entry, THE Run_Summary_Generator SHALL label
   that entry with either `strict` or `contextual` according to the rules in
   Requirement 7 and SHALL include the metric delta together with the label.
3. WHEN no comparable prior run exists, THE Run_Summary_Generator SHALL include a section
   stating that no comparison was made and SHALL NOT emit a fabricated delta.
4. WHEN warnings or notes are empty, THE Run_Summary_Generator SHALL render the
   corresponding line with an explicit empty marker (for example a literal `-` or
   `none`) rather than omitting the line entirely.

### Requirement 9: Test coverage

**User Story:** As a maintainer, I want automated tests that exercise the new profile
logic and the schema migration, so that future refactors do not silently break it.

#### Acceptance Criteria

1. THE Test_Suite SHALL include a file `tests/test_train_profiles.py` that covers
   profile parsing for all four valid values, rejection of invalid values, and rejection
   of conflicts between `--train-profile` and `--run-mode` or `--xgb-device`.
2. THE Test_Suite SHALL include a file `tests/test_run_history_profiles.py` that covers
   `INDEX_COLUMNS` schema compatibility, hydration of Legacy_Runs that lack the new
   fields, and folder routing of new runs into the four Profile_Folder paths.
3. THE Test_Suite SHALL include at least one test that asserts that two runs with
   different `train_profile` values but otherwise identical metadata are classified as
   Contextual_Comparable rather than Strict_Comparable.
4. WHEN the Test_Suite is executed via `pytest tests/test_train_profiles.py
   tests/test_run_history_profiles.py`, THE Test_Suite SHALL complete in under sixty
   seconds without invoking real training, real CUDA, or real network access.
5. WHEN tests need a working `experiments/run_history/` tree, THE Test_Suite SHALL
   create it inside a temporary directory (for example via `tmp_path`) and SHALL NOT
   read from or write to the real `experiments/run_history/` tree on disk.

### Requirement 10: Documentation updates

**User Story:** As a new contributor, I want the README files to describe the four
training profiles and show example commands, so that I can pick the right one without
reading the source.

#### Acceptance Criteria

1. THE Project_Docs SHALL describe the four valid Train_Profile values and their
   profile-to-config derivation in `experiments/README.md`.
2. THE Project_Docs SHALL include at least one example invocation of
   `train_model_advanced.py` with `--train-profile` for each of the four values in
   `experiments/README.md`.
3. WHERE `reports/experiment_logs/README.md` mentions training runs or run mode, THE
   Project_Docs SHALL also reference the new Train_Profile concept and the new folder
   layout.

### Requirement 11: Work journal entry

**User Story:** As the project owner, I want a dated work journal entry that records what
was done for this feature, so that the rationale and outcomes are searchable later.

#### Acceptance Criteria

1. THE Work_Journal SHALL contain a file at
   `.ai-context/journal/YYYY-MM-DD_train_profile_run_history.md`, where `YYYY-MM-DD` is
   the date of the implementation work.
2. WHEN the journal entry is written, THE Work_Journal SHALL include the sections Date,
   Spec name, Goal, Files inspected, Files changed, Important design decisions, Commands
   added or changed, Tests added, Test results, Known limitations, and Next steps.
3. IF a journal file with the same name already exists, THEN THE Work_Journal SHALL
   append a new dated section to that file rather than overwriting the existing
   content.

### Requirement 12: Dependency and footprint constraints

**User Story:** As the project owner, I want the implementation to stay lightweight and
non-destructive, so that the research repo does not gain heavy infrastructure and
existing artifacts are preserved.

#### Acceptance Criteria

1. THE implementation SHALL use only the Python standard library and `pandas`, and SHALL
   NOT introduce new dependencies such as MLflow, Weights & Biases, DVC, Prefect, or
   Hypothesis.
2. THE implementation SHALL NOT delete, move, or rewrite any file under `data/`,
   `models/`, `reports/figures/`, or any pre-existing directory under
   `experiments/run_history/`.
3. THE implementation SHALL NOT mark any model as final automatically as part of the
   profile or run-history changes.
4. THE implementation SHALL NOT trigger long or full training runs as part of the
   profile or run-history changes.

### Requirement 13: Train_Profile inference for new runs when `--train-profile` is omitted

**User Story:** As a researcher who continues to invoke the trainer with the legacy
`--run-mode` and `--xgb-device` flags, I want each new run to still be tagged with a
named Train_Profile and routed into the matching profile folder, so that the run history
stays organized by profile even when `--train-profile` is not supplied.

#### Acceptance Criteria

1. WHEN `--train-profile` is omitted AND `--run-mode=quick` AND `--xgb-device=cpu`,
   THE Trainer_CLI SHALL set Train_Profile to `quick_cpu` and persist
   `train_profile=quick_cpu` in the Run_Record.
2. WHEN `--train-profile` is omitted AND `--run-mode=quick` AND `--xgb-device=cuda`,
   THE Trainer_CLI SHALL set Train_Profile to `quick_gpu` and persist
   `train_profile=quick_gpu` in the Run_Record.
3. WHEN `--train-profile` is omitted AND `--run-mode=full` AND `--xgb-device=cpu`,
   THE Trainer_CLI SHALL set Train_Profile to `full_cpu` and persist
   `train_profile=full_cpu` in the Run_Record.
4. WHEN `--train-profile` is omitted AND `--run-mode=full` AND `--xgb-device=cuda`,
   THE Trainer_CLI SHALL set Train_Profile to `full_gpu` and persist
   `train_profile=full_gpu` in the Run_Record.
5. WHEN `--train-profile` is omitted AND a Train_Profile is inferred per clauses 13.1
   through 13.4, THE Run_History_Store SHALL route the run into the matching
   Profile_Folder at `experiments/run_history/<train_profile>/<run_id>/` exactly as if
   `--train-profile` had been supplied explicitly.
6. WHEN `--train-profile` is omitted AND `--run-mode=smoke`, THE Trainer_CLI SHALL set
   Train_Profile to `unknown` and THE Run_History_Store SHALL keep the legacy
   `experiments/run_history/smoke/<run_id>/` placement.
