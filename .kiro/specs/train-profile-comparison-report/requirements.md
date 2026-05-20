# Requirements Document

## Introduction

This document specifies **Phase 2** of the DurianSoundAI training-profile work:
the **Train Profile Comparison and Daily Report** feature. Phase 1
(`train-profile-run-history`) is already implemented, committed (commit
`6514c4320a5be135c9989e29b40305db2917027a`), pushed, and verified by 47 passing
tests. Phase 2 builds **on top of** Phase 1 by adding a lightweight script that
reads the run-history index produced by Phase 1, hydrates each row using the
existing helpers, and emits a Markdown comparison report grouped by
`train_profile`.

> **Phase scope guard.** This Kiro spec session MUST produce only
> `requirements.md`, `design.md`, and `tasks.md` under
> `.kiro/specs/train-profile-comparison-report/`. The implementation of
> `src/evaluation/compare_train_profiles.py`, its tests, the docs update, and
> the journal entry will be performed later by a separate developer (Codex)
> using these spec documents as input. This requirements document defines
> **what will be implemented later**; nothing in `src/`, `tests/`,
> `experiments/`, `reports/`, or `.ai-context/` is created or edited in this
> Kiro session. Phase 1 utilities are treated as **frozen**: the future
> implementation MUST reuse them and MUST NOT redesign them.

The report answers nine concrete research / audit questions for the academic
report:

1. Which latest run exists for each profile?
2. Which best run exists for each profile?
3. Which run is fastest for each profile?
4. Is `quick_cpu` different from `quick_gpu`?
5. Is `full_cpu` different from `full_gpu`?
6. Are quick runs consistent with full runs?
7. Are there metric anomalies between comparable runs?
8. Are there report-grade candidates?
9. What should be written in the academic report?

The implementation MUST stay lightweight (Python stdlib first, with `pandas`
only if it is already a project dependency and clearly justified). It MUST be
strictly read-only with respect to the run history, raw data, models, and
report figures.

## Glossary

- **Phase_1_Run_History**: the run-history subsystem implemented in
  `src/utils/run_history.py` and persisted under `experiments/run_history/`,
  including `experiments/run_history/index.csv` and the per-run
  `run.json` files. Treated as frozen for Phase 2.
- **Phase_1_Symbol**: any of the following symbols already exported by
  Phase 1 and reused unchanged by this feature:
  `load_run_history`, `classify_comparison`, `compare_two_runs`,
  `canonical_evaluation_protocol`, `hydrate_legacy_run`,
  the `EvaluationProtocol` dataclass, and the index columns
  `train_profile`, `speed_mode`, `device_mode`, `selected_models`,
  `xgb_device`, `evaluation_protocol`, `cv_*` columns, `holdout_*`
  columns, `runtime_seconds`, and `report_grade`.
- **Implementation_Phase**: the future Codex implementation work that turns
  this spec (`requirements.md`, `design.md`, `tasks.md`) into the runnable
  script `src/evaluation/compare_train_profiles.py`, its tests, its docs
  update, and its journal entry. The Implementation_Phase is explicitly
  **not part of this Kiro session**.
- **Train_Profile**: a single value identifying a training profile. Allowed
  values from Phase 1: `quick_cpu`, `quick_gpu`, `full_cpu`, `full_gpu`. The
  literal value `unknown` is also possible on legacy or hydrated rows.
- **Profile_Group**: the set of all loaded Run_Records that share the same
  `train_profile` value. Groups considered by default are `quick_cpu`,
  `quick_gpu`, `full_cpu`, and `full_gpu`. The `unknown` group is included
  only when `--include-unknown` is supplied.
- **Run_Record**: a single hydrated row produced by `load_run_history`,
  i.e. a row from `experiments/run_history/index.csv` after Phase 1 has
  filled in any missing fields from the matching `run.json` and applied
  `hydrate_legacy_run` for missing profile fields.
- **Comparison_Engine_Reuse**: the rule that the Implementation_Phase MUST
  call the Phase_1_Symbols `classify_comparison`, `compare_two_runs`, and
  `canonical_evaluation_protocol` instead of re-implementing strict-vs-
  contextual rules.
- **Comparison_Pair**: a pair of Train_Profile values for which the report
  must render a cross-profile comparison section. The four required
  Comparison_Pairs are:
  - **Pair A**: `quick_cpu` vs `quick_gpu`
  - **Pair B**: `full_cpu` vs `full_gpu`
  - **Pair C**: `quick_gpu` vs `full_gpu`
  - **Pair D**: `quick_cpu` vs `full_cpu`
- **Strict_Comparison**: a comparison classified by `classify_comparison` as
  the literal string `"strict"`. Per Phase 1 R7.1 this requires identical
  `dataset_signature`, `split_protocol`, `train_profile`, non-blank
  `best_model`, and a fully-known `evaluation_protocol` on both sides.
- **Contextual_Comparison**: a comparison classified by
  `classify_comparison` as the literal string `"contextual"`.
  Cross-profile Comparison_Pairs are contextual only when
  `classify_comparison` returns `"contextual"`; if it returns
  `"incomparable"` they are rendered as `[incomparable]` per Requirement 6.
- **Incomparable_Comparison**: a comparison classified by
  `classify_comparison` as the literal string `"incomparable"` (different
  `dataset_signature` or `split_protocol`).
- **Report_Generator**: the future Markdown writer inside
  `src/evaluation/compare_train_profiles.py` that emits the report file at
  `reports/experiment_logs/YYYY-MM-DD_train_profile_comparison.md` (or the
  user-supplied `--output` path).
- **Anomaly_Detector**: the rule engine, also inside
  `src/evaluation/compare_train_profiles.py`, that scans the loaded
  Run_Records and emits warning lines for the conditions enumerated in
  Requirement 7.
- **Output_Path_Resolver**: the small helper that decides the actual
  on-disk path the Report_Generator writes to, applying the date default
  and the non-overwrite suffix rule from Requirement 9.
- **Report_Grade_Candidate**: a hydrated Run_Record whose
  `report_grade` column equals the case-insensitive string `"true"`. Per
  Phase 1, a report-grade run is a full run with complete audit
  metadata, dataset checksums, split protocol, fully-known
  `evaluation_protocol`, and no warnings.
- **CLI_Script**: the future executable
  `python src/evaluation/compare_train_profiles.py`.
- **CLI_Flag**: any of the following command-line flags accepted by the
  CLI_Script: `--profile`, `--latest-only`, `--include-unknown`,
  `--output`.
- **Project_Docs**: the Markdown file
  `reports/experiment_logs/README.md`. Updates to this file are part of
  the Implementation_Phase, not part of this Kiro session.
- **Work_Journal**: the directory `.ai-context/journal/`. The
  Implementation_Phase MUST append a dated entry there; this Kiro session
  MUST NOT.
- **Test_Suite**: pytest tests under `tests/`, in particular the new files
  `tests/test_compare_train_profiles.py` and
  `tests/test_profile_anomaly_detection.py` that the Implementation_Phase
  will create.

## Requirements

### Requirement 1: Phase scope guard for this Kiro session

**User Story:** As the project owner, I want this Kiro session to produce
only the spec documents and not touch any source, test, doc, journal, or
data file, so that the Implementation_Phase done later by Codex starts
from a clean, agreed-upon spec.

#### Acceptance Criteria

1. THE Kiro session SHALL create or modify only the files
   `.kiro/specs/train-profile-comparison-report/requirements.md`,
   `.kiro/specs/train-profile-comparison-report/design.md`,
   `.kiro/specs/train-profile-comparison-report/tasks.md`, and
   `.kiro/specs/train-profile-comparison-report/.config.kiro`.
2. THE Kiro session SHALL NOT create or modify
   `src/evaluation/compare_train_profiles.py`, any file under
   `src/`, any file under `tests/`, any file under `reports/`, any file
   under `experiments/`, any file under `data/`, any file under
   `models/`, or any file under `.ai-context/`.
3. THE Kiro session SHALL describe the future implementation in a way
   that allows the Implementation_Phase to act on the spec without
   needing additional clarification on read-side behaviour, write-side
   behaviour, comparison rules, anomaly rules, output rules, or test
   coverage.

### Requirement 2: New CLI script and flags

**User Story:** As a researcher, I want a single read-only command-line
script that compares training runs across profiles and writes a Markdown
report, so that I can inspect daily progress without opening every
`run.json`.

#### Acceptance Criteria

1. THE CLI_Script SHALL be invocable as
   `python src/evaluation/compare_train_profiles.py` from the project
   root.
2. THE CLI_Script SHALL accept a CLI_Flag named `--profile` whose
   allowed values are exactly `quick_cpu`, `quick_gpu`, `full_cpu`, and
   `full_gpu`.
3. THE CLI_Script SHALL accept the `--profile` flag as repeatable,
   meaning multiple `--profile` arguments accumulate into a set of
   selected Train_Profile values.
4. WHERE `--profile` is supplied at least once, THE CLI_Script SHALL
   restrict the report to only the supplied Train_Profile values plus,
   when `--include-unknown` is also supplied, the `unknown` group.
5. WHERE `--profile` is omitted, THE CLI_Script SHALL include all four
   known Train_Profile values (`quick_cpu`, `quick_gpu`, `full_cpu`,
   `full_gpu`) in the report.
6. THE CLI_Script SHALL accept a CLI_Flag named `--latest-only` that
   takes no value.
7. WHERE `--latest-only` is supplied, THE CLI_Script SHALL include in
   each Profile_Group only the single newest Run_Record (highest
   `timestamp`) for that profile and SHALL omit older Run_Records from
   the per-profile tables, while still computing best and fastest
   selections per Requirement 4 from that single run.
8. THE CLI_Script SHALL accept a CLI_Flag named `--include-unknown`
   that takes no value.
9. WHERE `--include-unknown` is supplied, THE CLI_Script SHALL include
   the `unknown` Profile_Group in the report.
10. WHERE `--include-unknown` is omitted, THE CLI_Script SHALL exclude
    Run_Records whose `train_profile` equals `unknown` from every
    Profile_Group, every per-profile selection, every Comparison_Pair,
    and every anomaly rule output.
11. THE CLI_Script SHALL accept a CLI_Flag named `--output` whose
    value is a filesystem path with a `.md` extension.
12. WHEN `--output` is supplied with a value that does not end in
    `.md`, THE CLI_Script SHALL exit with a non-zero status and an
    error message that names the offending value.
13. WHEN any CLI_Flag is supplied with a value outside the allowed
    set, THE CLI_Script SHALL exit with a non-zero status and an error
    message that lists the allowed values for that flag.

### Requirement 3: Read-side behaviour and Phase 1 reuse

**User Story:** As a researcher, I want the comparison script to reuse
the Phase 1 helpers verbatim, so that the strict-vs-contextual logic and
the legacy-row hydration cannot drift from the Phase 1 implementation.

#### Acceptance Criteria

1. THE CLI_Script SHALL read run history exclusively through the
   Phase_1_Symbol `load_run_history` and SHALL NOT read
   `experiments/run_history/index.csv` directly with any other code
   path.
2. THE CLI_Script SHALL classify any pair of Run_Records exclusively
   through the Phase_1_Symbol `classify_comparison` and SHALL NOT
   re-implement the strict-vs-contextual rules.
3. WHERE the CLI_Script needs metric and runtime deltas between two
   Run_Records, THE CLI_Script SHALL obtain them from the
   Phase_1_Symbol `compare_two_runs`.
4. THE CLI_Script SHALL decide strict / contextual / incomparable
   classification of any pair of Run_Records exclusively through the
   Phase_1_Symbol `classify_comparison`, SHALL NOT re-implement
   strict-comparison logic, SHALL NOT compare canonical
   evaluation-protocol strings directly to decide strictness, and
   SHALL NOT short-circuit `classify_comparison`. WHERE the
   CLI_Script renders an evaluation-protocol identifier in the run
   table or logs the canonical form for debugging, THE CLI_Script
   MAY call the Phase_1_Symbol `canonical_evaluation_protocol`
   (re-canonicalizing the structured form when only the structured
   form is available) as a display-side helper only.
5. WHEN a loaded Run_Record lacks any of the columns
   `train_profile`, `speed_mode`, or `device_mode`, THE CLI_Script
   SHALL rely on `load_run_history` and `hydrate_legacy_run` to fill
   those fields and SHALL treat the resulting `unknown` value as
   defined in Requirement 2.
6. THE CLI_Script SHALL NOT modify, move, rename, truncate, or delete
   `experiments/run_history/index.csv`, any per-run `run.json`, any
   per-run summary Markdown file, any file under
   `experiments/run_history/{quick_cpu,quick_gpu,full_cpu,full_gpu}/`,
   or any file under
   `experiments/run_history/{quick,full,smoke}/`.

### Requirement 4: Per-profile selections in the report

**User Story:** As a researcher writing the academic report, I want the
report to surface latest, best, and fastest runs per profile, plus the
report-grade candidates, so that I can quickly cite the right run for
each claim.

#### Acceptance Criteria

1. WHEN at least one Run_Record exists in a Profile_Group, THE
   Report_Generator SHALL select the Run_Record with the maximum
   `timestamp` value in that group as the **latest run** for that
   profile.
2. WHEN at least one Run_Record exists in a Profile_Group AND at least
   one Run_Record in that group has a non-empty
   `holdout_f1_macro`, THE Report_Generator SHALL select the
   Run_Record with the maximum `holdout_f1_macro` value as the
   **best run** for that profile.
3. WHEN at least one Run_Record exists in a Profile_Group AND at least
   one Run_Record in that group has a non-empty `runtime_seconds`,
   THE Report_Generator SHALL select the Run_Record with the minimum
   strictly-positive `runtime_seconds` value as the **fastest run**
   for that profile.
4. WHEN at least one Run_Record in a Profile_Group has
   `report_grade` equal to the case-insensitive string `"true"`, THE
   Report_Generator SHALL select the Run_Record with the maximum
   `timestamp` among such Run_Records as the **latest report-grade
   run** for that profile.
5. THE Report_Generator SHALL list every Run_Record whose
   `report_grade` equals the case-insensitive string `"true"` as a
   **Report-Grade Candidate** in the Report-Grade Candidates section,
   regardless of `train_profile`.
6. IF a Profile_Group is empty for a particular selection (latest,
   best, fastest, latest report-grade), THEN THE Report_Generator
   SHALL render an explicit empty marker (literal `-`) for that cell
   rather than omitting the row.

### Requirement 5: Required cross-profile comparison pairs

**User Story:** As a researcher, I want the report to always produce four
cross-profile comparisons with stated purpose, so that I can answer the
fixed set of research questions about CPU/GPU and quick/full
consistency.

#### Acceptance Criteria

1. THE Report_Generator SHALL render a comparison section for
   **Comparison_Pair A** (`quick_cpu` vs `quick_gpu`) whose stated
   purpose is to compare fast CPU vs fast GPU.
2. THE Report_Generator SHALL render a comparison section for
   **Comparison_Pair B** (`full_cpu` vs `full_gpu`) whose stated
   purpose is to compare full CPU vs full GPU.
3. THE Report_Generator SHALL render a comparison section for
   **Comparison_Pair C** (`quick_gpu` vs `full_gpu`) whose stated
   purpose is to check whether quick GPU is consistent with full GPU.
4. THE Report_Generator SHALL render a comparison section for
   **Comparison_Pair D** (`quick_cpu` vs `full_cpu`) whose stated
   purpose is to check whether quick CPU is consistent with full CPU.
5. WHEN the latest run for one or both profiles in a Comparison_Pair
   does not exist, THE Report_Generator SHALL render the
   comparison section for that pair with an explicit
   "no comparison available" message and SHALL NOT emit a fabricated
   delta.

### Requirement 6: Strict vs contextual comparison rules

**User Story:** As a researcher, I want the report to reuse the Phase 1
strict-vs-contextual semantics and to never claim a contextual
improvement, so that cross-profile deltas cannot be mistaken for
confirmed improvements.

#### Acceptance Criteria

1. THE Report_Generator SHALL classify every comparison rendered in the
   report by calling the Phase_1_Symbol `classify_comparison` with the
   two hydrated Run_Records and SHALL use the returned literal string
   (`"strict"`, `"contextual"`, or `"incomparable"`) verbatim as the
   label for that comparison entry.
2. THE Report_Generator SHALL render every cross-profile Comparison_Pair
   (A, B, C, D) as a Contextual_Comparison ONLY when
   `classify_comparison` returns the literal string `"contextual"` for
   the underlying Run_Record pair, in which case the entry SHALL carry
   the label `[contextual]` and the literal suffix
   `Not a confirmed improvement.`. WHEN `classify_comparison` returns
   the literal string `"incomparable"` for a cross-profile
   Comparison_Pair (for example because of different
   `dataset_signature`, different `split_protocol`, or because both
   runs do not yet have all required comparison fields), THE
   Report_Generator SHALL render that pair as an
   Incomparable_Comparison per clause 6.4 instead.
3. THE Report_Generator SHALL render every Strict_Comparison entry
   with the label `[strict]` and SHALL NOT include the suffix
   `Not a confirmed improvement.` on `[strict]` entries.
4. WHEN a comparison is classified as Incomparable_Comparison, THE
   Report_Generator SHALL render the entry inside its relevant
   comparison subsection (for cross-profile pairs, under the matching
   `### Pair X` subsection of `## Contextual Cross-Profile
   Comparisons`; for strict-position pairs, under `## Strict
   Comparisons`) with all four of the following present:
   (a) the literal label `[incomparable]`;
   (b) no `metric_delta` value and no `runtime_delta` value;
   (c) a short human-readable reason naming the offending field, for
       example `Reason: different dataset_signature`,
       `Reason: different split_protocol`, or
       `Reason: missing best_model on right run`;
   (d) the literal suffix `Not a confirmed improvement.`.
5. WHEN a comparison is classified as Strict_Comparison or
   Contextual_Comparison, THE Report_Generator SHALL NOT apply the
   Incomparable_Comparison rendering path defined in clause 6.4.
6. IF a Run_Record pair produces an Incomparable_Comparison
   classification during report generation, THEN THE Report_Generator
   SHALL still render the pair entry per clause 6.4 (label, no delta,
   reason, and the `Not a confirmed improvement.` suffix), SHALL skip
   that pair only from metric-delta tables and improvement-style
   aggregates, and SHALL continue generating every remaining section
   of the report; the report SHALL NOT abort, halt, or silently omit
   the pair entry on account of the incomparable classification.
7. THE Report_Generator SHALL NOT use the words `improved`,
   `improvement`, `better`, `superior`, `outperforms`, or any
   synonym implying a confirmed improvement when describing any
   Contextual_Comparison entry or any Incomparable_Comparison entry.
   Cross-profile deltas are descriptive only (for example
   "macro-F1 differs by ..."); Contextual_Comparison deltas SHALL
   NOT be presented as evidence of an improvement. This rule applies
   to every section that renders comparison entries
   (`## Runtime Comparison`, `## Metric Comparison`,
   `## Strict Comparisons`, `## Contextual Cross-Profile
   Comparisons`); only Strict_Comparison entries (which carry the
   `[strict]` label) MAY use neutral comparative wording.

### Requirement 7: Anomaly detection rules

**User Story:** As a researcher, I want the report to flag suspicious
runs explicitly, so that I do not accidentally cite a degraded or
overfitting run in the academic report.

#### Acceptance Criteria

1. WHEN the latest Strict_Comparison-eligible Run_Record for a profile
   has a `holdout_f1_macro` that is more than `0.02` lower than the
   immediately previous Strict_Comparison-eligible Run_Record for
   that same profile, THE Anomaly_Detector SHALL emit a warning that
   names both `run_id` values, the delta, and the profile.
2. WHEN, between two Strict_Comparison-eligible Run_Records for the
   same profile, `holdout_accuracy` increases AND `holdout_f1_macro`
   decreases, THE Anomaly_Detector SHALL emit a warning that names
   both `run_id` values, both deltas, and the profile.
3. WHEN the latest Strict_Comparison-eligible Run_Record for a
   profile has a `runtime_seconds` that differs from the immediately
   previous Strict_Comparison-eligible Run_Record for that same
   profile by more than 50 percent in either direction, THE
   Anomaly_Detector SHALL emit a warning that names both `run_id`
   values, the runtime delta in percent, and the profile.
4. IF a loaded Run_Record has a missing or empty `dataset_signature`,
   THEN THE Anomaly_Detector SHALL emit a warning that names the
   `run_id`.
5. IF a loaded Run_Record has a missing or empty `split_protocol`,
   THEN THE Anomaly_Detector SHALL emit a warning that names the
   `run_id`.
6. IF a loaded Run_Record has a missing or empty `best_model`, THEN
   THE Anomaly_Detector SHALL emit a warning that names the
   `run_id`.
7. IF a loaded Run_Record has `train_profile` equal to `unknown` AND
   the run is included in the report (i.e. `--include-unknown` is
   set), THEN THE Anomaly_Detector SHALL emit a warning that names
   the `run_id`.
8. IF a loaded Run_Record has `report_grade` equal to the
   case-insensitive string `"true"` AND `holdout_f1_macro` is missing
   or empty, THEN THE Anomaly_Detector SHALL emit a warning that
   names the `run_id`.
9. WHEN the latest Run_Record in a `gpu` Profile_Group has a
   `runtime_seconds` strictly greater than the latest Run_Record in
   the corresponding same-speed `cpu` Profile_Group (i.e.
   `quick_gpu` slower than `quick_cpu`, or `full_gpu` slower than
   `full_cpu`) AND both `runtime_seconds` values are present and
   strictly positive, THE Anomaly_Detector SHALL emit a warning that
   names both `run_id` values, the runtime delta, and both profiles.
10. WHEN the latest Run_Record in a `quick_*` Profile_Group has a
    `holdout_f1_macro` strictly greater than the latest Run_Record
    in the corresponding `full_*` Profile_Group (i.e.
    `quick_cpu` vs `full_cpu`, or `quick_gpu` vs `full_gpu`) by more
    than `0.03` AND both values are present, THE Anomaly_Detector
    SHALL emit a warning that names both `run_id` values, the
    macro-F1 delta, both profiles, and a note that the quick split
    may be overfitting.
11. THE Anomaly_Detector SHALL emit every warning that applies; it
    SHALL NOT stop after the first matching rule.
12. THE Report_Generator SHALL render the warnings emitted by the
    Anomaly_Detector under the section "Anomaly Warnings", in the
    order they were emitted, with one bullet per warning, and
    SHALL NOT render any warning that was not emitted by the
    Anomaly_Detector (no synthesized, inferred, or hand-written
    warnings outside the rules in clauses 7.1 through 7.10).
13. WHEN the Anomaly_Detector emits zero warnings, THE
    Report_Generator SHALL render the section "Anomaly Warnings"
    with the literal text `No anomalies detected.`.

### Requirement 8: Markdown report sections and ordering

**User Story:** As a researcher, I want a fixed set of named sections in
a fixed order, so that the daily report is easy to skim and compare
across days.

#### Acceptance Criteria

1. THE Report_Generator SHALL emit a Markdown file whose top-level
   title is exactly `# Train Profile Comparison Report`.
2. THE Report_Generator SHALL emit, immediately under the title and
   before any other section, a metadata block that names the
   generation date, the resolved output path, the set of
   Train_Profile values included in the run, and a one-line summary
   that this report is read-only and uses the Phase 1 run history.
3. THE Report_Generator SHALL emit the following top-level
   `##` sections, in this exact order, with these exact titles:
   `## Summary`,
   `## Latest Run Per Profile`,
   `## Best Run Per Profile`,
   `## Fastest Run Per Profile`,
   `## Runtime Comparison`,
   `## Metric Comparison`,
   `## Strict Comparisons`,
   `## Contextual Cross-Profile Comparisons`,
   `## Anomaly Warnings`,
   `## Report-Grade Candidates`,
   `## Notes for Academic Report`,
   `## Next Recommended Experiments`.
4. THE Report_Generator SHALL render the four required
   Comparison_Pairs (A, B, C, D) as named subsections under
   `## Contextual Cross-Profile Comparisons`, in alphabetical order
   of pair label (A, B, C, D), with subsection titles of the form
   `### Pair X: <profile_left> vs <profile_right>`.
5. WHEN a section has no content (for example no Run_Records exist for
   any profile), THE Report_Generator SHALL still emit the section
   header followed by an explicit empty marker line (literal `-` or
   `No data available.`).
6. THE Report_Generator SHALL NOT add any additional top-level
   `##` section beyond the twelve sections enumerated in clause 8.3,
   in particular SHALL NOT add an `## Incomparable Pairs` section,
   an `## Excluded Pairs` section, or any equivalent top-level
   section for incomparable entries; `[incomparable]` cross-profile
   pair entries SHALL be rendered inside the relevant Pair A / B /
   C / D `###` subsection under
   `## Contextual Cross-Profile Comparisons` per Requirement 6, and
   `[incomparable]` strict-position entries SHALL be rendered
   inside `## Strict Comparisons` per Requirement 6.

### Requirement 9: Run table columns

**User Story:** As a researcher, I want every run rendered as a row in
the report tables to carry the same set of columns, so that runs are
directly comparable across sections.

#### Acceptance Criteria

1. WHEN a Run_Record is rendered as a row in any of the per-profile
   tables (`## Latest Run Per Profile`, `## Best Run Per Profile`,
   `## Fastest Run Per Profile`), in any of the comparison tables
   (`## Runtime Comparison`, `## Metric Comparison`,
   `## Strict Comparisons`, `## Contextual Cross-Profile
   Comparisons`), or in `## Report-Grade Candidates`, THE
   Report_Generator SHALL render the row with the columns
   `run_id`, `timestamp`, `train_profile`, `speed_mode`,
   `device_mode`, `selected_models`, `xgb_device`, `git_commit`,
   `dataset_signature`, `split_protocol`, `best_model`,
   `holdout_accuracy`, `holdout_f1_macro`, `cv_f1_macro_mean`,
   `runtime_seconds`, `report_grade`, `warnings`, `notes`,
   `summary_path`, in this exact order.
2. WHEN a column required by clause 9.1 has a missing or empty value
   for a given Run_Record, THE Report_Generator SHALL render that
   cell with the explicit empty marker `-` rather than leaving the
   cell empty.
3. THE Report_Generator SHALL render `selected_models` using the same
   serialized form persisted in `experiments/run_history/index.csv`
   (the lowercased, deduplicated, alphabetically sorted, comma-joined
   string produced by Phase 1).

### Requirement 10: Output path and non-overwrite behaviour

**User Story:** As a researcher, I want each run of the script to write
its own report file without overwriting any existing report, so that
historical reports in `reports/experiment_logs/` are preserved.

#### Acceptance Criteria

1. WHERE `--output` is omitted, THE Output_Path_Resolver SHALL choose
   the default output path
   `reports/experiment_logs/YYYY-MM-DD_train_profile_comparison.md`,
   where `YYYY-MM-DD` is the local current date.
2. WHERE `--output` is supplied with a value, THE
   Output_Path_Resolver SHALL use that value as the candidate output
   path.
3. WHEN the candidate output path already exists on disk, THE
   Output_Path_Resolver SHALL append a numeric suffix `_2`, `_3`,
   `_4`, ... before the `.md` extension, choosing the smallest
   integer N >= 2 for which the resulting path does not exist
   (examples: `YYYY-MM-DD_train_profile_comparison_2.md`, then
   `_3.md`, ...).
4. THE Report_Generator SHALL write the report to the path returned
   by the Output_Path_Resolver and SHALL NOT modify, truncate,
   rename, or delete any pre-existing file at any other path under
   `reports/`.
5. THE Report_Generator SHALL print the resolved output path to
   standard output on success.
6. IF the parent directory of the resolved output path does not
   exist, THEN THE Report_Generator SHALL create the directory
   tree (recursively) before writing the file.

### Requirement 11: Test coverage to be implemented later

**User Story:** As a maintainer, I want the future Implementation_Phase
to ship two well-scoped pytest files that exercise every read-side
behaviour, every selection rule, every comparison rule, every anomaly
rule, every output-path rule, and the legacy-row compatibility path,
so that future refactors do not silently break the report.

#### Acceptance Criteria

1. THE Test_Suite SHALL include a file
   `tests/test_compare_train_profiles.py` that covers the latest-run,
   best-run, fastest-run, and latest-report-grade selections per
   profile, the Report-Grade Candidate listing, the strict-vs-
   contextual classification reuse from Phase 1, the four required
   Comparison_Pairs, the missing-fields handling per Requirement 9,
   the legacy `unknown`-profile compatibility path per Requirement 3,
   and the CLI behaviour for `--profile`, `--latest-only`,
   `--include-unknown`, and `--output`.
2. THE Test_Suite SHALL include a file
   `tests/test_profile_anomaly_detection.py` that covers each
   anomaly rule listed in Requirement 7 with at least one positive
   case (the rule fires) and at least one negative case (the rule
   does not fire), plus the `No anomalies detected.` rendering when
   no rule fires.
3. THE Test_Suite SHALL include at least one test that asserts the
   non-overwrite behaviour from Requirement 10.3 by creating an
   existing file at the candidate path inside `tmp_path` and
   verifying the resolved path uses the `_2.md` suffix.
4. WHEN the new tests execute, THE Test_Suite SHALL use only
   `tmp_path` for any filesystem fixtures and SHALL NOT read from or
   write to the real `experiments/run_history/` tree, the real
   `reports/experiment_logs/` directory, or any real model or data
   directory.
5. WHEN the new tests execute, THE Test_Suite SHALL NOT invoke real
   training, real CUDA, or any network call, and SHALL complete in
   under sixty seconds.

### Requirement 12: Documentation update to be implemented later

**User Story:** As a new contributor, I want
`reports/experiment_logs/README.md` to explain how to run the report
script, what strict and contextual comparisons mean, what each anomaly
warning means, where reports are saved, and how this supports academic
reporting, so that I can use and trust the report without reading the
source.

#### Acceptance Criteria

1. THE Implementation_Phase SHALL update
   `reports/experiment_logs/README.md` to describe how to run the
   CLI_Script, including the four CLI_Flags and an example
   invocation.
2. THE Implementation_Phase SHALL update
   `reports/experiment_logs/README.md` to define Strict_Comparison
   and Contextual_Comparison in plain language and to explain why
   contextual comparisons are never reported as confirmed
   improvements.
3. THE Implementation_Phase SHALL update
   `reports/experiment_logs/README.md` to list every anomaly warning
   from Requirement 7 with a one-line plain-language explanation.
4. THE Implementation_Phase SHALL update
   `reports/experiment_logs/README.md` to state that reports are
   written under `reports/experiment_logs/` with the date prefix and
   non-overwrite suffix from Requirement 10.
5. THE Implementation_Phase SHALL update
   `reports/experiment_logs/README.md` to note that the report is
   intended to support the academic report by surfacing
   report-grade candidates and by labelling every cross-profile
   delta as contextual.

### Requirement 13: Work-journal entry to be implemented later

**User Story:** As the project owner, I want a dated work-journal entry
that records what was done for this feature, so that the rationale and
outcomes are searchable later for the academic report.

#### Acceptance Criteria

1. THE Implementation_Phase SHALL append to
   `.ai-context/journal/YYYY-MM-DD_train_profile_comparison.md`,
   where `YYYY-MM-DD` is the actual implementation date.
2. WHEN the journal entry is written, THE Work_Journal SHALL include
   the sections Date, Spec name, Goal, Files inspected, Files
   changed, Important design decisions, Commands added, Tests added,
   Test results, Known limitations, and Next steps.
3. IF a journal file with the same name already exists, THEN THE
   Work_Journal SHALL append a new dated section to that file
   rather than overwriting the existing content.

### Requirement 14: Implementation safety constraints

**User Story:** As the project owner, I want the future
Implementation_Phase to stay lightweight, read-only, and
non-destructive, so that adding a comparison report cannot damage
existing artifacts or grow the dependency footprint.

#### Acceptance Criteria

1. THE Implementation_Phase SHALL NOT execute real training, real
   CUDA, or any real network call as part of generating the
   comparison report.
2. THE Implementation_Phase SHALL NOT modify, move, rename,
   truncate, or delete any file under `data/`, `models/`,
   `reports/figures/`, `experiments/run_history/quick/`,
   `experiments/run_history/full/`, `experiments/run_history/smoke/`,
   `experiments/run_history/quick_cpu/`,
   `experiments/run_history/quick_gpu/`,
   `experiments/run_history/full_cpu/`, or
   `experiments/run_history/full_gpu/`.
3. THE Implementation_Phase SHALL NOT modify
   `experiments/run_history/index.csv`, any per-run `run.json`, or
   any per-run summary Markdown file.
4. THE Implementation_Phase SHALL NOT introduce any new third-party
   dependency such as MLflow, Weights & Biases, DVC, Prefect, or
   Hypothesis.
5. THE Implementation_Phase SHALL prefer the Python standard library
   for all logic and SHALL use `pandas` only when it is already a
   project dependency AND the use case clearly justifies it
   (for example, large tabular operations that the standard library
   would render unreadable).
6. THE Implementation_Phase SHALL NOT mark any model as final as
   part of the comparison-report changes.
7. THE Implementation_Phase SHALL NOT redesign or modify any
   Phase_1_Symbol or any column in
   `experiments/run_history/index.csv`; Phase 1 is treated as
   frozen.
