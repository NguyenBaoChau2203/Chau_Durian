# Implementation Plan: train-profile-run-history

## Overview

This plan turns the approved `requirements.md` (R1â€“R13) and `design.md`
(Properties 1â€“15, full test plan, error catalog, mapping module spec) into
small, traceable, non-destructive coding tasks. The implementation stays on
Python stdlib + pandas only (R12.1) and never deletes legacy run history,
moves raw data, mutates large model artifacts, marks any model as final, or
triggers long/full training (R12.2, R12.3, R12.4).

## Wave structure

Tasks are grouped by orchestration wave. The dispatch tool can parallelize
sub-tasks **within** a wave only when they touch different files. Most of
Wave 2 modifies a single file (`src/utils/run_history.py`) and most of
Wave 3 modifies a single file (`src/models/train_model_advanced.py`), so
their sub-tasks are serialized in the dependency graph at the bottom of
this file even though they live under the same wave heading here.

- **Wave 1** â€” Shared foundation (no deps).
- **Wave 2** â€” Run-history schema & helpers; depends on Wave 1.
- **Wave 3** â€” CLI & trainer integration; depends on Wave 2.
- **Wave 4** â€” Tests; depends on Waves 2 and 3.
- **Wave 5** â€” Docs & journal; depends on Waves 1â€“3.
- **Wave 6** â€” Final verification; depends on Waves 4 and 5.

Each leaf task lists the files it touches and the requirement IDs / design
properties it implements or validates. No task in this plan may run real
training, modify legacy artifacts under
`experiments/run_history/{quick,full,smoke}/`, move raw data, mark a model
as final, or introduce new pip dependencies.

## Tasks

- [x] 1. Wave 1 â€” Shared foundation
  - [x] 1.1 Create `src/utils/train_profiles.py`
    - Create a new pure-stdlib module containing `KNOWN_TRAIN_PROFILES`
      (frozenset of the four allowed profile values), `PROFILE_TO_CONFIG`
      (the canonical mapping table from the design), `UNKNOWN_PROFILE`
      (the literal `unknown` triple), the frozen `ResolvedProfile`
      dataclass with fields `train_profile`, `run_mode`, `xgb_device`,
      `speed_mode`, `device_mode`, the `infer_train_profile_from_legacy
      (run_mode, xgb_device) -> tuple[str, str, str]` helper, and the
      `serialize_selected_models(models)` helper that returns a
      lowercased, deduplicated, alphabetically sorted comma-joined string.
    - Module MUST NOT import from `src.models.*` or
      `src.utils.run_history` (no circular imports â€” see Architecture
      section of the design).
    - Files: creates `src/utils/train_profiles.py`.
    - _Requirements: R2.1, R2.2, R2.3, R2.4, R4.3, R5.2, R5.4, R12.1_
    - _Design properties: Property 1 (mapping table), Property 6
      (serializer), Property 9 (inverse-inference helper)_

- [x] 2. Wave 2 â€” Run-history schema & helpers
  - [x] 2.1 Extend `INDEX_COLUMNS` with the new appended columns
    - Append the nine new columns from the design (`train_profile`,
      `speed_mode`, `device_mode`, `selected_models`, `xgb_device`,
      `cv_accuracy_mean`, `cv_f1_macro_mean`, `cv_f1_macro_std`,
      `evaluation_protocol`) AFTER the existing 18 columns, preserving
      their existing order. Add no other behaviour change in this task.
    - Files: modifies `src/utils/run_history.py`.
    - _Requirements: R4.2, R5.1_
    - _Design properties: Property 8_

  - [x] 2.2 Add `EvaluationProtocol` dataclass and
    `canonical_evaluation_protocol(eval_cfg)`
    - Add the frozen dataclass with fields `cv_strategy`, `n_folds`,
      `holdout_strategy`, `holdout_test_size`, `random_state`,
      `group_column`. Add `canonical_evaluation_protocol` returning a
      `json.dumps(..., sort_keys=True, ensure_ascii=False)` over the six
      fields, filling missing fields with the literal string `"unknown"`.
      Accept either an `EvaluationProtocol` or a `dict`.
    - Files: modifies `src/utils/run_history.py`.
    - _Requirements: R4.1, R4.2, R7.1_
    - _Design properties: Property 13 (canonical comparison key)_

  - [x] 2.3 Add metric and profile mirror helpers
    - Add module-level constants `_MIRROR_FIELDS` (the six metric column
      names from the design) and `_METRIC_KEY_REMAP` (mapping
      `holdout_accuracy â†’ holdout_test_accuracy` and
      `holdout_f1_macro â†’ holdout_test_f1_macro`). Add
      `_mirror_metrics_to_columns(metrics, row)` and
      `_mirror_profile_to_columns(record, row)` per the design (empty
      string when source key is missing or `None`; profile helper covers
      `train_profile`, `speed_mode`, `device_mode`, `selected_models`,
      `xgb_device`, `evaluation_protocol`). Use
      `serialize_selected_models` from `src.utils.train_profiles` when
      writing the `selected_models` column.
    - Files: modifies `src/utils/run_history.py`.
    - _Requirements: R4.1, R4.2, R4.3, R4.4_
    - _Design properties: Property 7_

  - [x] 2.4 Add `hydrate_legacy_run(record)`
    - Implement the in-memory hydrator that delegates to
      `infer_train_profile_from_legacy` from `src.utils.train_profiles`
      to fill missing `train_profile`, `speed_mode`, `device_mode` fields.
      Read `run_mode` from `record["mode"]` or `record["run_mode"]`,
      `xgb_device` from top-level or `record["config"]["xgb_device"]`.
      Function MUST be idempotent and MUST NEVER mutate disk
      (read-side adapter only). Use the literal string `"unknown"` for
      unrecognized combinations.
    - Files: modifies `src/utils/run_history.py`.
    - _Requirements: R5.2, R5.3, R5.4, R12.2_
    - _Design properties: Property 9_

  - [x] 2.5 Add `resolve_run_dir(root, train_profile, run_mode, run_id)`
    - Implement the four-rule precedence from the design: known profile
      wins over run_mode â†’ smoke fallback â†’ legacy quick/full fallback â†’
      defensive `unknown/` bucket. Function MUST never delete or move an
      existing directory; the caller performs `mkdir(parents=True)`.
    - Files: modifies `src/utils/run_history.py`.
    - _Requirements: R6.1, R6.2, R6.4, R13.5, R12.2_
    - _Design properties: Property 11_

  - [x] 2.6 Add `_candidate_run_json_paths` and update
    `_hydrate_row_from_run_json` to unify legacy and profile folders
    - Add the candidate-path helper from the design (profile folder
      first, then legacy mode folder, then `unknown/` bucket). Update
      `_hydrate_row_from_run_json` to iterate the candidate list and use
      the first existing `run.json`. Emit `warnings.warn(...)` when a
      duplicate profile/legacy pair is detected, but do not move or
      delete files. Keep `load_run_history` returning each `run_id`
      exactly once via the existing `run_id` de-duplication.
    - Files: modifies `src/utils/run_history.py`.
    - _Requirements: R6.2, R6.3, R12.2_
    - _Design properties: Property 12_

  - [x] 2.7 Rewrite `append_run_index` to be migration-safe
    - Read existing rows with `read_run_index`, hydrate each row in
      memory via `hydrate_legacy_run`, drop any row whose `run_id`
      matches the new record's `run_id`, build the new row by calling
      `_mirror_metrics_to_columns` and `_mirror_profile_to_columns`,
      append it, and rewrite the file with `csv.DictWriter(fieldnames=
      INDEX_COLUMNS, extrasaction="ignore")`. Existing row order MUST
      be preserved; new columns are filled by hydration or empty string.
    - Files: modifies `src/utils/run_history.py`.
    - _Requirements: R4.2, R4.3, R4.4, R5.1, R5.5, R6.2, R12.2_
    - _Design properties: Property 7, Property 10, Property 15_

  - [x] 2.8 Add `_is_blank`, `_eval_protocol_is_fully_known`,
    `_canonical_eval_for`, and `classify_comparison(a, b)`
    - Implement the strengthened comparison rules from the design. Both
      inputs MUST be passed through `hydrate_legacy_run` first.
      `_eval_protocol_is_fully_known` returns `True` only when the
      canonical JSON parses to a dict with no `"unknown"` value for any
      of the six sub-fields. `classify_comparison` returns
      `"incomparable"` when `dataset_signature` or `split_protocol`
      differ; `"strict"` only when ALL of dataset+split match,
      `train_profile` matches AND is not `"unknown"` on either side,
      `best_model` matches AND is non-blank on both sides, and the
      canonical `evaluation_protocol` matches AND is fully known on
      both sides; otherwise `"contextual"`. Update the existing
      `compare_two_runs` helper so its `same_comparable_group` field is
      sourced from `classify_comparison(...) == "strict"`.
    - Files: modifies `src/utils/run_history.py`.
    - _Requirements: R7.1, R7.2, R7.5_
    - _Design properties: Property 13_

  - [x] 2.9 Update `write_comparison_summary` to render the new template
    - Apply the Markdown template from the design, including the
      profile-metadata block (R8.1 fields), the `[strict]` and
      `[contextual]` comparison line formats, the explicit "Not a
      confirmed improvement" suffix on every contextual line, the
      "No directly comparable prior run was found." fallback when no
      comparable prior exists, the top-level "No strict comparison was
      possible..." note when only contextual comparisons exist, and the
      explicit literal `-` empty marker for empty `warnings` and `notes`
      lines. Reuse `classify_comparison` for labelling.
    - Files: modifies `src/utils/run_history.py`.
    - _Requirements: R7.3, R7.4, R8.1, R8.2, R8.3, R8.4_
    - _Design properties: Property 14_

- [x] 3. Wave 3 â€” CLI & trainer integration
  - [x] 3.1 Make `parse_args` testable and add `--train-profile`
    - Change the signature to `parse_args(argv: list[str] | None = None)`
      so tests can pass an explicit argv. Add a new argparse argument
      `--train-profile` with `choices=("quick_cpu", "quick_gpu",
      "full_cpu", "full_gpu")` and `default=None`, placed immediately
      after `--run-mode` in the parser definition. Change the existing
      `--xgb-device` default to `None` so the resolver can distinguish
      explicit-vs-default. Do not change any other CLI behaviour in this
      task.
    - Files: modifies `src/models/train_model_advanced.py`.
    - _Requirements: R1.1, R1.2, R1.3_
    - _Design properties: Property 1, Property 5_

  - [x] 3.2 Implement `resolve_train_profile(args, parser=None) -> ResolvedProfile`
    - Cover the conflict-detection truth table from the design (R3.2,
      R3.3, R3.5) using the verbatim error strings from the error
      catalog. When `parser` is provided (production path), report
      conflicts via `parser.error(message)`, which prints usage on
      stderr and exits with code 2. When `parser` is `None` (unit-test
      path), raise `SystemExit(2)` with the same catalog message string
      so tests can use `pytest.raises(SystemExit)` and assert on the
      message text. When `--train-profile` is set, derive
      `run_mode`/`xgb_device`/`speed_mode`/`device_mode` from
      `PROFILE_TO_CONFIG[profile]`. Apply the `cpu` fallback for
      `--xgb-device` only when both `--train-profile` and `--xgb-device`
      are unset. Import `PROFILE_TO_CONFIG`, `UNKNOWN_PROFILE`, and
      `ResolvedProfile` from `src.utils.train_profiles`.
    - Files: modifies `src/models/train_model_advanced.py`.
    - _Requirements: R3.2, R3.3, R3.4, R3.5_
    - _Design properties: Property 2, Property 3, Property 4_

  - [x] 3.3 Add inference for omitted `--train-profile`
    - When `args.train_profile is None`, call
      `infer_train_profile_from_legacy(args.run_mode, args.xgb_device)`
      from `src.utils.train_profiles` to derive the profile triple, and
      build the `ResolvedProfile` from it. For `run_mode=smoke`, the
      helper returns `("unknown", "unknown", "unknown")` per R13.6.
    - Files: modifies `src/models/train_model_advanced.py`.
    - _Requirements: R3.1, R5.2, R13.1, R13.2, R13.3, R13.4, R13.6_
    - _Design properties: Property 1 (inverse), Property 5_

  - [x] 3.4 Assign resolved values back onto `args`
    - Inside `parse_args(...)` (or in `main()` immediately after
      parsing) â€” i.e. wherever `parser` is still in scope â€” invoke the
      resolver as `resolved = resolve_train_profile(args, parser=parser)`
      so production behaviour is unchanged: conflicts are reported via
      `parser.error(...)` with usage and exit code 2 (R3.2, R3.3, R3.5).
      Immediately after `resolve_train_profile` succeeds, set
      `args.run_mode = resolved.run_mode` and
      `args.xgb_device = resolved.xgb_device` so every downstream code
      path observes the same values it observed before this feature
      (preserves R3.1 legacy semantics). Unit tests in
      `tests/test_train_profiles.py` may instead call
      `resolve_train_profile(args)` (no `parser`) and catch
      `SystemExit` on the conflict branches.
    - Files: modifies `src/models/train_model_advanced.py`.
    - _Requirements: R2.1, R2.2, R2.3, R2.4, R3.1, R3.4_
    - _Design properties: Property 1_

  - [x] 3.5 Build `EvaluationProtocol` in `main()` and wire profile
    fields through `create_run_context` and `finalize_run_context`
    - In `main()`, after the holdout split and CV-splitter construction,
      build an `EvaluationProtocol` instance using `cv_name`, `N_FOLDS`,
      `"GroupShuffleSplit"`, `TEST_SIZE`, `RANDOM_STATE`, and the
      detected group column. Pass the structured form
      (`asdict(eval_protocol)`) into `create_run_context` under
      `config["evaluation_protocol"]`. Pass the canonical string
      (`canonical_evaluation_protocol(eval_protocol)`) into
      `finalize_run_context` under `metrics["evaluation_protocol"]`.
      Set the top-level record fields `train_profile`, `speed_mode`,
      `device_mode`, `selected_models` (as a list), and `xgb_device`
      from `resolved`. Use `resolve_run_dir(project_root /
      RUN_HISTORY_DIR, resolved.train_profile, resolved.run_mode,
      run_id)` to choose the run directory inside `create_run_context`
      (or the trainer-side caller, whichever is cleaner) so new runs
      land in the profile folder.
    - Files: modifies `src/models/train_model_advanced.py`; may make
      surgical edits to `src/utils/run_history.py::create_run_context`
      to accept the chosen run directory rather than recomputing it.
    - _Requirements: R4.1, R4.2, R6.1, R6.4, R13.5_
    - _Design properties: Property 7, Property 11_

- [x] 4. Wave 4 â€” Tests
  - [x] 4.1 Create `tests/test_train_profiles.py`
    - Implement the eight test functions (with parametrization) listed
      in the design's `tests/test_train_profiles.py` row of the
      Testing Strategy: `test_parse_accepts_each_profile`,
      `test_parse_rejects_invalid_profile`,
      `test_legacy_flags_still_work`,
      `test_profile_runmode_mismatch`,
      `test_profile_xgbdevice_mismatch`,
      `test_profile_with_smoke_rejected`,
      `test_profile_with_agreeing_flags_accepted`,
      `test_smoke_without_profile_yields_unknown`. Tests MUST use
      `tmp_path` only (no real CUDA, no real training, no network),
      MUST NOT read or write the real `experiments/run_history/` tree,
      and MUST run in well under 60 seconds.
    - Files: creates `tests/test_train_profiles.py`.
    - _Requirements: R1.1, R1.2, R1.3, R3.1, R3.2, R3.3, R3.4, R3.5,
      R6.4, R9.1, R9.4, R9.5, R13.1, R13.2, R13.3, R13.4, R13.6_
    - _Design properties: Property 1, Property 2, Property 3,
      Property 4, Property 5_

  - [x] 4.2 Create `tests/test_run_history_profiles.py`
    - Implement the 26 test functions (with parametrization) listed in
      the design's `tests/test_run_history_profiles.py` row of the
      Testing Strategy. The list MUST include exactly these test
      function names:
      `test_index_columns_extends_legacy`,
      `test_serialize_selected_models_roundtrip`,
      `test_resolve_run_dir_known_profile`,
      `test_resolve_run_dir_smoke_fallback`,
      `test_resolve_run_dir_legacy_fallback`,
      `test_inferred_profile_routes_to_profile_folder`,
      `test_hydrate_legacy_run_known`,
      `test_hydrate_legacy_run_unknown`,
      `test_hydrate_legacy_run_idempotent`,
      `test_finalize_writes_run_json_with_required_fields`,
      `test_finalize_appends_index_row_with_required_columns`,
      `test_finalize_mirror_invariant`,
      `test_index_csv_migration_preserves_legacy_rows`,
      `test_loader_unifies_legacy_and_profile_folders`,
      `test_finalize_does_not_touch_legacy_files`,
      `test_classify_strict_when_all_axes_match`,
      `test_classify_contextual_when_train_profile_differs`,
      `test_classify_contextual_when_unknown_profile`,
      `test_classify_contextual_when_evaluation_protocol_contains_unknown`,
      `test_classify_contextual_when_best_model_empty`,
      `test_classify_incomparable_when_dataset_differs`,
      `test_canonical_evaluation_protocol_is_order_independent`,
      `test_summary_labels_strict_and_contextual_entries`,
      `test_summary_no_comparable_prior`,
      `test_summary_renders_dash_for_empty_warnings_and_notes`,
      `test_summary_includes_required_field_labels`. All filesystem
      fixtures MUST live under `tmp_path`; tests MUST NOT touch
      `experiments/run_history/` on disk and MUST NOT invoke real
      training, real CUDA, or the network.
    - Files: creates `tests/test_run_history_profiles.py`.
    - _Requirements: R4.1, R4.2, R4.3, R4.4, R5.1, R5.2, R5.3, R5.4,
      R5.5, R6.1, R6.2, R6.3, R6.4, R7.1, R7.2, R7.5, R8.1, R8.2,
      R8.3, R8.4, R9.2, R9.3, R9.4, R9.5, R12.2, R13.5_
    - _Design properties: Property 6, Property 7, Property 8,
      Property 9, Property 10, Property 11, Property 12, Property 13,
      Property 14, Property 15_

- [x] 5. Wave 5 â€” Docs & journal
  - [x] 5.1 Update `experiments/README.md`
    - Document the four valid `train_profile` values, render the
      profile-to-config table from the design (`train_profile`,
      `run_mode`, `xgb_device`, `speed_mode`, `device_mode`), and
      include at least one example invocation of
      `python src/models/train_model_advanced.py --train-profile <P>`
      for each of the four profiles. Mention that `--run-mode=smoke`
      remains separate and is not a valid profile. Do not introduce
      new dependencies or recommend long training in the examples.
    - Files: modifies `experiments/README.md`.
    - _Requirements: R10.1, R10.2_

  - [x] 5.2 Update `reports/experiment_logs/README.md`
    - Wherever this file mentions training runs, run mode, or the
      `experiments/run_history/` layout, also reference the new
      `Train_Profile` concept and the new
      `experiments/run_history/<train_profile>/<run_id>/` folder
      layout, noting that the existing
      `experiments/run_history/{quick,full,smoke}/` folders remain
      untouched.
    - Files: modifies `reports/experiment_logs/README.md`.
    - _Requirements: R10.3, R6.2, R12.2_

  - [x] 5.3 Create or append the work-journal entry
    - Create or append to
      `.ai-context/journal/YYYY-MM-DD_train_profile_run_history.md`
      (where `YYYY-MM-DD` is the actual implementation date) using
      append-not-overwrite semantics: if the file already exists, add a
      new dated section instead of replacing the file contents. The
      entry MUST contain the sections Date, Spec name, Goal, Files
      inspected, Files changed, Important design decisions, Commands
      added or changed, Tests added, Test results (left as TBD here;
      filled by Wave 6), Known limitations, and Next steps.
    - Files: creates or appends
      `.ai-context/journal/YYYY-MM-DD_train_profile_run_history.md`.
    - _Requirements: R11.1, R11.2, R11.3_

- [x] 6. Wave 6 â€” Final verification
  - [x] 6.1 Run the new tests and record results in the journal
    - Run `pytest tests/test_train_profiles.py
      tests/test_run_history_profiles.py -v`. The full run MUST
      complete in under 60 seconds with every test green. MUST NOT run
      real training, MUST NOT touch the real
      `experiments/run_history/` tree, and MUST NOT invoke real CUDA
      or the network. Append the test command, runtime, and pass count
      into the "Test results" section of the journal entry created in
      task 5.3 (append-not-overwrite). On any failure, capture the
      failing test name and the first traceback line in the journal
      and stop without marking the spec complete.
    - Files: appends to
      `.ai-context/journal/YYYY-MM-DD_train_profile_run_history.md`.
    - _Requirements: R9.1, R9.2, R9.3, R9.4, R9.5, R11.2, R12.4_

## Notes

- Every task references the requirement IDs and design properties it
  implements or validates, so traceability is preserved end to end.
- No task in this plan deletes legacy run history, moves raw data,
  modifies large model artifacts, marks a model as final, or triggers
  long/full training (R12.2, R12.3, R12.4).
- Implementation stays on Python stdlib + pandas only (R12.1); Wave 4
  uses `pytest` (already a project dependency) with `tmp_path` fixtures
  per R9.5.
- Sub-tasks 2.1â€“2.9 all modify `src/utils/run_history.py` and sub-tasks
  3.1â€“3.5 all modify `src/models/train_model_advanced.py`; the
  dependency graph below serializes them so dispatched workers do not
  collide on the same file.
- Tasks within Wave 4 (4.1, 4.2) and Wave 5 (5.1, 5.2, 5.3) touch
  disjoint files and can be dispatched in parallel.
- The design explicitly omits Hypothesis-style PBT (R12.1 forbids new
  test dependencies); the "properties" listed against each test task
  are validated as parameterized unit tests, matching the design's
  Testing Strategy section.

## Task Dependency Graph

```json
{
  "waves": [
    { "id": 0,  "tasks": ["1.1"] },
    { "id": 1,  "tasks": ["2.1"] },
    { "id": 2,  "tasks": ["2.2"] },
    { "id": 3,  "tasks": ["2.3"] },
    { "id": 4,  "tasks": ["2.4"] },
    { "id": 5,  "tasks": ["2.5"] },
    { "id": 6,  "tasks": ["2.6"] },
    { "id": 7,  "tasks": ["2.7"] },
    { "id": 8,  "tasks": ["2.8"] },
    { "id": 9,  "tasks": ["2.9"] },
    { "id": 10, "tasks": ["3.1"] },
    { "id": 11, "tasks": ["3.2"] },
    { "id": 12, "tasks": ["3.3"] },
    { "id": 13, "tasks": ["3.4"] },
    { "id": 14, "tasks": ["3.5"] },
    { "id": 15, "tasks": ["4.1", "4.2", "5.1", "5.2", "5.3"] },
    { "id": 16, "tasks": ["6.1"] }
  ]
}
```

