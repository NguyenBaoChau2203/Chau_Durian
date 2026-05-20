# Design Document

## Overview

This feature is **Phase 2** of the DurianSoundAI training-profile work: the
**Train Profile Comparison and Daily Report**. Phase 1
(`train-profile-run-history`, commit
`6514c4320a5be135c9989e29b40305db2917027a`) is already implemented and frozen.
Phase 2 adds a single read-only Python CLI script,
`src/evaluation/compare_train_profiles.py`, that loads the existing run
history through the Phase 1 helpers, groups runs by `train_profile`,
classifies cross-run pairs as strict / contextual / incomparable using the
Phase 1 `classify_comparison` helper, runs an anomaly rules engine, and emits
a Markdown report under
`reports/experiment_logs/YYYY-MM-DD_train_profile_comparison.md`.

The Phase 2 script is an **adapter** on top of Phase 1, not a re-design:

- It reads run history exclusively through `load_run_history` (R3.1).
- It classifies every comparison through `classify_comparison` (R3.2, R3.4,
  R6.1, R6.2).
- It computes metric and runtime deltas through `compare_two_runs` (R3.3).
- It relies on Phase 1's `hydrate_legacy_run` to backfill `train_profile`,
  `speed_mode`, and `device_mode` for legacy index rows (R3.5).
- It treats `experiments/run_history/index.csv`, every per-run `run.json`,
  every per-run summary Markdown file, and the Phase 1 source code as
  **read-only** (R3.6, R14.2, R14.3, R14.7).

The script stays inside the project's lightweight stack: Python stdlib only,
`pandas` not required (R14.4, R14.5). It does not run training, does not
touch CUDA, and does not make network calls (R14.1).

> **Phase scope guard for the Kiro design phase.** This Kiro session is
> producing only `requirements.md`, `design.md`, `tasks.md`, and
> `.config.kiro` under `.kiro/specs/train-profile-comparison-report/`. The
> implementation of `src/evaluation/compare_train_profiles.py`, its tests, the
> docs update, and the journal entry happen in a later
> **Implementation_Phase** done by a separate developer (Codex). This design
> describes that future implementation; nothing in `src/`, `tests/`,
> `experiments/`, `reports/`, `data/`, `models/`, or `.ai-context/` is created
> or modified by this Kiro session (R1.1, R1.2).

### Why this shape

The nine research / audit questions enumerated in the requirements
introduction (latest run per profile, best run per profile, fastest run per
profile, `quick_cpu` vs `quick_gpu`, `full_cpu` vs `full_gpu`, quick vs full
consistency, metric anomalies, report-grade candidates, and report-writing
notes) decompose cleanly into three concerns:

1. **Selection** — for each profile, pick latest / best / fastest /
   latest-report-grade.
2. **Pairing** — for each of the four required `Comparison_Pair`s
   (A: `quick_cpu` vs `quick_gpu`; B: `full_cpu` vs `full_gpu`;
   C: `quick_gpu` vs `full_gpu`; D: `quick_cpu` vs `full_cpu`), pick the
   latest run of each side and let Phase 1 classify the pair.
3. **Anomaly detection** — scan the loaded runs against the ten anomaly rules
   in Requirement 7 and emit warning bullets.

The `Report_Generator` then renders the result into a fixed twelve-section
Markdown layout (R8.3) with a fixed run-row column schema (R9.1). The
`Output_Path_Resolver` decides where to write, applying a numeric
non-overwrite suffix when the candidate path already exists (R10.3).

### Glossary alignment

This design uses the same glossary as `requirements.md`. Key terms:
**Phase_1_Symbol** (the frozen Phase 1 API surface), **Run_Record** (a row
returned by `load_run_history` after `hydrate_legacy_run`), **Profile_Group**,
**Comparison_Pair** (A/B/C/D), **Strict_Comparison** /
**Contextual_Comparison** / **Incomparable_Comparison** (the literal classes
returned by `classify_comparison`), **Report_Generator**, **Anomaly_Detector**,
**Output_Path_Resolver**, **CLI_Script**, **CLI_Flag**.

---

## Architecture

### High-level data flow

```
┌─────────────────┐  argv     ┌─────────────────────────┐
│ User CLI        │──────────▶│ parse_args              │  R2.1, R2.11-R2.13
│ (R2)            │           │  (--profile,            │
│                 │           │   --latest-only,        │
│                 │           │   --include-unknown,    │
│                 │           │   --output)             │
└─────────────────┘           └────────────┬────────────┘
                                           │
                                           ▼
                              ┌──────────────────────────┐
                              │ load_run_history         │  Phase 1 (R3.1, R3.5)
                              │ (project_root, limit=∞)  │
                              │  -> hydrated rows with   │
                              │     train_profile,       │
                              │     speed_mode,          │
                              │     device_mode          │
                              └────────────┬─────────────┘
                                           │
                                           ▼
                              ┌──────────────────────────┐
                              │ Profile_Filter           │  R2.4, R2.5,
                              │  (apply --profile,       │  R2.9, R2.10
                              │   --include-unknown)     │
                              └────────────┬─────────────┘
                                           │
                                           ▼
                              ┌──────────────────────────┐
                              │ group_by_profile         │
                              │  -> dict[profile] ->     │
                              │     list[Run_Record]     │
                              └────────────┬─────────────┘
                                           │
                  ┌────────────────────────┼────────────────────────┐
                  ▼                        ▼                        ▼
        ┌───────────────────┐   ┌───────────────────┐   ┌────────────────────┐
        │ Profile_Selector  │   │ Pair_Builder      │   │ Anomaly_Detector   │
        │  per-profile      │   │  build A, B, C, D │   │  R7.1-R7.10        │
        │  latest / best /  │   │  using            │   │  (uses             │
        │  fastest / latest │   │  classify_        │   │  classify_         │
        │  report-grade     │   │  comparison &     │   │  comparison to     │
        │  (R4)             │   │  compare_two_runs │   │  pick strict-      │
        │                   │   │  (R3.2, R3.3, R5, │   │  comparison-       │
        │                   │   │   R6)             │   │  eligible runs)    │
        └─────────┬─────────┘   └─────────┬─────────┘   └─────────┬──────────┘
                  │                       │                       │
                  └────────────┬──────────┴────────────┬──────────┘
                               ▼                       ▼
                    ┌──────────────────────────────────────────┐
                    │ Report_Generator                         │  R8, R9
                    │  emits the 12 fixed top-level sections,  │
                    │  the 4 named Pair X subsections,         │
                    │  and the run-row column schema.          │
                    └────────────────────┬─────────────────────┘
                                         │
                                         ▼
                    ┌──────────────────────────────────────────┐
                    │ Output_Path_Resolver                     │  R10
                    │  default path + numeric suffix policy    │
                    └────────────────────┬─────────────────────┘
                                         │
                                         ▼
                    reports/experiment_logs/
                      YYYY-MM-DD_train_profile_comparison[_N].md
```

The only edge that crosses into Phase 1 is `load_run_history`,
`hydrate_legacy_run` (used internally by `load_run_history`),
`classify_comparison`, `compare_two_runs`, `canonical_evaluation_protocol`,
and the `EvaluationProtocol` dataclass. Nothing else is imported from Phase 1.

### Module layout

| File | Change kind | Summary |
|---|---|---|
| `src/evaluation/compare_train_profiles.py` | new | Single CLI script. Houses `parse_args`, `Profile_Filter`, `group_by_profile`, `Profile_Selector`, `Pair_Builder`, `Anomaly_Detector`, `Report_Generator`, `Output_Path_Resolver`, and `main`. Imports only from `argparse`, `dataclasses`, `datetime`, `pathlib`, `sys`, `typing`, and `src.utils.run_history`. |
| `src/evaluation/__init__.py` | new (empty) | Package marker. Created if it does not already exist; otherwise left untouched (R14.2). |
| `tests/test_compare_train_profiles.py` | new | Selection rules, comparison-pair behaviour, CLI flag parsing, output-path resolver (R11.1, R11.3-R11.5). |
| `tests/test_profile_anomaly_detection.py` | new | One positive + one negative case per anomaly rule, plus `No anomalies detected.` rendering (R11.2, R11.4, R11.5). |
| `reports/experiment_logs/README.md` | modify (later) | Documentation update per R12. |
| `.ai-context/journal/YYYY-MM-DD_train_profile_comparison.md` | new (later) | Work-journal entry per R13. |

The Implementation_Phase is responsible for creating these files; this Kiro
session does not (R1.2). The list is reproduced here so the implementer can
plan ahead without re-deriving it from the requirements.

### Read-only contract

The script never opens any file in `experiments/run_history/` or under
`reports/`, `data/`, `models/`, or any per-run directory in **write or
truncate mode** except the resolved output Markdown file from Requirement 10.
Specifically, the only filesystem writes performed by the script are:

- `Path.mkdir(parents=True, exist_ok=True)` on the parent directory of the
  resolved output path, only if missing (R10.6).
- `Path.write_text(...)` on the resolved output path (R10.4, R10.5).

All other `experiments/run_history/...` paths are read via `load_run_history`,
which already opens them read-only.

---

## Components and Interfaces

This section defines the public-ish surface of
`src/evaluation/compare_train_profiles.py`. Names and signatures are part of
the design; the implementer should keep them stable so the test files in
Requirement 11 can import them directly.

### `parse_args(argv: list[str] | None = None) -> argparse.Namespace`

Pure CLI parsing. Accepts an optional `argv` so unit tests can call it
without mutating `sys.argv`. The four flags exactly match Requirement 2:

```python
parser = argparse.ArgumentParser(
    prog="python src/evaluation/compare_train_profiles.py",
    description=(
        "Read-only daily comparison report across train profiles. "
        "Reuses the Phase 1 run-history utilities; never writes to "
        "experiments/run_history/."
    ),
)
parser.add_argument(
    "--profile",
    choices=("quick_cpu", "quick_gpu", "full_cpu", "full_gpu"),
    action="append",
    default=None,
    help=(
        "Restrict the report to one or more train profiles. "
        "Repeatable. Omit to include all four known profiles."
    ),
)
parser.add_argument(
    "--latest-only",
    action="store_true",
    help=(
        "For each profile, render only the single newest Run_Record "
        "in the per-profile tables, and compute best / fastest / "
        "latest-report-grade selections from that single run."
    ),
)
parser.add_argument(
    "--include-unknown",
    action="store_true",
    help=(
        "Also include runs whose train_profile is 'unknown' (legacy or "
        "ambiguous rows). Excluded by default."
    ),
)
parser.add_argument(
    "--output",
    type=str,
    default=None,
    help=(
        "Output Markdown path. Must end in '.md'. Defaults to "
        "reports/experiment_logs/YYYY-MM-DD_train_profile_comparison.md."
    ),
)
```

`argparse`'s built-in `choices` validation already covers R2.13 (invalid
profile values exit non-zero with a list of allowed values). R2.12 is
enforced manually after parsing:

```python
if args.output is not None and not args.output.endswith(".md"):
    parser.error(f"--output must end in '.md' (got: {args.output!r})")
```

`parser.error` prints usage to stderr and exits with code 2, which satisfies
"non-zero status and an error message that names the offending value".

### `Profile_Filter`

```python
def filter_records(
    records: list[dict],
    *,
    selected_profiles: set[str] | None,
    include_unknown: bool,
) -> list[dict]:
    """Return the subset of records that are in scope for this report run.

    Rules:
      - If selected_profiles is None, the four known profiles are in scope.
      - If selected_profiles is a non-empty set, only those profiles are in
        scope (R2.4).
      - 'unknown' is in scope only when include_unknown is True (R2.9, R2.10).

    The function does not mutate the inputs and never reads from disk.
    """
```

The function is pure; it accepts the already-hydrated records returned by
`load_run_history` and decides inclusion per-row by reading
`row.get("train_profile", "").strip().lower()`.

### `group_by_profile`

```python
def group_by_profile(records: list[dict]) -> dict[str, list[dict]]:
    """Group records by train_profile. Empty groups are NOT created.

    Returns a dict keyed by the literal profile string ('quick_cpu',
    'quick_gpu', 'full_cpu', 'full_gpu', or 'unknown') with the list of
    matching Run_Records as the value. The Report_Generator is
    responsible for rendering empty rows for missing profiles per R4.6
    and R8.5.
    """
```

The Report_Generator iterates the four known profiles in a fixed order
(`quick_cpu`, `quick_gpu`, `full_cpu`, `full_gpu`) plus `unknown` when
`--include-unknown` is set, looking up each profile in this dict. A
missing key means the profile has no matching runs.

### `Profile_Selector`

```python
@dataclass(frozen=True)
class ProfileSelections:
    profile: str                       # quick_cpu | quick_gpu | full_cpu | full_gpu | unknown
    latest: dict | None                # max timestamp; None if group is empty
    best: dict | None                  # max holdout_f1_macro; None if no run has it
    fastest: dict | None               # min strictly-positive runtime_seconds
    latest_report_grade: dict | None   # max timestamp among report_grade=='true'
    all_runs: list[dict]               # the full group, sorted by timestamp desc

def select_per_profile(
    profile: str,
    runs: list[dict],
    *,
    latest_only: bool,
) -> ProfileSelections:
    """Apply Requirement 4 selections to a single Profile_Group.

    Behaviour summary:
      - 'latest'  -> Run_Record with max(timestamp) (R4.1).
      - 'best'    -> Run_Record with max(holdout_f1_macro), ignoring rows
                     where holdout_f1_macro is missing or empty (R4.2).
      - 'fastest' -> Run_Record with min(runtime_seconds) restricted to
                     strictly-positive values (R4.3).
      - 'latest_report_grade' -> Run_Record with max(timestamp) among rows
                     whose report_grade equals the case-insensitive string
                     'true' (R4.4).
      - When latest_only is True, the selector first reduces 'runs' to the
        single newest Run_Record (highest timestamp), then derives best /
        fastest / latest_report_grade from that single run (R2.7).

    The selector NEVER fabricates a record. If a selection has no
    candidate, the corresponding field is None and the Report_Generator
    renders the row's cells as the literal '-' marker (R4.6).
    """
```

Sorting and parsing rules:

- **timestamp** is read from `row["timestamp"]` (already populated by Phase 1
  from `record.finished_at` or `record.started_at`). Comparison is
  lexicographic on the ISO-8601 string returned by `utc_timestamp()`; for the
  ISO format used by Phase 1, lexicographic order is equivalent to
  chronological order, so no `datetime.fromisoformat` parsing is required.
- **holdout_f1_macro** and **runtime_seconds** are parsed with the same
  defensive helper Phase 1 uses (`_float_or_none` semantics): empty string,
  `None`, or non-numeric values are treated as missing. The selector
  re-implements this trivially as a local helper rather than importing the
  private Phase 1 symbol; the helper is one line and changes nothing about
  Phase 1's behaviour (R3.6, R14.7).
- **report_grade** is matched case-insensitively against the literal string
  `"true"` (matches Phase 1's CSV serialization `str(bool(...))`).
- **strictly-positive runtime** filters out `0.0`, negative values, and
  missing values for `fastest`. This is consistent with the ordinary
  expectation that a real run takes a positive number of seconds.

### `Pair_Builder`

```python
@dataclass(frozen=True)
class ComparisonPair:
    label: str               # 'A' | 'B' | 'C' | 'D'
    purpose: str             # human-readable purpose string for the section
    profile_left: str        # e.g. 'quick_cpu'
    profile_right: str       # e.g. 'quick_gpu'
    run_left: dict | None    # latest Run_Record on the left side, if any
    run_right: dict | None   # latest Run_Record on the right side, if any
    classification: str      # 'strict' | 'contextual' | 'incomparable' | 'no_comparison'
    comparison: dict | None  # output of compare_two_runs(...) when classification != 'no_comparison'
    incomparable_reason: str # populated only when classification == 'incomparable'

def build_required_pairs(
    selections: dict[str, ProfileSelections],
) -> list[ComparisonPair]:
    """Build the four required Comparison_Pairs A, B, C, D.

    For each pair:
      1. Read the latest Run_Record for each side from selections (R5).
      2. If either side is missing, set classification='no_comparison'
         and emit the explicit "no comparison available" message (R5.5).
      3. Otherwise, call classify_comparison(left, right) verbatim and
         use the returned literal as the classification (R3.2, R6.1).
      4. Compute deltas via compare_two_runs(left, right) for use by the
         Report_Generator (R3.3).
      5. When classification == 'incomparable', derive a short
         human-readable reason naming the offending field (R6.4 c).

    Returns the four pairs in alphabetical label order ('A', 'B', 'C', 'D'),
    matching R8.4.
    """
```

The fixed pair table:

| label | profile_left | profile_right | purpose |
|---|---|---|---|
| `A` | `quick_cpu` | `quick_gpu` | Compare fast CPU vs fast GPU. |
| `B` | `full_cpu`  | `full_gpu`  | Compare full CPU vs full GPU. |
| `C` | `quick_gpu` | `full_gpu`  | Check whether quick GPU is consistent with full GPU. |
| `D` | `quick_cpu` | `full_cpu`  | Check whether quick CPU is consistent with full CPU. |

The purpose strings above are part of the design contract and are emitted
verbatim under each `### Pair X: <profile_left> vs <profile_right>` header
(R5.1-R5.4).

The `incomparable_reason` is derived by inspecting which of the strict-
comparison preconditions failed (in the same order Phase 1 evaluates them):

```python
def _incomparable_reason(left: dict, right: dict) -> str:
    if left.get("dataset_signature") != right.get("dataset_signature"):
        return "Reason: different dataset_signature"
    if str(left.get("split_protocol", "")).strip() != str(right.get("split_protocol", "")).strip():
        return "Reason: different split_protocol"
    # If classify_comparison returned 'incomparable' but neither dataset
    # signature nor split protocol differs, fall back to a generic reason.
    return "Reason: incomparable per Phase 1 classify_comparison"
```

This helper is **display-only**; it does not re-implement
`classify_comparison`. The classification used by the report still comes from
`classify_comparison(left, right)` (R3.4).

### `Anomaly_Detector`

```python
@dataclass(frozen=True)
class AnomalyWarning:
    code: str        # short identifier, e.g. 'metric_drop' or 'missing_dataset_signature'
    message: str     # human-readable bullet for the report

def detect_anomalies(
    records: list[dict],
    grouped: dict[str, list[dict]],
    selections: dict[str, ProfileSelections],
    *,
    include_unknown: bool,
) -> list[AnomalyWarning]:
    """Run every Requirement 7 rule and return all triggered warnings.

    The function does NOT short-circuit (R7.11): every rule is checked
    against every applicable input. Order of emission matches the order
    of clauses in Requirement 7, so the report renders the bullets in
    a stable, predictable order (R7.12).

    The function is pure: it does not read from disk, does not mutate
    its inputs, and does not call into Phase 1 helpers other than
    classify_comparison (used to filter to Strict_Comparison-eligible
    pairs for rules 7.1-7.3).
    """
```

Rule-by-rule sketch (mapping each clause to a small private helper inside
`compare_train_profiles.py`):

Rules 7.1, 7.2, and 7.3 share the same "latest-vs-immediately-previous
strict-eligible" anchor. The Anomaly_Detector applies them per
Profile_Group as follows, and only as follows:

1. Sort the Profile_Group's Run_Records by `timestamp` ascending.
2. Identify `latest`, the Run_Record with the maximum `timestamp` in the
   group.
3. Scan **backward** through the earlier runs in that profile group, in
   descending `timestamp` order, and find the first prior Run_Record
   `prev` such that `classify_comparison(prev, latest) == "strict"`.
4. If such a `prev` exists, apply rules 7.1, 7.2, and 7.3 only to that
   single `(prev, latest)` pair.
5. If no such `prev` exists for that profile, the detector emits **no**
   warnings under rules 7.1, 7.2, or 7.3 for that profile.

Rules 7.1, 7.2, and 7.3 therefore never walk every consecutive
strict-eligible pair in the Profile_Group's history; they always anchor
on `latest` and look at exactly one prior strict-eligible pairing.

- **7.1 metric drop**: For the single `(prev, latest)` pair identified
  above, compute `delta = float(latest.holdout_f1_macro) - float(prev.holdout_f1_macro)`.
  When `delta < -0.02`, emit a warning naming both `run_id`s, the delta,
  and the profile.
- **7.2 accuracy up, F1 down**: For the same `(prev, latest)` pair, emit
  a warning when `holdout_accuracy_latest > holdout_accuracy_prev` and
  `holdout_f1_macro_latest < holdout_f1_macro_prev` (both deltas
  non-zero).
- **7.3 runtime ±50%**: For the same `(prev, latest)` pair, emit a
  warning when `abs(runtime_latest - runtime_prev) / runtime_prev > 0.5`.
  Both runtimes must be present and `runtime_prev > 0`.

Rules 7.4-7.10 are unchanged from the original description: they are
per-record (7.4-7.8) or per-cross-profile-pair (7.9, 7.10) checks and
do not perform any historical scan over Profile_Group history.

- **7.4 / 7.5 / 7.6 missing field**: For every Run_Record in scope, emit a
  warning when `dataset_signature` / `split_protocol` / `best_model` is
  missing or empty (whitespace-only counts as empty). One bullet per rule per
  affected `run_id`.
- **7.7 unknown profile included**: For every Run_Record in scope whose
  `train_profile == "unknown"`, emit a warning naming the `run_id`. Only
  triggers when `include_unknown` is True (otherwise the unknown rows are
  not in scope).
- **7.8 report-grade without F1**: For every Run_Record in scope whose
  `report_grade == "true"` (case-insensitive) AND whose
  `holdout_f1_macro` is missing or empty, emit a warning naming the
  `run_id`.
- **7.9 GPU slower than CPU**: For each speed mode in `{"quick", "full"}`,
  read the `latest` selection from `selections[f"{speed}_cpu"]` and from
  `selections[f"{speed}_gpu"]`. When both are present, both have strictly-
  positive `runtime_seconds`, and the GPU runtime is strictly greater than
  the CPU runtime, emit a warning naming both `run_id`s, the runtime delta,
  and both profiles.
- **7.10 quick > full F1 by > 0.03**: For each device mode in
  `{"cpu", "gpu"}`, read the `latest` selection from the matching
  `quick_*` and `full_*` profiles. When both are present, both have
  `holdout_f1_macro` populated, and `quick - full > 0.03`, emit a
  warning naming both `run_id`s, the macro-F1 delta, both profiles, and
  the literal note "quick split may be overfitting".

The Anomaly_Detector returns the full list. The Report_Generator renders
exactly the warnings the detector emitted, with no synthesized bullets
(R7.12).

### `Report_Generator`

```python
def render_report(
    *,
    records_in_scope: list[dict],
    grouped: dict[str, list[dict]],
    selections: dict[str, ProfileSelections],
    pairs: list[ComparisonPair],
    anomalies: list[AnomalyWarning],
    selected_profiles_in_scope: list[str],   # ordered for the metadata block
    output_path: Path,
    generation_date: str,                    # YYYY-MM-DD
    include_unknown: bool,
    latest_only: bool,
) -> str:
    """Return the full Markdown body as a string.

    The function does not write to disk; the caller is responsible for
    Path.write_text after Output_Path_Resolver chooses the path (R10.4).
    """
```

#### Section layout (R8.3)

The function emits, in this exact order:

1. `# Train Profile Comparison Report` (R8.1)
2. The metadata block (R8.2). Format:

   ```markdown
   - Generated: 2026-05-12
   - Output: reports/experiment_logs/2026-05-12_train_profile_comparison.md
   - Profiles in scope: quick_cpu, quick_gpu, full_cpu, full_gpu
   - Source: experiments/run_history/index.csv (read-only via Phase 1 load_run_history)
   ```

   The literal one-liner used for the source / read-only summary is:

   > "This report is read-only and uses the Phase 1 run history."

3. `## Summary` — a short prose paragraph stating the number of runs in scope,
   the number of profiles with at least one run, and the count of
   report-grade candidates. This is descriptive only and SHALL NOT use the
   words `improved`, `improvement`, `better`, `superior`, or `outperforms`
   (R6.7).
4. `## Latest Run Per Profile` — one row per Profile_Group's `latest` value,
   rendered with the run-row column schema from Requirement 9. Profiles with
   no runs render a row whose every cell is the literal `-` marker (R4.6).
5. `## Best Run Per Profile` — same shape, populated from `best`.
6. `## Fastest Run Per Profile` — same shape, populated from `fastest`.
7. `## Runtime Comparison` — for each Comparison_Pair (A, B, C, D) the
   Report_Generator emits one **comparison entry**. A comparison entry
   consists of:
   (a) a short one-line summary of the form
   `[<classification>] Pair <label> <profile_left> vs <profile_right>: runtime delta <delta>s.`,
   where `<classification>` is one of `strict`, `contextual`, or
   `incomparable`. For `[contextual]` and `[incomparable]` entries the
   summary line ends with the literal suffix
   `Not a confirmed improvement.`; for `[incomparable]` entries the
   runtime delta is omitted from the summary and a `Reason: ...`
   phrase naming the offending field is included instead.
   (b) immediately under the summary, **two row blocks rendered using
   the full nineteen-column run-row schema from Requirement 9** — the
   first row is the left side (`profile_left`), the second is the
   right side (`profile_right`). Both row blocks belong to the same
   comparison entry.
   When at least one side is missing, the comparison entry is replaced
   by the literal line `No comparison available.` (R5.5) and no row
   blocks are emitted for that pair.
8. `## Metric Comparison` — same shape as section 7. Each comparison
   entry is a one-line summary plus two nineteen-column row blocks
   (left, then right). The summary carries the metric delta (the delta
   of `holdout_f1_macro` from `compare_two_runs(...).metric_delta`)
   instead of the runtime delta. The same labelling rules apply
   (`[strict]` / `[contextual]` / `[incomparable]`, with the literal
   suffix `Not a confirmed improvement.` on `[contextual]` and
   `[incomparable]` entries; `Reason: ...` on `[incomparable]` entries).
9. `## Strict Comparisons` — for each Profile_Group, the Report_Generator
   emits one comparison entry for the latest pair of
   Strict_Comparison-eligible runs (most-recent vs immediately-previous
   strict-eligible). Each entry is:
   (a) a one-line summary of the form
   `[strict] <profile> <new_run_id> vs <prev_run_id>: macro-F1 delta <delta>, runtime delta <delta>s.`;
   (b) two nineteen-column row blocks — the new run first, then the
   previous run.
   Profiles with fewer than two strict-eligible runs render the literal
   line `No strict comparison available.` and emit no row blocks for
   that profile. `[incomparable]` strict-position entries (e.g. when
   only two runs exist for a profile and they are classified
   incomparable) render in this section per R6.4 with the
   `[incomparable]` label, the `Reason: ...` phrase, the literal suffix
   `Not a confirmed improvement.`, no numeric deltas in the summary, and
   the same two nineteen-column row blocks (left side first, right side
   second).
10. `## Contextual Cross-Profile Comparisons` — one
    `### Pair X: <left> vs <right>` subsection per Comparison_Pair
    (A, B, C, D) in alphabetical order (R8.4). The body of each
    subsection contains, in this order:
    - The pair's `purpose` line.
    - One comparison entry: the classification-labelled one-line summary
      (`[strict]`, `[contextual]` with the literal suffix
      `Not a confirmed improvement.`, or `[incomparable]` with
      `Reason: ...` and the same suffix per Requirement 6) followed
      immediately by **two nineteen-column row blocks** (left side
      first, right side second) rendered using the run-row schema from
      Requirement 9.
    - When at least one side is missing, the entire comparison entry is
      replaced by the literal line `No comparison available.` (R5.5)
      and no row blocks or delta values are emitted.
11. `## Anomaly Warnings` — one bullet per emitted `AnomalyWarning.message`,
    in emission order. When the detector emits zero warnings, the section
    body is the literal text `No anomalies detected.` (R7.13).
12. `## Report-Grade Candidates` — one row per Run_Record in scope whose
    `report_grade` equals the case-insensitive string `"true"`, regardless
    of `train_profile` (R4.5). Uses the run-row column schema from R9.1.
13. `## Notes for Academic Report` — short prose summary (3-6 bullets)
    that:
    - Names the latest report-grade candidate per profile (or notes its
      absence).
    - Restates that every cross-profile delta is contextual and not a
      confirmed improvement (R6.7).
    - Cites the dataset signature and split protocol shared by the strict
      comparisons rendered in section 9.
14. `## Next Recommended Experiments` — short prose summary (3-6 bullets)
    that proposes follow-up runs based on the gaps observed (e.g. "Run a
    full GPU candidate; current `full_gpu` group is empty"). The wording
    is descriptive and avoids improvement claims (R6.7).

Empty sections (e.g. no Run_Records anywhere) still emit their `##` header
followed by either the literal `-` line or the literal `No data available.`
line (R8.5). The Report_Generator does not emit any additional top-level
`##` section beyond these twelve (R8.6); incomparable cross-profile pair
entries live inside the relevant `### Pair X` subsection of section 10
(R8.6, R6.4), and incomparable strict-position entries live inside section 9.

#### Run-row column schema (R9)

Every Run_Record rendered anywhere in the report — in the per-profile
tables (`## Latest Run Per Profile`, `## Best Run Per Profile`,
`## Fastest Run Per Profile`), in the `## Report-Grade Candidates`
table, and as part of every comparison entry under `## Runtime
Comparison`, `## Metric Comparison`, `## Strict Comparisons`, and
`## Contextual Cross-Profile Comparisons` — uses the same nineteen
columns, in this exact order:

```
| run_id | timestamp | train_profile | speed_mode | device_mode |
| selected_models | xgb_device | git_commit | dataset_signature |
| split_protocol | best_model | holdout_accuracy | holdout_f1_macro |
| cv_f1_macro_mean | runtime_seconds | report_grade | warnings | notes |
| summary_path |
```

Empty / missing cells render as the literal `-` (R9.2). The
`selected_models` cell renders the value already serialized by Phase 1 in
`index.csv` (lowercased, deduped, alphabetically sorted, comma-joined);
the Report_Generator passes this through verbatim (R9.3).

A **comparison entry** in any of the four comparison sections is a
one-line summary (carrying the classification label, any applicable
metric or runtime delta, the `Reason: ...` phrase for `[incomparable]`,
and the `Not a confirmed improvement.` suffix where applicable) followed
immediately by **two nineteen-column row blocks** rendered with this
schema — the left side first, the right side second. The summary line is
supplementary; the two nineteen-column row blocks are mandatory for
every comparison entry that has both sides available, and they are
clearly part of the same comparison entry. The Report_Generator does
**not** introduce any reduced or alternative comparison-row schema:
whenever a Run_Record is rendered in a comparison section, every one of
its nineteen columns is rendered.

### `Output_Path_Resolver`

```python
def resolve_output_path(
    *,
    cli_output: str | None,
    today: str,                   # YYYY-MM-DD
    project_root: Path,
) -> Path:
    """Decide the output Markdown path per Requirement 10.

    Rules:
      1. When cli_output is None, candidate is
         project_root / 'reports' / 'experiment_logs' /
         f'{today}_train_profile_comparison.md'.            (R10.1)
      2. When cli_output is supplied, candidate is Path(cli_output)
         (resolved against project_root if relative).      (R10.2)
      3. When the candidate path already exists, append a numeric
         suffix '_2', '_3', '_4', ... before '.md' and return the
         smallest N >= 2 that does not exist.              (R10.3)
      4. The function does not create the parent directory; the caller
         calls resolve_output_path(...).parent.mkdir(parents=True,
         exist_ok=True) before write_text.                  (R10.6)
    """
```

The numeric-suffix loop starts at `N=2` and walks `N=3, 4, 5, ...` until a
path with the form `<base>_<N>.md` does not exist on disk. The loop has an
implicit upper bound (`N` increments until the loop terminates); a defensive
cap of `1024` is reasonable to prevent runaway loops if the directory is
under heavy concurrent write load. Hitting the cap raises a clear
`RuntimeError` so the failure surfaces immediately.

### `main(argv: list[str] | None = None) -> int`

```python
def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)

    # 1. Resolve project root.
    project_root = Path(__file__).resolve().parents[2]

    # 2. Read run history exclusively via Phase 1.
    records = load_run_history(project_root, limit=None)

    # 3. Apply CLI filters.
    selected = set(args.profile) if args.profile else None
    in_scope = filter_records(
        records,
        selected_profiles=selected,
        include_unknown=args.include_unknown,
    )

    # 4. Group, select, pair, and detect anomalies.
    grouped = group_by_profile(in_scope)
    selections = {
        profile: select_per_profile(profile, grouped.get(profile, []), latest_only=args.latest_only)
        for profile in _profiles_in_scope(selected, args.include_unknown)
    }
    pairs = build_required_pairs(selections)
    anomalies = detect_anomalies(
        in_scope, grouped, selections, include_unknown=args.include_unknown,
    )

    # 5. Resolve the output path and render.
    today = datetime.now().strftime("%Y-%m-%d")
    output_path = resolve_output_path(
        cli_output=args.output, today=today, project_root=project_root,
    )
    output_path.parent.mkdir(parents=True, exist_ok=True)
    body = render_report(
        records_in_scope=in_scope,
        grouped=grouped,
        selections=selections,
        pairs=pairs,
        anomalies=anomalies,
        selected_profiles_in_scope=sorted(selections.keys()),
        output_path=output_path,
        generation_date=today,
        include_unknown=args.include_unknown,
        latest_only=args.latest_only,
    )
    output_path.write_text(body, encoding="utf-8")
    print(output_path.as_posix())
    return 0
```

The `print(output_path.as_posix())` line satisfies R10.5; `return 0` /
`SystemExit(0)` is the success exit code. `parse_args` already exits with a
non-zero code on invalid input via `parser.error`.

---

## Data Models

### `Run_Record`

A `Run_Record` is the dictionary returned by `load_run_history`. Phase 1
guarantees it contains every column listed in `INDEX_COLUMNS` (an empty
string for missing values) **plus** any field hydrated from the per-run
`run.json`. The Phase 2 design treats the following fields as load-bearing:

| field | type | source | notes |
|---|---|---|---|
| `run_id` | str | index.csv | Stable identity (R4, R7, R9) |
| `timestamp` | str | index.csv | ISO-8601; lex-sortable |
| `mode` | str | index.csv | `quick` / `full` / `smoke` |
| `train_profile` | str | hydrate_legacy_run | One of the four known values or `unknown` |
| `speed_mode` | str | hydrate_legacy_run | `quick` / `full` / `unknown` |
| `device_mode` | str | hydrate_legacy_run | `cpu` / `gpu` / `unknown` |
| `selected_models` | str | index.csv | Pre-serialized by Phase 1 |
| `xgb_device` | str | index.csv (or run.json hydrate) | `cpu` / `cuda` / empty |
| `git_commit` | str | index.csv | |
| `dataset_signature` | str | index.csv | Used by classify_comparison (Phase 1) |
| `split_protocol` | str | index.csv | Used by classify_comparison (Phase 1) |
| `best_model` | str | index.csv | Used by classify_comparison (Phase 1) |
| `holdout_accuracy` | str (numeric or empty) | index.csv | |
| `holdout_f1_macro` | str (numeric or empty) | index.csv | Used by select_per_profile (best) |
| `cv_f1_macro_mean` | str (numeric or empty) | index.csv | |
| `runtime_seconds` | str (numeric or empty) | index.csv | Used by select_per_profile (fastest) |
| `report_grade` | str | index.csv | `"True"` / `"False"` (case-insensitive match for `"true"`) |
| `evaluation_protocol` | str | index.csv | Canonical JSON; used by classify_comparison |
| `warnings` | str | index.csv | `" | "` separated |
| `notes` | str | index.csv | |
| `summary_path` | str | index.csv (or run.json hydrate) | |

The Phase 2 script does not redefine or extend this schema (R14.7); it only
**reads** these fields. The schema mirrors the one already defined in
`src/utils/run_history.py::INDEX_COLUMNS`.

### `ProfileSelections`

```python
@dataclass(frozen=True)
class ProfileSelections:
    profile: str
    latest: dict | None
    best: dict | None
    fastest: dict | None
    latest_report_grade: dict | None
    all_runs: list[dict]
```

Each field is either `None` (the selection has no candidate) or a Run_Record
dictionary. The Report_Generator uses `None` as the trigger to render the
literal `-` cell value (R4.6).

### `ComparisonPair`

```python
@dataclass(frozen=True)
class ComparisonPair:
    label: str
    purpose: str
    profile_left: str
    profile_right: str
    run_left: dict | None
    run_right: dict | None
    classification: str  # 'strict' | 'contextual' | 'incomparable' | 'no_comparison'
    comparison: dict | None  # output of Phase 1 compare_two_runs
    incomparable_reason: str
```

The `classification` field is set verbatim from `classify_comparison(...)`
when both sides exist (R3.4). The synthetic value `'no_comparison'` is used
only when at least one side is missing, so the Report_Generator can render
the explicit "no comparison available" message from R5.5 without confusing
it with a `[contextual]` or `[incomparable]` rendering.

### `AnomalyWarning`

```python
@dataclass(frozen=True)
class AnomalyWarning:
    code: str
    message: str
```

The `code` field is informational (used in tests to assert which rule
fired). The `message` field is what the Report_Generator renders verbatim
under `## Anomaly Warnings`.

### Sequence diagram

```mermaid
sequenceDiagram
    participant U as User CLI
    participant CLI as compare_train_profiles.py
    participant RH as run_history (Phase 1)
    participant FS as Filesystem

    U->>CLI: argv (--profile, --latest-only, --include-unknown, --output)
    CLI->>CLI: parse_args(argv)
    CLI->>RH: load_run_history(project_root, limit=None)
    RH-->>CLI: list[Run_Record] (already hydrated via hydrate_legacy_run)
    CLI->>CLI: filter_records(...) per --profile / --include-unknown
    CLI->>CLI: group_by_profile(...)
    CLI->>CLI: select_per_profile(...) for each profile in scope
    CLI->>RH: classify_comparison(left, right) for each Comparison_Pair
    RH-->>CLI: 'strict' | 'contextual' | 'incomparable'
    CLI->>RH: compare_two_runs(left, right)
    RH-->>CLI: dict with metric_delta / runtime_delta / classification
    CLI->>CLI: detect_anomalies(...)
    CLI->>CLI: render_report(...)
    CLI->>CLI: resolve_output_path(...)
    CLI->>FS: parent.mkdir(parents=True, exist_ok=True)
    CLI->>FS: write_text(body, encoding='utf-8')
    CLI-->>U: print(output_path); exit 0
```

### Phase 1 reuse table

| Phase_1_Symbol | Module | Used by Phase 2 for |
|---|---|---|
| `load_run_history` | `src/utils/run_history.py` | Reading run history (R3.1) |
| `hydrate_legacy_run` | `src/utils/run_history.py` | Implicitly, via `load_run_history` (R3.5) |
| `classify_comparison` | `src/utils/run_history.py` | Strict / contextual / incomparable label (R3.2, R3.4, R6.1) |
| `compare_two_runs` | `src/utils/run_history.py` | Metric and runtime deltas in tables (R3.3) |
| `canonical_evaluation_protocol` | `src/utils/run_history.py` | Display-side helper for evaluation-protocol identifiers in run rows (R3.4) |
| `EvaluationProtocol` | `src/utils/run_history.py` | Type for the (rare) case where Phase 2 needs to re-canonicalize a structured protocol for display |
| `INDEX_COLUMNS` | `src/utils/run_history.py` | Documentation reference only; Phase 2 does not iterate the constant |
| `RUN_HISTORY_DIR` | `src/utils/run_history.py` | Documentation reference only; Phase 2 does not read it directly |

No other Phase 1 symbol is imported. In particular, Phase 2 does not import
`_build_index_row`, `append_run_index`, `finalize_run_context`,
`create_run_context`, `write_comparison_summary`, or any private helper
prefixed with an underscore (R3.6, R14.7).

---

## Correctness Properties


*A property is a characteristic or behavior that should hold true across all
valid executions of a system — essentially, a formal statement about what the
system should do. Properties serve as the bridge between human-readable
specifications and machine-verifiable correctness guarantees.*

This feature is a pure read-side adapter over the Phase 1 run-history
utilities. The components in scope (`Profile_Filter`, `Profile_Selector`,
`Pair_Builder`, `Anomaly_Detector`, `Report_Generator`, `Output_Path_Resolver`)
are pure functions over already-loaded `Run_Record` dictionaries. The
properties below are the **design contract** for these functions. They
are validated primarily via deterministic pytest unit tests with
hand-crafted positive and negative fixtures (see the Testing Strategy
section); the implementer is not required to map one property test to
each design property.

### Property 1: Filter scope membership

For any list of `Run_Record` dictionaries `R`, any optional set of selected
profiles `S` (either `None` or a non-empty subset of the four known
profiles), and any boolean `include_unknown`, the records returned by
`filter_records(R, selected_profiles=S, include_unknown=include_unknown)`
are exactly those `r` in `R` whose `train_profile` is in the set
`(S if S is not None else KNOWN_PROFILES) ∪ ({'unknown'} if include_unknown else ∅)`.

**Validates: Requirements 2.4, 2.5, 2.9, 2.10**

### Property 2: --profile is repeatable and accumulates

For any non-empty list of profile values drawn from the four known
profiles (with possible repetition and arbitrary ordering), the namespace
returned by `parse_args(['--profile', p1, '--profile', p2, ...])` carries
a `.profile` whose elements form a list whose `set` equals the input set.

**Validates: Requirements 2.2, 2.3**

### Property 3: --latest-only collapses each group to its newest run

For any list of `Run_Record`s belonging to a single profile, the
`ProfileSelections` returned by
`select_per_profile(profile, runs, latest_only=True)` has either
`all_runs == []` (when `runs` is empty) or `all_runs` equal to the
single record with the maximum `timestamp` value. In the non-empty
case, every other selection field (`latest`, `best`, `fastest`,
`latest_report_grade`) is either that single record or `None` — never
any other record.

**Validates: Requirements 2.7**

### Property 4: Latest selection is the maximum-timestamp record

For any non-empty list of `Run_Record`s `runs`, the `latest` field of
`select_per_profile(profile, runs, latest_only=False)` is a record `r ∈ runs`
whose `timestamp` is the maximum `timestamp` over `runs`. For the empty
list, `latest` is `None`.

**Validates: Requirements 4.1**

### Property 5: Best selection is the maximum-`holdout_f1_macro` record

For any non-empty list of `Run_Record`s `runs`, let
`with_f1 = [r for r in runs if r['holdout_f1_macro'] parses to a finite float]`.
If `with_f1 == []`, the `best` field of
`select_per_profile(profile, runs, latest_only=False)` is `None`. Otherwise,
`best` is a record `r ∈ with_f1` whose parsed `holdout_f1_macro` is the
maximum over `with_f1`.

**Validates: Requirements 4.2**

### Property 6: Fastest selection is the minimum strictly-positive runtime

For any non-empty list of `Run_Record`s `runs`, let
`with_runtime = [r for r in runs if r['runtime_seconds'] parses to a strictly-positive finite float]`.
If `with_runtime == []`, the `fastest` field of
`select_per_profile(profile, runs, latest_only=False)` is `None`. Otherwise,
`fastest` is a record `r ∈ with_runtime` whose parsed `runtime_seconds` is
the minimum over `with_runtime`.

**Validates: Requirements 4.3**

### Property 7: Latest-report-grade selection is the maximum-timestamp report-grade record

For any non-empty list of `Run_Record`s `runs`, let
`rg = [r for r in runs if str(r['report_grade']).strip().lower() == 'true']`.
If `rg == []`, the `latest_report_grade` field is `None`. Otherwise it
is a record `r ∈ rg` whose `timestamp` is the maximum over `rg`.

**Validates: Requirements 4.4**

### Property 8: Report-Grade Candidates section lists every report-grade record

For any list of `Run_Record`s `R` in scope, the rows rendered under
`## Report-Grade Candidates` correspond exactly to the records `r ∈ R`
whose `str(r['report_grade']).strip().lower() == 'true'`, regardless of
`train_profile`.

**Validates: Requirements 4.5**

### Property 9: Empty selections render the explicit '-' marker

For any input where a profile selection (`latest`, `best`, `fastest`, or
`latest_report_grade`) is `None`, every cell in the corresponding
rendered table row equals the literal string `-`.

**Validates: Requirements 4.6, 9.2**

### Property 10: Pair classification matches `classify_comparison` verbatim

For any `Run_Record` pair `(left, right)` where both sides are non-`None`,
the `classification` field of the corresponding `ComparisonPair` produced
by `build_required_pairs` equals `classify_comparison(left, right)`. When
either side is `None`, the field is the synthetic literal `'no_comparison'`,
and the pair is rendered with the explicit "No comparison available." line
without any fabricated delta.

**Validates: Requirements 3.4, 5.5, 6.1**

### Property 11: Comparison rendering rules by classification

For any rendered comparison entry whose classification is `c`:

- when `c == 'strict'`, the entry contains the literal `[strict]` label and
  does not contain the suffix `Not a confirmed improvement.`;
- when `c == 'contextual'`, the entry contains the literal `[contextual]`
  label and the literal suffix `Not a confirmed improvement.`;
- when `c == 'incomparable'`, the entry contains the literal `[incomparable]`
  label, no numeric `metric_delta` value, no numeric `runtime_delta` value,
  a `Reason:` phrase naming the offending field
  (`dataset_signature` / `split_protocol` / a Phase 1 fallback), and the
  literal suffix `Not a confirmed improvement.`;
- when `c ∈ {'contextual', 'incomparable'}`, the entry contains none of
  the words `improved`, `improvement`, `better`, `superior`, or
  `outperforms` (case-insensitive).

**Validates: Requirements 6.2, 6.3, 6.4, 6.5, 6.7**

### Property 12: Anomaly rule firing matches the rule predicate

For each anomaly rule `k ∈ {7.1, 7.2, ..., 7.10}` and any record set `R`,
the warning with code `k` is in
`detect_anomalies(R, grouped, selections, include_unknown=...)` if and only
if the predicate of clause `k` (as stated in `requirements.md`) holds for
some witness drawn from `R`. The warning message names every identifier
that clause `k` requires (both `run_id`s, the relevant delta, the relevant
profile names).

For rules 7.1, 7.2, and 7.3 specifically, the "witness" pair is fixed by
the Anomaly_Detector design: per Profile_Group, it is the unique pair
`(prev, latest)` where `latest` is the maximum-`timestamp` Run_Record in
that profile and `prev` is the most recent earlier Run_Record in that
same profile for which `classify_comparison(prev, latest) == "strict"`.
The properties for rules 7.1/7.2/7.3 therefore refer only to that single
latest-vs-immediately-previous-strict-eligible pair per profile, never
to arbitrary historical pairs in the Profile_Group's history. When no
such `prev` exists for a profile, no warning under rule 7.1, 7.2, or 7.3
is emitted for that profile.

**Validates: Requirements 7.1, 7.2, 7.3, 7.4, 7.5, 7.6, 7.7, 7.8, 7.9, 7.10**

### Property 13: Anomaly detector emits every applicable warning

For any record set `R` that triggers `n` distinct rule predicates (drawn
from clauses 7.1-7.10), the list returned by `detect_anomalies(R, ...)`
contains a warning for each of those `n` predicates. The detector does not
short-circuit. The Report_Generator's `## Anomaly Warnings` section
contains exactly one bullet per emitted warning, in emission order, with no
synthesized bullets that were not emitted by the detector.

**Validates: Requirements 7.11, 7.12**

### Property 14: Section layout is exactly the twelve fixed top-level sections

For any input, the rendered Markdown contains the sequence of top-level
`##` headers exactly equal to (in this exact order):

1. `Summary`
2. `Latest Run Per Profile`
3. `Best Run Per Profile`
4. `Fastest Run Per Profile`
5. `Runtime Comparison`
6. `Metric Comparison`
7. `Strict Comparisons`
8. `Contextual Cross-Profile Comparisons`
9. `Anomaly Warnings`
10. `Report-Grade Candidates`
11. `Notes for Academic Report`
12. `Next Recommended Experiments`

with no additional top-level `##` line outside this list.
Each section header is followed either by content or by the literal
empty-marker line (`-` or `No data available.`) when the section has no
content.

**Validates: Requirements 8.1, 8.3, 8.5, 8.6**

### Property 15: Pair subsections under section 10 in alphabetical order

For any input, the rendered Markdown contains the four subsection headers
under the top-level `Contextual Cross-Profile Comparisons` section exactly
equal to:

1. `### Pair A: quick_cpu vs quick_gpu`
2. `### Pair B: full_cpu vs full_gpu`
3. `### Pair C: quick_gpu vs full_gpu`
4. `### Pair D: quick_cpu vs full_cpu`

in this exact order. No additional `^### Pair ` heading appears under
that section.

**Validates: Requirements 5.1, 5.2, 5.3, 5.4, 8.4**

### Property 16: Run-row column schema is the same nineteen columns in the same order

For any rendered `Run_Record` row in any of the per-profile tables, in
either of the two row blocks that make up a comparison entry under any
of the four comparison sections (`## Runtime Comparison`,
`## Metric Comparison`, `## Strict Comparisons`,
`## Contextual Cross-Profile Comparisons`), or in the report-grade
candidates table, the columns appear in this exact order:

```
run_id, timestamp, train_profile, speed_mode, device_mode,
selected_models, xgb_device, git_commit, dataset_signature,
split_protocol, best_model, holdout_accuracy, holdout_f1_macro,
cv_f1_macro_mean, runtime_seconds, report_grade, warnings, notes,
summary_path
```

The `selected_models` cell renders the value already serialized by Phase 1
in `index.csv`, byte-for-byte, with no further transformation. Any cell
whose underlying value is missing or empty renders as the literal `-`.
No reduced or alternative comparison-row schema is permitted: a
comparison entry whose two sides both exist always renders both sides
using all nineteen columns above.

**Validates: Requirements 9.1, 9.2, 9.3**

### Property 17: Output_Path_Resolver picks the correct path

For any `today` string of the form `YYYY-MM-DD`, any optional `cli_output`
value (either `None` or a string ending in `.md`), and any pre-existing
collision set under the candidate's parent directory, the path returned by
`resolve_output_path(cli_output=..., today=..., project_root=...)`
satisfies all of:

- when `cli_output is None`, the candidate path is
  `<project_root>/reports/experiment_logs/<today>_train_profile_comparison.md`;
- when `cli_output` is supplied with a `.md` value, the candidate path is
  `Path(cli_output)` (resolved against `project_root` if relative);
- when the candidate path does not exist on disk, the returned path equals
  the candidate;
- when the candidate path exists, the returned path equals the candidate
  with the smallest integer `N >= 2` appended as `_N` immediately before
  `.md` for which the resulting path does not exist;
- the returned path is never equal to any pre-existing path.

**Validates: Requirements 10.1, 10.2, 10.3**

### Property 18: Read-only filesystem invariant

For any invocation `main(argv)` that succeeds and writes to a resolved
output path `P`:

- the only filesystem path under `reports/`, `data/`, `models/`,
  `experiments/`, `src/utils/`, or any per-run directory whose contents
  change as a result of the invocation is `P` (and its parent directory,
  which may be created if missing);
- `experiments/run_history/index.csv`, every per-run `run.json`, and every
  per-run summary Markdown file are byte-identical before and after the
  invocation;
- no file under `experiments/run_history/quick/`,
  `experiments/run_history/full/`, `experiments/run_history/smoke/`,
  `experiments/run_history/quick_cpu/`,
  `experiments/run_history/quick_gpu/`,
  `experiments/run_history/full_cpu/`, or
  `experiments/run_history/full_gpu/` is created, modified, moved, or
  deleted.

**Validates: Requirements 3.6, 10.4, 14.2, 14.3**

### Property 19: Hydration of legacy profile fields

For any legacy `Run_Record` whose `index.csv` row lacks the
`train_profile`, `speed_mode`, or `device_mode` columns but whose
`mode` and `xgb_device` (or `config.xgb_device`) values are populated,
the record returned by `load_run_history` has `train_profile`,
`speed_mode`, and `device_mode` set per
`infer_train_profile_from_legacy(mode, xgb_device)`. For unrecognized
combinations (including `mode == 'smoke'`), the inferred triple is the
literal `('unknown', 'unknown', 'unknown')`.

This property is a Phase 1 invariant; Phase 2 verifies it transitively
by relying on `load_run_history`. The Phase 2 test suite exercises this
property by constructing a fixture `index.csv` with legacy-shaped rows
and asserting the loaded records are correctly hydrated.

**Validates: Requirements 3.5**

### Property 20: Anomaly Warnings empty case

For any input that produces zero anomaly warnings, the rendered
`## Anomaly Warnings` section body equals the literal text
`No anomalies detected.`.

**Validates: Requirements 7.13**

---

## Error Handling

The script's failure modes are bounded and predictable because every
non-trivial logic path is a pure transformation over already-validated
inputs.

### CLI argument errors

`argparse` reports invalid `--profile` values, invalid uses of
`--latest-only` / `--include-unknown` (e.g. supplying a value), and
unknown flags by calling `parser.error(...)`, which prints usage to
stderr and exits with code 2. R2.13 is satisfied by `choices=` on
`--profile`. R2.12 (`--output` must end in `.md`) is enforced manually
after parsing with `parser.error(f"--output must end in '.md' (got: {value!r})")`.

### Empty run history

When `experiments/run_history/index.csv` does not exist or is empty,
`load_run_history` returns an empty list. Every component downstream is
defined for the empty case: `filter_records` returns `[]`, `group_by_profile`
returns `{}`, `select_per_profile` produces `ProfileSelections` with every
selection field set to `None`, `build_required_pairs` produces four
`ComparisonPair`s with `classification == 'no_comparison'`, and
`detect_anomalies` returns `[]`. The Report_Generator emits the twelve
section headers with empty markers (R8.5) and the literal
`No anomalies detected.` for the warnings section. The script exits 0.

### Malformed numeric fields

`holdout_f1_macro`, `holdout_accuracy`, `runtime_seconds`, and
`cv_f1_macro_mean` come from `index.csv` as strings. The `Profile_Selector`
parses them defensively: empty strings, whitespace-only strings, `None`,
and non-numeric strings are treated as missing. `float('nan')` and
`float('inf')` parse successfully but are excluded from `best` /
`fastest` selections via the `not math.isfinite(...)` check. The script
never raises on a single malformed cell.

### Filesystem errors on output

`Path.mkdir(parents=True, exist_ok=True)` raises
`PermissionError` / `OSError` only when the user cannot create the
directory. `Path.write_text` raises on permission errors or full disks.
These exceptions propagate to the caller; no defensive `except` block
swallows them. The script exits with a non-zero code when the OS reports
a write failure.

### Phase 1 import errors

If `src.utils.run_history` cannot be imported (for example because the
caller is running outside the repository), the import fails at module
load time and Python prints a stack trace before `main()` is reached.
The script does not paper over this with a fallback — the explicit
failure makes the misuse obvious.

### Defensive caps

The `Output_Path_Resolver` has a defensive cap of `N <= 1024` on the
suffix loop (R10.3). When the cap is hit, the resolver raises
`RuntimeError(f"Could not find an unused output path with suffix _2..._{cap} for {base}")`.
This is documented in the resolver docstring.

### What is NOT handled

The script does not attempt to recover from a corrupted `index.csv`
(missing columns, non-UTF-8 bytes, mismatched quoting). Phase 1's
`csv.DictReader` raises in that case, and Phase 2 propagates the
exception. Recovering is out of scope: the failure indicates a Phase 1
bug or a manual edit to `index.csv`, both of which are higher-priority
issues than producing a comparison report.

---

## Testing Strategy

### Test files

The Implementation_Phase will create exactly two new test files under
`tests/` (R11.1, R11.2):

- `tests/test_compare_train_profiles.py` — selection rules (R4),
  comparison-pair behaviour (R5, R6), CLI flag parsing (R2),
  output-path resolver (R10), filesystem read-only invariant (R3.6,
  R14.2, R14.3), legacy compatibility (R3.5), and hydration of legacy
  rows (R3.5).
- `tests/test_profile_anomaly_detection.py` — one positive and one
  negative case per anomaly rule (R7.1-R7.10), the
  `No anomalies detected.` rendering (R7.13), and the no-short-circuit
  rule (R7.11).

Both files use only `tmp_path` fixtures and never read from or write to
the real `experiments/run_history/` tree, the real
`reports/experiment_logs/` directory, or any real model or data
directory (R11.4). Neither file invokes real training, real CUDA, or
any network call (R11.5). The combined runtime is under sixty seconds
(R11.5).

### Test style and dependencies

The test suite uses **deterministic pytest unit tests with hand-crafted
fixture data**. The Implementation_Phase MUST NOT introduce any new
third-party dependency for testing — in particular, MUST NOT introduce
`hypothesis` or any other property-based testing library (R14.4).

Tests rely only on:

- `pytest` (already in the project's dev dependencies),
- the `tmp_path` fixture for filesystem-isolated test data,
- the Python standard library (`pathlib`, `csv`, `json`, `random`,
  `datetime`, `textwrap`).

Small stdlib `random` + fixed-seed loops are acceptable, but only where
they clearly simplify a specific helper test (for example asserting that
`select_per_profile` picks the maximum-`timestamp` record across a
randomly shuffled but seeded list). Any such loop is capped at a small
iteration count (typically 20-50) so the suite stays fast. Loops MUST
seed `random` explicitly (`random.Random(seed)`) so failures are
reproducible. The combined runtime of the two test files is under sixty
seconds (R11.5).

### How the correctness properties are validated

The "Correctness Properties" section above is the design contract for
the Phase 2 components. The properties stay in the design as the
authoritative behavioural specification. They are validated primarily
via deterministic unit tests with hand-crafted positive and negative
cases per requirement clause; the implementer is **not** required to
write one property-based test per design property.

Concretely:

- The selection rules (Properties 3-9) are validated by hand-crafted
  fixtures that build a small list of `Run_Record`s (typically 2-4
  rows) covering the positive case (a clear winner exists) and the
  negative cases (empty group, missing field, ties, etc.) for each
  selection.
- The comparison-rendering rules (Properties 10-11, 14-16) are
  validated by hand-crafted fixtures that build the latest-pair table
  for each Comparison_Pair and assert the rendered Markdown contains
  the expected label, suffix, reason, and nineteen-column row blocks.
- The anomaly rules (Properties 12-13, 20) are validated by one
  positive fixture and one negative fixture per rule clause
  (R7.1-R7.10), plus the `No anomalies detected.` rendering case
  (R7.13) and the no-short-circuit case (R7.11).
- The output-path rule (Property 17) is validated by creating
  pre-existing files inside `tmp_path` and asserting the resolver
  returns the expected suffixed path.
- The read-only filesystem invariant (Property 18) is validated by
  comparing the byte contents of the fixture run-history tree before
  and after `main(argv)` runs.
- The legacy hydration property (Property 19) is validated by
  constructing a fixture `index.csv` with legacy-shaped rows and
  asserting the loaded records carry the inferred profile triple.

### Optional comment-tag convention

As a recommended practice (not a strict requirement), each test that
validates a specific design property MAY carry a leading comment of the
form:

```python
# Feature: train-profile-comparison-report,
# Property 1: For any list of Run_Record dictionaries R, ...
def test_filter_records_membership():
    ...
```

The implementer may abbreviate the property text after the first 80
characters. This convention is helpful for traceability but is not
enforced by the spec; tests that omit the comment still satisfy the
testing requirements.

### Fixture run-history shape

Tests construct fixture run-history trees with the shape
`tmp_path/experiments/run_history/{quick_cpu,quick_gpu,full_cpu,full_gpu}/<run_id>/run.json`
and a fixture `tmp_path/experiments/run_history/index.csv` with the
nine columns required by Phase 1's `INDEX_COLUMNS`. The fixture is
created via small helper functions (`make_record(profile, ...)`,
`write_index(...)`) that the Implementation_Phase can place at the top
of `tests/test_compare_train_profiles.py` for reuse across test
functions.

### What is NOT tested

- No test runs the real `python src/evaluation/compare_train_profiles.py`
  binary against the real repository. Tests use `main(argv)` directly so
  they remain hermetic.
- No test asserts behaviour against the real `experiments/run_history/`.
  The fixture tree under `tmp_path` is the only run-history exercised
  by the test suite (R11.4).
- No test exercises CUDA, training, or network calls (R11.5).
- No test mutates Phase 1 source files; Phase 1 is treated as frozen
  (R14.7).
