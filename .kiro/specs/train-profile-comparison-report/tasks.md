# Implementation Plan: train-profile-comparison-report

## Overview

This plan turns the approved `requirements.md` (R1–R14) and `design.md`
(Properties 1–20, full test plan, error catalog, component contracts)
into small, traceable, non-destructive Python coding tasks for the future
**Implementation_Phase** (Codex). The implementation stays on Python
stdlib only (R14.4, R14.5), is strictly read-only with respect to
`experiments/run_history/`, raw data, models, and report figures (R3.6,
R14.2, R14.3), and never executes real training, real CUDA, or any
network call (R14.1, R11.5). Phase 1 utilities in
`src/utils/run_history.py` are treated as **frozen** (R14.7).

This Kiro session produces only the four spec documents under
`.kiro/specs/train-profile-comparison-report/` (R1.1, R1.2). The tasks
below describe what the Implementation_Phase will do later; nothing in
`src/`, `tests/`, `reports/`, `experiments/`, `data/`, `models/`, or
`.ai-context/` is created or modified by this Kiro session.

The implementation language is **Python** (matches the design).

## Wave structure

Tasks are grouped by orchestration wave. The dispatch tool can
parallelize sub-tasks **within** a wave only when they touch different
files. Almost every Wave 1–Wave 3 sub-task modifies a single file
(`src/evaluation/compare_train_profiles.py`), so those sub-tasks are
serialized in the dependency graph at the bottom of this file even
though they live under the same wave heading here. Test sub-tasks
similarly serialize within `tests/test_compare_train_profiles.py` and
`tests/test_profile_anomaly_detection.py`.

- **Wave 1** — Package skeleton, CLI, and shared structures.
- **Wave 2** — Pure read-side components (filter, group, selector).
- **Wave 3** — Comparison and anomaly engines.
- **Wave 4** — Report rendering, output-path resolver, and `main` wiring.
- **Wave 5** — Documentation update and work-journal entry.
- **Wave 7** — Final verification checkpoint.

Note: there is no separate "Wave 6 — Test suite". The required test
sub-tasks are interleaved with the implementation sub-tasks they
validate, in Waves 1–4 (each marked with the `*` postfix per the
Notes section at the bottom of this file). The numbering jumps from
Wave 5 to Wave 7 to preserve the historical wave IDs used in the
dependency graph at the bottom of this file.

Each leaf task lists the files it touches and the requirement IDs /
design properties it implements or validates. No task in this plan may
run real training, modify Phase 1 source files, mutate
`experiments/run_history/index.csv`, mutate any per-run `run.json` or
summary Markdown file, or introduce new pip dependencies.

## Tasks

- [ ] 1. Wave 1 — Package skeleton, CLI, and shared structures

  - [ ] 1.1 Create `src/evaluation/` package and the empty `__init__.py`
    - Create the directory `src/evaluation/` if it does not already
      exist and add an empty `src/evaluation/__init__.py` package
      marker. If either already exists, leave it untouched (R14.2).
    - Files: creates `src/evaluation/__init__.py` (and the parent
      directory if missing).
    - _Requirements: R1.2, R14.2_

  - [ ] 1.2 Create the `compare_train_profiles.py` module skeleton
    - Create `src/evaluation/compare_train_profiles.py` with the
      module docstring, the explicit Phase 1 import block
      (`from src.utils.run_history import load_run_history,
      classify_comparison, compare_two_runs,
      canonical_evaluation_protocol, EvaluationProtocol`), the stdlib
      imports (`argparse`, `dataclasses`, `datetime`, `math`,
      `pathlib`, `sys`, `typing`), the module-level constants
      `KNOWN_PROFILES = ("quick_cpu", "quick_gpu", "full_cpu",
      "full_gpu")`, `RUN_ROW_COLUMNS` (the nineteen-column tuple from
      design Property 16), `PAIR_DEFS` (the four-pair fixed table
      from the Pair_Builder section), and the empty
      `def main(argv=None) -> int: ...` placeholder.
    - The file MUST NOT import any private Phase 1 helper, MUST NOT
      import `pandas`, MUST NOT import `hypothesis`, and MUST NOT
      import any module under `src.models.*` (R3.6, R14.4, R14.5,
      R14.7).
    - Files: creates `src/evaluation/compare_train_profiles.py`.
    - _Requirements: R3.1, R3.2, R3.3, R3.4, R3.6, R14.4, R14.5, R14.7_

  - [ ] 1.3 Implement `parse_args`
    - Add `parse_args(argv: list[str] | None = None) ->
      argparse.Namespace` per the design's Components section.
      Wire the four flags exactly: `--profile` with
      `choices=KNOWN_PROFILES` and `action="append"` (repeatable);
      `--latest-only` and `--include-unknown` as boolean store-true
      flags; `--output` as a string. Enforce the `.md` suffix on
      `--output` via `parser.error(...)` so the script exits with a
      non-zero status and an explicit error message naming the
      offending value.
    - Files: modifies `src/evaluation/compare_train_profiles.py`.
    - _Requirements: R2.1, R2.2, R2.3, R2.6, R2.8, R2.11, R2.12, R2.13_

  - [ ]* 1.4 Write tests for CLI flag parsing
    - **Property 2: --profile is repeatable and accumulates**
    - **Validates: Requirements R2.2, R2.3**
    - Add deterministic pytest cases that call `parse_args` directly
      with hand-crafted argv lists for: a single `--profile`, two
      repeated `--profile` values (asserting the resulting set
      equals the input set), all four flags combined,
      `--output foo.md` (accepted), `--output foo.txt` (rejected
      with non-zero exit and message naming the offending value),
      and an unknown profile value (rejected via `argparse.choices`).
      Use `pytest.raises(SystemExit)` and capture stderr for the
      rejection cases.
    - Files: modifies `tests/test_compare_train_profiles.py`.
    - _Requirements: R2.2, R2.3, R2.11, R2.12, R2.13, R11.1_

  - [ ] 1.5 Add the three frozen dataclasses
    - Add `@dataclass(frozen=True)` declarations for
      `ProfileSelections` (fields `profile: str`, `latest: dict |
      None`, `best: dict | None`, `fastest: dict | None`,
      `latest_report_grade: dict | None`, `all_runs: list[dict]`),
      `ComparisonPair` (fields `label: str`, `purpose: str`,
      `profile_left: str`, `profile_right: str`, `run_left: dict |
      None`, `run_right: dict | None`, `classification: str`,
      `comparison: dict | None`, `incomparable_reason: str`), and
      `AnomalyWarning` (fields `code: str`, `message: str`).
    - Add the module-level `PAIR_DEFS` table (label A/B/C/D with
      profile_left, profile_right, and the verbatim `purpose`
      string from the design).
    - Files: modifies `src/evaluation/compare_train_profiles.py`.
    - _Requirements: R5.1, R5.2, R5.3, R5.4_

- [ ] 2. Wave 2 — Pure read-side components

  - [ ] 2.1 Implement `filter_records` (Profile_Filter)
    - Add `def filter_records(records, *, selected_profiles,
      include_unknown) -> list[dict]` per the design. Read each
      row's `train_profile` via
      `str(row.get("train_profile", "")).strip().lower()`. When
      `selected_profiles is None`, the four `KNOWN_PROFILES` are in
      scope; otherwise the supplied set is in scope. The literal
      `"unknown"` is in scope only when `include_unknown` is True.
      Function MUST be pure (no disk reads, no input mutation).
    - Files: modifies `src/evaluation/compare_train_profiles.py`.
    - _Requirements: R2.4, R2.5, R2.9, R2.10_

  - [ ]* 2.2 Write tests for filter scope membership
    - **Property 1: Filter scope membership**
    - **Validates: Requirements R2.4, R2.5, R2.9, R2.10**
    - Hand-crafted fixtures with mixed-profile records (including
      `"unknown"` rows). Assert: default scope = four known
      profiles; explicit `selected_profiles={"quick_gpu"}` keeps
      only quick_gpu; `include_unknown=True` adds the `unknown` row;
      `include_unknown=False` excludes it; combination of selected +
      include_unknown is the union per the property statement.
    - Files: modifies `tests/test_compare_train_profiles.py`.
    - _Requirements: R2.4, R2.5, R2.9, R2.10, R11.1_

  - [ ] 2.3 Implement `group_by_profile`
    - Add `def group_by_profile(records: list[dict]) -> dict[str,
      list[dict]]` per the design. The function returns a dict
      keyed by the literal lowercased `train_profile` value
      (`quick_cpu` / `quick_gpu` / `full_cpu` / `full_gpu` /
      `unknown`) with the list of matching records as the value.
      Empty groups are NOT created — the Report_Generator handles
      empty rows for missing profiles via the `-` marker.
    - Files: modifies `src/evaluation/compare_train_profiles.py`.
    - _Requirements: R4.6_

  - [ ] 2.4 Implement `select_per_profile` (Profile_Selector)
    - Add `def select_per_profile(profile, runs, *, latest_only) ->
      ProfileSelections` per the design's Profile_Selector section.
      Add a small private helper `_finite_float_or_none(value)` that
      returns `float(str(value))` only when the parsed value is
      finite (`math.isfinite`); otherwise returns `None`. Use this
      helper for `holdout_f1_macro` (best) and `runtime_seconds`
      (fastest). For fastest, additionally require strictly-positive
      runtime. For `latest_report_grade`, match
      `str(row.get("report_grade", "")).strip().lower() == "true"`.
      When `latest_only is True`, first reduce `runs` to the single
      maximum-`timestamp` record, then derive the four selections
      from that single run. Sort `all_runs` by `timestamp`
      descending. NEVER fabricate a record; missing selection ⇒
      `None`.
    - Files: modifies `src/evaluation/compare_train_profiles.py`.
    - _Requirements: R2.7, R3.5, R4.1, R4.2, R4.3, R4.4, R4.6_

  - [ ]* 2.5 Write test for latest-only collapse
    - **Property 3: --latest-only collapses each group to its newest run**
    - **Validates: Requirements R2.7**
    - Hand-crafted three-run fixture with distinct timestamps. Call
      `select_per_profile(profile, runs, latest_only=True)` and
      assert `all_runs == [newest_run]`, and that every selection
      field is either `newest_run` or `None`.
    - Files: modifies `tests/test_compare_train_profiles.py`.
    - _Requirements: R2.7, R11.1_

  - [ ]* 2.6 Write test for latest selection
    - **Property 4: Latest selection is the maximum-timestamp record**
    - **Validates: Requirements R4.1**
    - Use a small `random.Random(seed)` to shuffle a 4-element list
      with known max timestamp; assert `latest` is that record.
      Test the empty case: `latest is None`.
    - Files: modifies `tests/test_compare_train_profiles.py`.
    - _Requirements: R4.1, R11.1_

  - [ ]* 2.7 Write test for best selection
    - **Property 5: Best selection is the maximum-`holdout_f1_macro` record**
    - **Validates: Requirements R4.2**
    - Hand-crafted fixture with mixed populated / missing /
      non-numeric / `nan` / `inf` `holdout_f1_macro` values; assert
      `best` is the record with the maximum finite value, or `None`
      when none parse to a finite float.
    - Files: modifies `tests/test_compare_train_profiles.py`.
    - _Requirements: R4.2, R11.1_

  - [ ]* 2.8 Write test for fastest selection
    - **Property 6: Fastest selection is the minimum strictly-positive runtime**
    - **Validates: Requirements R4.3**
    - Hand-crafted fixture covering: a strictly-positive runtime
      winner, a `0.0` runtime that MUST be excluded, a negative
      runtime that MUST be excluded, an empty runtime, a `nan`
      runtime, and a non-numeric runtime; assert `fastest` is the
      smallest strictly-positive value, or `None` when none qualify.
    - Files: modifies `tests/test_compare_train_profiles.py`.
    - _Requirements: R4.3, R11.1_

  - [ ]* 2.9 Write test for latest-report-grade selection
    - **Property 7: Latest-report-grade selection is the maximum-timestamp report-grade record**
    - **Validates: Requirements R4.4**
    - Fixture mixing `report_grade` values `"True"`, `"true"`,
      `"TRUE"`, `"False"`, `""`, missing; assert
      `latest_report_grade` is the maximum-`timestamp` row whose
      lowercased value is exactly `"true"`, or `None` when none
      qualify.
    - Files: modifies `tests/test_compare_train_profiles.py`.
    - _Requirements: R4.4, R11.1_

- [ ] 3. Wave 3 — Comparison and anomaly engines

  - [ ] 3.1 Implement `_incomparable_reason` helper
    - Add the display-only helper from the design that returns
      `"Reason: different dataset_signature"` when
      `dataset_signature` differs, `"Reason: different
      split_protocol"` when `split_protocol` differs, otherwise
      `"Reason: incomparable per Phase 1 classify_comparison"`.
      The helper MUST NOT re-implement `classify_comparison`; it
      only inspects the two records to produce a human-readable
      reason string.
    - Files: modifies `src/evaluation/compare_train_profiles.py`.
    - _Requirements: R3.4, R6.4_

  - [ ] 3.2 Implement `build_required_pairs` (Pair_Builder)
    - Add `def build_required_pairs(selections) ->
      list[ComparisonPair]` per the design's Pair_Builder section.
      For each entry in `PAIR_DEFS` (A, B, C, D), read the `latest`
      Run_Record from `selections[profile_left]` and
      `selections[profile_right]`. When either side is `None`, set
      `classification = "no_comparison"`, `comparison = None`, and
      `incomparable_reason = ""`. Otherwise call
      `classify_comparison(left, right)` (verbatim) and
      `compare_two_runs(left, right)`; when classification is
      `"incomparable"`, populate `incomparable_reason` via the
      helper from 3.1. Return the four pairs in alphabetical label
      order (A, B, C, D).
    - Files: modifies `src/evaluation/compare_train_profiles.py`.
    - _Requirements: R3.2, R3.3, R3.4, R5.1, R5.2, R5.3, R5.4, R5.5, R6.1_

  - [ ]* 3.3 Write test for pair classification
    - **Property 10: Pair classification matches `classify_comparison` verbatim**
    - **Validates: Requirements R3.4, R5.5, R6.1**
    - Build a `selections` dict where (i) all four pairs have both
      sides — assert the `classification` field equals the literal
      returned by `classify_comparison(left, right)`; (ii) one side
      missing — assert `classification == "no_comparison"` and
      `comparison is None`. Cover at least one strict-eligible pair
      and one incomparable pair (different `dataset_signature`) so
      the verbatim reuse is proved.
    - Files: modifies `tests/test_compare_train_profiles.py`.
    - _Requirements: R3.4, R5.5, R6.1, R11.1_

  - [ ] 3.4 Implement `detect_anomalies` (Anomaly_Detector)
    - Add `def detect_anomalies(records, grouped, selections, *,
      include_unknown) -> list[AnomalyWarning]` per the design's
      Anomaly_Detector section. Implement private helpers for each
      rule clause (7.1 through 7.10) and call them in clause order
      (R7.12). Rules 7.1, 7.2, 7.3 share the latest-vs-immediately-
      previous-strict-eligible anchor: per profile, sort by
      `timestamp` ascending, identify `latest` (max timestamp), then
      scan backwards through earlier runs in descending timestamp
      order for the first `prev` such that
      `classify_comparison(prev, latest) == "strict"`; only that
      single `(prev, latest)` pair is examined. Rules 7.4–7.8 are
      per-record. Rules 7.9 and 7.10 are per-cross-profile-pair on
      the `latest` selections of the matching profiles. NEVER
      short-circuit: every rule is evaluated against every
      applicable input. Each warning's `message` MUST name every
      identifier the clause requires (both `run_id`s, the relevant
      delta, the relevant profile names, and rule 7.10 includes the
      literal note "quick split may be overfitting").
    - Each warning's `code` MUST be one of the following stable
      string identifiers, mapped one-to-one with the Requirement 7
      clause it implements:

      | Clause | Stable `code` |
      |---|---|
      | 7.1  | `metric_drop` |
      | 7.2  | `accuracy_up_f1_down` |
      | 7.3  | `runtime_change` |
      | 7.4  | `missing_dataset_signature` |
      | 7.5  | `missing_split_protocol` |
      | 7.6  | `missing_best_model` |
      | 7.7  | `unknown_train_profile` |
      | 7.8  | `report_grade_missing_f1` |
      | 7.9  | `gpu_slower_than_cpu` |
      | 7.10 | `quick_beats_full_f1` |

      These stable codes make tests clearer and reports easier
      to debug. Define them as module-level string constants
      inside `compare_train_profiles.py` (one constant per code,
      named after the value, e.g. `ANOMALY_CODE_METRIC_DROP =
      "metric_drop"`) so the per-rule helpers and the test suite
      can refer to the same identifier symbolically.
    - Files: modifies `src/evaluation/compare_train_profiles.py`.
    - _Requirements: R3.2, R3.4, R7.1, R7.2, R7.3, R7.4, R7.5, R7.6,
      R7.7, R7.8, R7.9, R7.10, R7.11, R7.12_

  - [ ]* 3.5 Write per-rule positive and negative tests for anomaly rule 7.1
    - **Property 12: Anomaly rule firing matches the rule predicate (rule 7.1)**
    - **Validates: Requirements R7.1**
    - Positive: Profile_Group with two strict-eligible runs where
      the latest's `holdout_f1_macro` is more than 0.02 lower than
      the previous; assert the warning fires with
      `code == "metric_drop"` and the message names both
      `run_id`s, the delta, and the profile. Negative: same
      fixture with a 0.01 drop (no warning). Place tests in
      `tests/test_profile_anomaly_detection.py`.
    - Files: modifies `tests/test_profile_anomaly_detection.py`.
    - _Requirements: R7.1, R11.2_

  - [ ]* 3.6 Write per-rule positive and negative tests for anomaly rule 7.2
    - **Property 12: Anomaly rule firing matches the rule predicate (rule 7.2)**
    - **Validates: Requirements R7.2**
    - Positive: latest run has higher `holdout_accuracy` AND lower
      `holdout_f1_macro` than the previous strict-eligible run;
      assert warning fires with `code == "accuracy_up_f1_down"`
      and the message names both `run_id`s and both deltas.
      Negative: both metrics move the same direction (no warning).
    - Files: modifies `tests/test_profile_anomaly_detection.py`.
    - _Requirements: R7.2, R11.2_

  - [ ]* 3.7 Write per-rule positive and negative tests for anomaly rule 7.3
    - **Property 12: Anomaly rule firing matches the rule predicate (rule 7.3)**
    - **Validates: Requirements R7.3**
    - Positive: runtime delta exceeds ±50% between the two
      strict-eligible runs (test both directions); assert warning
      fires with `code == "runtime_change"` and the message
      includes the percent delta. Negative: runtime delta within
      ±50% (no warning). Negative: missing `runtime_seconds` on
      either side (no warning).
    - Files: modifies `tests/test_profile_anomaly_detection.py`.
    - _Requirements: R7.3, R11.2_

  - [ ]* 3.8 Write per-rule positive and negative tests for anomaly rules 7.4, 7.5, 7.6
    - **Property 12: Anomaly rule firing matches the rule predicate (rules 7.4, 7.5, 7.6)**
    - **Validates: Requirements R7.4, R7.5, R7.6**
    - Positive cases: a record with empty / whitespace-only
      `dataset_signature`, then `split_protocol`, then `best_model`;
      assert one warning per rule per offending `run_id` and assert
      the `code` field equals `"missing_dataset_signature"`,
      `"missing_split_protocol"`, and `"missing_best_model"`
      respectively. Negative: all three populated (no warning).
    - Files: modifies `tests/test_profile_anomaly_detection.py`.
    - _Requirements: R7.4, R7.5, R7.6, R11.2_

  - [ ]* 3.9 Write per-rule positive and negative tests for anomaly rules 7.7, 7.8
    - **Property 12: Anomaly rule firing matches the rule predicate (rules 7.7, 7.8)**
    - **Validates: Requirements R7.7, R7.8**
    - 7.7 Positive: an `unknown`-profile run included via
      `include_unknown=True`; assert warning with
      `code == "unknown_train_profile"`. 7.7 Negative: same fixture
      with `include_unknown=False` (no warning, the run is out of
      scope). 7.8 Positive: `report_grade == "True"` and
      `holdout_f1_macro` empty; assert warning with
      `code == "report_grade_missing_f1"`. 7.8 Negative:
      `report_grade == "True"` with populated F1 (no warning).
    - Files: modifies `tests/test_profile_anomaly_detection.py`.
    - _Requirements: R7.7, R7.8, R11.2_

  - [ ]* 3.10 Write per-rule positive and negative tests for anomaly rules 7.9, 7.10
    - **Property 12: Anomaly rule firing matches the rule predicate (rules 7.9, 7.10)**
    - **Validates: Requirements R7.9, R7.10**
    - 7.9 Positive: latest `quick_gpu` runtime strictly greater than
      latest `quick_cpu`; assert warning with
      `code == "gpu_slower_than_cpu"` naming both `run_id`s, the
      delta, and both profiles. Repeat for `full_*`. 7.9 Negative:
      GPU faster than CPU (no warning). 7.10 Positive:
      `quick_cpu.holdout_f1_macro - full_cpu.holdout_f1_macro >
      0.03`; assert warning with `code == "quick_beats_full_f1"`
      and message including the literal note "quick split may be
      overfitting". 7.10 Negative: difference ≤ 0.03 (no warning).
    - Files: modifies `tests/test_profile_anomaly_detection.py`.
    - _Requirements: R7.9, R7.10, R11.2_

  - [ ]* 3.11 Write tests for the no-short-circuit rule
    - **Property 13: Anomaly detector emits every applicable warning**
    - **Validates: Requirements R7.11, R7.12**
    - Build one fixture that simultaneously triggers at least three
      different rules (e.g. 7.4 missing dataset_signature on one
      run, 7.6 missing best_model on another, and 7.9 GPU slower
      than CPU on the latest pair). Assert every triggered rule
      appears in the returned list and that the order in the list
      respects the clause order from Requirement 7.
    - Files: modifies `tests/test_profile_anomaly_detection.py`.
    - _Requirements: R7.11, R7.12, R11.2_

- [ ] 4. Checkpoint — Wave 1–3 components compile and unit tests pass
  - Ensure all tests pass, ask the user if questions arise.

- [ ] 5. Wave 4 — Report rendering, output-path resolver, and main wiring

  - [ ] 5.1 Implement the run-row column renderer
    - Add a private helper `_render_run_row(record: dict | None) ->
      str` that emits a single Markdown table row using the
      nineteen columns of `RUN_ROW_COLUMNS` in the exact order from
      design Property 16. When `record is None`, every cell is the
      literal `-`. When a cell value is missing, empty, or
      whitespace-only, render it as the literal `-` (R9.2). The
      `selected_models` cell renders the value already serialized
      by Phase 1 in `index.csv`, byte-for-byte (R9.3). Add a
      companion `_render_table_header() -> str` returning the
      header line and the alignment line for the nineteen columns.
    - Files: modifies `src/evaluation/compare_train_profiles.py`.
    - _Requirements: R9.1, R9.2, R9.3_

  - [ ] 5.2 Implement section helpers and the strict-comparison scanner
    - Add private helpers `_render_per_profile_table(title,
      selections, attr)` for sections 4–6, `_render_comparison_entry
      (label, left, right, delta_kind, comparison,
      incomparable_reason)` for sections 7, 8, 9, and the Pair
      subsections of section 10, `_find_strict_pair(profile, runs)`
      that returns the latest-vs-immediately-previous-strict-
      eligible `(prev, latest)` pair for the strict-comparison
      section (mirroring the Anomaly_Detector anchor logic),
      `_render_strict_section(grouped)`, and
      `_render_anomaly_section(anomalies)`. The
      `_render_comparison_entry` helper writes the classification-
      labelled one-line summary plus the two nineteen-column row
      blocks; for `[contextual]` and `[incomparable]` entries the
      summary line ends with the literal suffix `Not a confirmed
      improvement.`; `[incomparable]` entries omit numeric deltas
      and include the `Reason: ...` phrase. When at least one side
      is missing, the helper emits the literal line `No comparison
      available.` and no row blocks.
    - Files: modifies `src/evaluation/compare_train_profiles.py`.
    - _Requirements: R5.5, R6.1, R6.2, R6.3, R6.4, R6.5, R6.6, R6.7,
      R7.13, R8.4, R9.1_

  - [ ] 5.3 Implement `render_report` (Report_Generator)
    - Add `def render_report(*, records_in_scope, grouped,
      selections, pairs, anomalies, selected_profiles_in_scope,
      output_path, generation_date, include_unknown, latest_only)
      -> str` per the design's Report_Generator section. Emit, in
      this exact order: the title `# Train Profile Comparison
      Report`, the metadata block (generation date, output path,
      profiles in scope, source one-liner), then the twelve
      top-level `##` sections in the exact order from R8.3 / design
      Property 14. Under `## Contextual Cross-Profile Comparisons`,
      emit the four `### Pair X: <left> vs <right>` subsections in
      alphabetical label order (R8.4). Empty sections still emit
      their header followed by either a literal `-` line or
      `No data available.` (R8.5). The summary paragraph in
      `## Summary` MUST NOT use the words `improved`, `improvement`,
      `better`, `superior`, or `outperforms` (R6.7). Do NOT emit
      any additional top-level `##` section beyond the twelve
      enumerated ones (R8.6).
    - Files: modifies `src/evaluation/compare_train_profiles.py`.
    - _Requirements: R6.7, R7.12, R7.13, R8.1, R8.2, R8.3, R8.4,
      R8.5, R8.6, R9.1, R9.2, R9.3_

  - [ ]* 5.4 Write tests for empty-selection rendering
    - **Property 9: Empty selections render the explicit '-' marker**
    - **Validates: Requirements R4.6, R9.2**
    - Build a `selections` fixture where one profile has no runs
      (all selection fields are `None`); render the report and
      assert the corresponding row in each per-profile section is
      a single `|`-delimited row whose nineteen cells are all the
      literal `-`.
    - Files: modifies `tests/test_compare_train_profiles.py`.
    - _Requirements: R4.6, R9.2, R11.1_

  - [ ]* 5.5 Write tests for the comparison-rendering rules
    - **Property 11: Comparison rendering rules by classification**
    - **Validates: Requirements R6.2, R6.3, R6.4, R6.5, R6.7**
    - Three fixtures: a `[strict]` pair (no `Not a confirmed
      improvement.` suffix; uses neutral comparative wording
      allowed), a `[contextual]` pair (carries the suffix; no
      banned words), and an `[incomparable]` pair (carries the
      suffix and a `Reason:` phrase; no numeric metric/runtime
      delta in the summary). Assert each rendered entry contains
      the expected label and suffix and lacks any of the banned
      words `improved`, `improvement`, `better`, `superior`,
      `outperforms` (case-insensitive) on contextual / incomparable
      entries.
    - Files: modifies `tests/test_compare_train_profiles.py`.
    - _Requirements: R6.2, R6.3, R6.4, R6.5, R6.7, R11.1_

  - [ ]* 5.6 Write tests for the section layout and pair subsection order
    - **Property 14: Section layout is exactly the twelve fixed top-level sections**
    - **Property 15: Pair subsections under section 10 in alphabetical order**
    - **Validates: Requirements R5.1, R5.2, R5.3, R5.4, R8.1, R8.3, R8.4, R8.5, R8.6**
    - Render the report with a representative fixture and use a
      regex over the output to extract every `^## ` line and every
      `^### Pair ` line. Assert the `^## ` sequence equals the
      twelve titles in the exact required order, and the
      `^### Pair ` sequence equals the four titles in alphabetical
      label order.
    - Files: modifies `tests/test_compare_train_profiles.py`.
    - _Requirements: R5.1, R5.2, R5.3, R5.4, R8.1, R8.3, R8.4, R8.5,
      R8.6, R11.1_

  - [ ]* 5.7 Write tests for the run-row column schema
    - **Property 16: Run-row column schema is the same nineteen columns in the same order**
    - **Validates: Requirements R9.1, R9.2, R9.3**
    - Render the report with a fixture covering at least one row
      under each of the per-profile tables, the report-grade
      candidates table, and a comparison entry's two row blocks.
      Parse each Markdown row, split on `|`, and assert the
      nineteen cells map to the columns of `RUN_ROW_COLUMNS` in
      the exact order. Assert empty / missing cells render as the
      literal `-` and that `selected_models` passes through the
      Phase 1 serialization byte-for-byte.
    - Files: modifies `tests/test_compare_train_profiles.py`.
    - _Requirements: R9.1, R9.2, R9.3, R11.1_

  - [ ]* 5.8 Write test for the report-grade candidates listing
    - **Property 8: Report-Grade Candidates section lists every report-grade record**
    - **Validates: Requirements R4.5**
    - Fixture mixing rows with `report_grade ∈ {"True", "true",
      "False", ""}` across multiple profiles. Render the report
      and assert the `## Report-Grade Candidates` section contains
      exactly the rows whose lowercased `report_grade` is `"true"`,
      regardless of `train_profile`.
    - Files: modifies `tests/test_compare_train_profiles.py`.
    - _Requirements: R4.5, R11.1_

  - [ ]* 5.9 Write test for the empty Anomaly Warnings rendering
    - **Property 20: Anomaly Warnings empty case**
    - **Validates: Requirements R7.13**
    - Fixture that triggers zero anomaly warnings; render the
      report and assert the `## Anomaly Warnings` section body
      equals the literal text `No anomalies detected.`.
    - Files: modifies `tests/test_profile_anomaly_detection.py`.
    - _Requirements: R7.13, R11.2_

  - [ ] 5.10 Implement `resolve_output_path` (Output_Path_Resolver)
    - Add `def resolve_output_path(*, cli_output, today,
      project_root) -> Path` per the design. When `cli_output is
      None`, the candidate is
      `project_root / "reports" / "experiment_logs" /
      f"{today}_train_profile_comparison.md"`. When `cli_output` is
      supplied, the candidate is `Path(cli_output)` (resolved
      against `project_root` if relative). When the candidate
      already exists on disk, append the smallest integer N ≥ 2 as
      `_N` immediately before `.md` for which the resulting path
      does not exist; cap the loop at N = 1024 and raise
      `RuntimeError` with a clear message when the cap is hit. The
      function does NOT create the parent directory; the caller
      handles that.
    - Files: modifies `src/evaluation/compare_train_profiles.py`.
    - _Requirements: R10.1, R10.2, R10.3_

  - [ ]* 5.11 Write tests for the output path resolver
    - **Property 17: Output_Path_Resolver picks the correct path**
    - **Validates: Requirements R10.1, R10.2, R10.3**
    - All cases use `tmp_path` fixtures only (R11.4). Assert: with
      `cli_output=None` and no pre-existing file, the resolver
      returns the date-prefixed default path; with `cli_output`
      set to a relative `.md` path, the resolver returns the
      project-rooted path; pre-create the candidate file and assert
      the resolver returns the same base with the `_2.md` suffix
      (R11.3); pre-create both the candidate and `_2.md` and
      assert the resolver returns `_3.md`. Do not test the cap
      behaviour with 1024 real files; instead simulate the cap via
      a stub that always reports existence and assert the
      resolver raises `RuntimeError`.
    - Files: modifies `tests/test_compare_train_profiles.py`.
    - _Requirements: R10.1, R10.2, R10.3, R11.3, R11.4_

  - [ ] 5.12 Implement `main` and wire everything together
    - Replace the placeholder `main(argv=None) -> int` with the
      full wiring per the design's `main` section. The signature
      MUST be:

      ```python
      def main(
          argv=None,
          *,
          project_root: Path | None = None,
          today: str | None = None,
      ) -> int: ...
      ```

      Behaviour:
      - Parse args via `parse_args(argv)`.
      - When `project_root is None`, resolve it via
        `Path(__file__).resolve().parents[2]`. When the caller
        passes `project_root` (used by tests), use that value
        verbatim.
      - When `today is None`, compute it via
        `datetime.now().strftime("%Y-%m-%d")`. When the caller
        passes `today` (used by tests), use that value verbatim.
      - Call `load_run_history` per its existing Phase 1
        signature (see implementation note in the Notes section
        at the bottom of this file — do NOT hard-code
        `limit=None` if the real Phase 1 signature does not
        accept it; never modify `src/utils/run_history.py`).
      - Apply `filter_records`, `group_by_profile`,
        `select_per_profile` per profile in scope,
        `build_required_pairs`, `detect_anomalies`.
      - Call `resolve_output_path(cli_output=args.output,
        today=today, project_root=project_root)`.
      - `output_path.parent.mkdir(parents=True, exist_ok=True)`
        (R10.6).
      - Render via `render_report(...)`, write via
        `output_path.write_text(body, encoding="utf-8")`, print
        `output_path.as_posix()` to stdout (R10.5), return `0`.
      - Add `if __name__ == "__main__": sys.exit(main())` at the
        module footer. This footer passes no kwargs, so production
        invocations (`python src/evaluation/compare_train_profiles.py`)
        keep their existing behaviour exactly. The keyword-only
        `project_root` and `today` parameters exist solely as a
        test hook so the end-to-end test in 5.13 can drive
        `main` against a `tmp_path` fixture without monkey-
        patching the real project root.
    - Files: modifies `src/evaluation/compare_train_profiles.py`.
    - _Requirements: R2.1, R3.1, R3.5, R10.4, R10.5, R10.6_

  - [ ]* 5.13 Write end-to-end test for `main`
    - **Property 18: Read-only filesystem invariant**
    - **Validates: Requirements R3.6, R10.4, R14.2, R14.3**
    - Build a fixture run-history tree under `tmp_path` with the
      shape `tmp_path/experiments/run_history/{quick_cpu, ...}/
      <run_id>/run.json` plus a fixture
      `tmp_path/experiments/run_history/index.csv`. Snapshot the
      bytes of every file in that tree. Call `main(argv=[],
      project_root=tmp_path, today='2026-05-20')` directly using
      the new keyword-only test hook from Task 5.12 — do NOT
      monkey-patch the real project root. Assert the resolved
      output Markdown file exists, exit code is 0, the resolved
      path was printed to stdout, every pre-existing fixture file
      is byte-identical after the run (no modifications, no
      truncations, no deletions), and no new files were created
      anywhere except the resolved output Markdown and its parent
      directory.
    - Files: modifies `tests/test_compare_train_profiles.py`.
    - _Requirements: R3.6, R10.4, R10.5, R10.6, R11.4, R14.2, R14.3_

  - [ ]* 5.14 Write test for legacy hydration of profile fields
    - **Property 19: Hydration of legacy profile fields**
    - **Validates: Requirements R3.5**
    - Build a fixture `index.csv` with legacy-shaped rows (no
      `train_profile`, `speed_mode`, `device_mode` columns) but
      with `mode` and `xgb_device` populated for known
      combinations and one unrecognized combination (e.g.
      `mode == "smoke"`). Call `load_run_history` per its
      existing Phase 1 signature (see implementation note in the
      Notes section at the bottom of this file — do NOT hard-code
      `limit=None` if the real Phase 1 signature does not accept
      it; never modify `src/utils/run_history.py`) against
      `tmp_path` (verifying Phase 1 reuse) and assert the
      returned records carry the inferred profile triple per the
      Phase 1 `infer_train_profile_from_legacy` contract, with
      `("unknown", "unknown", "unknown")` for the unrecognized
      combination.
    - Files: modifies `tests/test_compare_train_profiles.py`.
    - _Requirements: R3.5, R11.1_

- [ ] 6. Wave 5 — Documentation update and work-journal entry

  - [ ] 6.1 Update `reports/experiment_logs/README.md`
    - Append a new section to the existing README that describes:
      how to run `python src/evaluation/compare_train_profiles.py`,
      including the four CLI flags and an example invocation;
      plain-language definitions of Strict_Comparison and
      Contextual_Comparison and why contextual comparisons are
      never reported as confirmed improvements; a one-line plain-
      language explanation for each anomaly warning from
      Requirement 7 (rules 7.1 through 7.10); the output path
      convention (`reports/experiment_logs/` with date prefix and
      numeric non-overwrite suffix); and a note that the report is
      intended to support the academic report by surfacing
      report-grade candidates and labelling every cross-profile
      delta as contextual.
    - The update MUST be additive; do not remove or rewrite
      pre-existing README content (R12.5, R14.2).
    - Files: modifies `reports/experiment_logs/README.md`.
    - _Requirements: R12.1, R12.2, R12.3, R12.4, R12.5_

  - [ ] 6.2 Write the work-journal entry
    - Create
      `.ai-context/journal/<implementation_date>_train_profile_comparison.md`
      with the date `<implementation_date>` set to the actual
      implementation date in `YYYY-MM-DD` format. Include the
      sections required by R13.2: Date, Spec name, Goal, Files
      inspected, Files changed, Important design decisions,
      Commands added, Tests added, Test results, Known
      limitations, Next steps. If the file already exists, append
      a new dated section rather than overwriting (R13.3).
    - Files: creates (or appends to) the dated journal file under
      `.ai-context/journal/`.
    - _Requirements: R13.1, R13.2, R13.3_

- [ ] 7. Wave 7 — Final verification checkpoint
  - Ensure all tests pass, ask the user if questions arise.
  - Run `pytest tests/test_compare_train_profiles.py
    tests/test_profile_anomaly_detection.py -q` and confirm both
    files pass under sixty seconds (R11.5). Confirm no real
    `experiments/run_history/` file was modified during the run.

## Notes

- Tasks marked with `*` are **validation / test tasks** (unit tests,
  property tests, integration tests, end-to-end tests). The `*`
  postfix is a *category* marker, not a "skip me" marker.
- A `*` task is **NOT optional** when it validates **Requirement 11**
  (the required pytest coverage in `tests/test_compare_train_profiles.py`
  and `tests/test_profile_anomaly_detection.py`) or any required design
  property (Properties 1–20 in `design.md`). Every `*` task in this plan
  references at least one R11 clause or a numbered design property,
  so every `*` task in this plan is required.
- Phase 2 (the Implementation_Phase) is **not accepted** until every
  required `*` test task in this plan passes alongside the non-`*`
  implementation tasks. The final-verification checkpoint at the end
  of this plan is the gate for Phase 2 acceptance.
- Top-level tasks (without decimal notation) are never marked with `*`.
- Each task references specific requirements clauses and, where
  applicable, design properties for traceability.
- This implementation is a **read-only adapter** over Phase 1
  (`src/utils/run_history.py`). The only filesystem writes performed
  by the script are the resolved output Markdown file and (when
  missing) its parent directory.
- Per requirements R14.4 and the design's Testing Strategy section,
  property-based testing libraries (e.g. `hypothesis`) are NOT
  introduced. The "property" test sub-tasks in this plan are
  deterministic pytest unit tests with hand-crafted fixtures that
  validate each design property; this is the project's chosen way to
  honor the property contract.
- All tests use `tmp_path` fixtures only (R11.4); the real
  `experiments/run_history/`, `reports/experiment_logs/`, `data/`,
  and `models/` directories are never read or written during testing.
- Phase 1 is **frozen** (R14.7): the implementation imports only the
  approved Phase 1 surface (`load_run_history`, `classify_comparison`,
  `compare_two_runs`, `canonical_evaluation_protocol`,
  `EvaluationProtocol`) and no private helper.
- **Implementation note — `load_run_history` signature.** Several
  tasks in this plan (notably 5.12 and 5.14) call
  `load_run_history(project_root, ...)`. Before implementing,
  inspect the real Phase 1 signature in `src/utils/run_history.py`
  to confirm what keyword arguments are accepted. The current
  Phase 1 surface accepts `limit: int | None = 50`, `mode: str |
  None = None`, and `report_grade: bool | None = None`, so
  `load_run_history(project_root, limit=None)` is the expected
  call. If a future Phase 1 release narrows or renames any of
  these keywords, call `load_run_history` per the existing
  Phase 1 signature instead — do NOT modify
  `src/utils/run_history.py` to force a new signature
  (Phase 1 is frozen per R14.7).

## Task Dependency Graph

```json
{
  "waves": [
    { "id": 0, "tasks": ["1.1"] },
    { "id": 1, "tasks": ["1.2"] },
    { "id": 2, "tasks": ["1.3"] },
    { "id": 3, "tasks": ["1.4", "1.5"] },
    { "id": 4, "tasks": ["2.1"] },
    { "id": 5, "tasks": ["2.2", "2.3"] },
    { "id": 6, "tasks": ["2.4"] },
    { "id": 7, "tasks": ["2.5", "3.1"] },
    { "id": 8, "tasks": ["2.6", "3.2"] },
    { "id": 9, "tasks": ["2.7", "3.4"] },
    { "id": 10, "tasks": ["3.3", "3.5"] },
    { "id": 11, "tasks": ["2.8", "5.1"] },
    { "id": 12, "tasks": ["3.6", "5.2"] },
    { "id": 13, "tasks": ["2.9", "5.3"] },
    { "id": 14, "tasks": ["3.7", "5.10"] },
    { "id": 15, "tasks": ["3.8", "5.4", "5.12"] },
    { "id": 16, "tasks": ["3.9", "5.5", "6.1"] },
    { "id": 17, "tasks": ["3.10", "5.6", "6.2"] },
    { "id": 18, "tasks": ["3.11", "5.7"] },
    { "id": 19, "tasks": ["5.8", "5.9"] },
    { "id": 20, "tasks": ["5.11"] },
    { "id": 21, "tasks": ["5.13"] },
    { "id": 22, "tasks": ["5.14"] }
  ]
}
```
