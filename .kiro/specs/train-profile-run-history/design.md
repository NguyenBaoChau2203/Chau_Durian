# Design Document

## Overview

This feature introduces a single, named **training profile** abstraction
(`quick_cpu`, `quick_gpu`, `full_cpu`, `full_gpu`) on top of the existing
`--run-mode` and `--xgb-device` flags of `src/models/train_model_advanced.py`,
extends the run-history schema in `src/utils/run_history.py` to capture the new
fields, and tightens the comparison engine so cross-profile deltas are flagged
as **contextual** rather than as confirmed improvements.

The design preserves existing CLI behaviour, existing run-history rows, and the
existing `experiments/run_history/{quick,full,smoke}/` legacy folders. New runs
land in profile-named subfolders. Legacy rows are hydrated in-memory at read
time using the inference rules in R5.2 and the index CSV is rewritten with the
new column set on the next finalize call (R5.5) without losing or reordering
existing rows.

The implementation stays inside the project's lightweight stack: Python stdlib +
`pandas` only (R12.1). No MLflow, no DVC, no auto-final, no long training
(R12.2-R12.4).

### High-level data flow

```
┌──────────────┐   --train-profile   ┌──────────────────────┐
│ User CLI     │────────────────────▶│ resolve_train_profile│  R1, R2, R3
│ (R1, R3)     │   --run-mode        │  (returns Resolved-  │
│              │   --xgb-device      │   Profile dataclass) │
└──────────────┘                     └──────────┬───────────┘
                                                │ (train_profile,
                                                │  run_mode,
                                                │  xgb_device,
                                                │  speed_mode,
                                                │  device_mode)
                                                ▼
                                     ┌──────────────────────┐
                                     │ trainer main()       │  passes through
                                     │ + Evaluation_Protocol│  to run_history
                                     │  builder             │  R4
                                     └──────────┬───────────┘
                                                │
                                                ▼
                                     ┌──────────────────────┐
                                     │ run_history          │
                                     │  - resolve_run_dir   │  R6
                                     │  - finalize_run_     │  R4, R5
                                     │    context (writes   │
                                     │    run.json, index   │
                                     │    row, summary md)  │  R8
                                     │  - classify_         │  R7
                                     │    comparison        │
                                     └──────────────────────┘
```

The arrow from CLI to `resolve_train_profile` is the only new mandatory edge;
when `--train-profile` is omitted, `resolve_train_profile` falls back to the
inference rules implied by R3.1 and the inverse of the R5.2 mapping.

---

## Architecture

### Module-level changes

| File                                      | Change kind | Summary |
|-------------------------------------------|-------------|---------|
| `src/utils/train_profiles.py`             | new         | Canonical home for `PROFILE_TO_CONFIG`, `KNOWN_TRAIN_PROFILES`, `UNKNOWN_PROFILE`, the `ResolvedProfile` dataclass, `infer_train_profile_from_legacy`, `serialize_selected_models`, and any other pure mapping helpers shared by the trainer and run history. Pure module — depends on stdlib only and imports nothing from `src.models.*` or `src.utils.run_history`. |
| `src/models/train_model_advanced.py`      | modify      | Add `--train-profile` argparse, add `resolve_train_profile` (CLI-specific reconciliation), pass profile fields into `create_run_context` config and `finalize_run_context` metrics. Imports `PROFILE_TO_CONFIG`, `KNOWN_TRAIN_PROFILES`, `UNKNOWN_PROFILE`, `ResolvedProfile`, and `infer_train_profile_from_legacy` from `src.utils.train_profiles`. |
| `src/utils/run_history.py`                | modify      | Extend `INDEX_COLUMNS`, add `resolve_run_dir`, `hydrate_legacy_run`, `canonical_evaluation_protocol`, `classify_comparison`, `_mirror_metrics_to_columns`, rewrite `append_run_index` to be migration-safe. Update `write_comparison_summary` to emit strict / contextual labels and explicit empty markers. Imports `PROFILE_TO_CONFIG`, `KNOWN_TRAIN_PROFILES`, `UNKNOWN_PROFILE`, `ResolvedProfile`, `infer_train_profile_from_legacy`, and `serialize_selected_models` from `src.utils.train_profiles`. |
| `tests/test_train_profiles.py`            | new         | CLI parsing + conflict detection (R1, R2, R3, R9.1). |
| `tests/test_run_history_profiles.py`      | new         | Schema, hydration, folder routing, comparison classification (R4, R5, R6, R7, R9.2, R9.3). |
| `experiments/README.md`                   | modify      | Document four profiles + example commands (R10.1, R10.2). |
| `reports/experiment_logs/README.md`       | modify      | Reference profile concept + new folder layout (R10.3). |
| `.ai-context/journal/YYYY-MM-DD_train_profile_run_history.md` | new | Work-journal entry (R11). |

No file under `data/`, `models/`, `reports/figures/`, or pre-existing
`experiments/run_history/quick/`, `experiments/run_history/full/`,
`experiments/run_history/smoke/` is deleted, moved, or rewritten (R6.2, R12.2).

### Design invariant: no circular imports between trainer and run history

`src/utils/run_history.py` **MUST NOT** import from
`src/models/train_model_advanced.py`. The trainer already imports
`src.utils.run_history` (for `create_run_context` / `finalize_run_context`),
so any back-import would form a cycle. To prevent that, every name that both
modules need — the canonical mapping, the `ResolvedProfile` dataclass, the
inverse-inference helper, the `selected_models` serializer — lives in the
new `src/utils/train_profiles.py` module. Both `train_model_advanced.py`
and `run_history.py` import from `train_profiles.py`; neither imports from
the other. Tests likewise import shared symbols from
`src.utils.train_profiles` whenever possible, falling back to the trainer
module only for CLI-specific helpers (`parse_args`, `resolve_train_profile`).

---

## Components and Interfaces

### `src/models/train_model_advanced.py`

#### `parse_args` signature

`parse_args` is updated to accept an optional `argv` argument so unit tests
can exercise CLI parsing without mutating `sys.argv`:

```python
def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(...)
    # ... existing arguments (including the new --train-profile below) ...
    return parser.parse_args(argv)
```

When `argv is None`, `argparse` falls back to `sys.argv[1:]`, so production
behaviour is unchanged. Tests pass `argv` explicitly, e.g.
`parse_args(['--train-profile', 'quick_cpu'])`.

#### New argparse argument

Added inside `parse_args()`, immediately after the existing `--run-mode`
argument, so the help text groups them visually:

```python
parser.add_argument(
    "--train-profile",
    choices=("quick_cpu", "quick_gpu", "full_cpu", "full_gpu"),
    default=None,
    help=(
        "Named training profile. Sets --run-mode and --xgb-device "
        "consistently. Allowed: quick_cpu, quick_gpu, full_cpu, full_gpu. "
        "Omit to keep legacy --run-mode/--xgb-device behaviour."
    ),
)
```

`argparse`'s built-in `choices` validation satisfies R1.1 and R1.2 (it exits
with code 2 and lists the four allowed values).

#### `ResolvedProfile` dataclass

Defined in `src/utils/train_profiles.py` and imported by both
`train_model_advanced.py` and `run_history.py`:

```python
from dataclasses import dataclass

@dataclass(frozen=True)
class ResolvedProfile:
    train_profile: str   # one of quick_cpu, quick_gpu, full_cpu, full_gpu, unknown
    run_mode: str        # quick | full | smoke
    xgb_device: str      # cpu | cuda
    speed_mode: str      # quick | full | unknown
    device_mode: str     # cpu | gpu | unknown
```

The trainer imports it via:

```python
from src.utils.train_profiles import (
    PROFILE_TO_CONFIG,
    KNOWN_TRAIN_PROFILES,
    UNKNOWN_PROFILE,
    ResolvedProfile,
    infer_train_profile_from_legacy,
)
```

#### Resolver function

`resolve_train_profile` is CLI-specific (it inspects an argparse `Namespace`
and calls `parser.error` on conflicts) and therefore stays in
`train_model_advanced.py`. It uses `PROFILE_TO_CONFIG`, `UNKNOWN_PROFILE`,
`ResolvedProfile`, and `infer_train_profile_from_legacy` imported from
`src.utils.train_profiles`:

```python
def resolve_train_profile(
    args: argparse.Namespace,
    parser: argparse.ArgumentParser | None = None,
) -> ResolvedProfile:
    """Reconcile --train-profile with --run-mode and --xgb-device.

    On conflict (R3.2 / R3.3 / R3.5), reports the error via parser.error(message)
    when `parser` is provided, which prints usage to stderr and exits with code 2
    (matching the verbatim strings from the error catalog). When `parser` is
    None (e.g. unit tests), raises SystemExit(2) with the same message string
    so tests can assert on it via pytest.raises(SystemExit).

    Behaviour:
      - If args.train_profile is set, derive run_mode/xgb_device from the
        canonical PROFILE_TO_CONFIG mapping (imported from
        src.utils.train_profiles). If args.run_mode or args.xgb_device
        were also explicitly supplied with disagreeing values, surface the
        profile-specific error via the parser.error / SystemExit(2) branches
        described above (covers R3.2, R3.3, R3.5).
      - If args.train_profile is None, fall back to the legacy code path
        (R3.1) and infer the profile from (run_mode, xgb_device) by
        delegating to infer_train_profile_from_legacy(...) from the
        shared module. For run_mode smoke, that helper returns
        train_profile='unknown' (R6.4).

    Production call site (parse_args / main): pass the live parser, e.g.
    `resolved = resolve_train_profile(args, parser=parser)`. Unit tests can
    omit `parser` and catch SystemExit on the conflict branches.
    """
```

The function uses the single canonical mapping defined in
`src.utils.train_profiles` (see the next section); it does not redefine the
mapping locally.

To make conflict detection precise, `parse_args()` records whether each flag
was explicitly supplied. Two sentinels are used:

- `args.run_mode` defaults to `None` already (kept as-is).
- A new boolean `args.xgb_device_explicit` is computed by inspecting `sys.argv`
  for the literal `--xgb-device` token before argparse re-applies the default.
  Equivalently, the existing default of `cpu` is replaced by `None`, the new
  default. The fallback default of `cpu` is then applied inside
  `resolve_train_profile` only when both `--train-profile` and `--xgb-device`
  are unset.

This avoids ambiguity in the conflict matrix below, where "explicit" means
"present on the command line" and not "equal to the default".

#### Conflict-detection truth table (R3.2, R3.3, R3.5)

For `--train-profile=P` with expected `(run_mode_P, xgb_device_P)` from the
canonical mapping and explicit user-supplied values `R = --run-mode` and
`D = --xgb-device`:

| `--train-profile` | explicit `--run-mode` | explicit `--xgb-device` | Decision | Reason |
|---|---|---|---|---|
| set         | unset            | unset            | accept | derive both from profile (R2) |
| set         | `= run_mode_P`   | unset            | accept | values agree (R3.4) |
| set         | `= run_mode_P`   | `= xgb_device_P` | accept | values agree (R3.4) |
| set         | unset            | `= xgb_device_P` | accept | values agree (R3.4) |
| set         | `≠ run_mode_P` (and not smoke) | any | reject (R3.2) | mismatch on run_mode |
| set         | any              | `≠ xgb_device_P` | reject (R3.3) | mismatch on xgb_device |
| set         | `smoke`          | any              | reject (R3.5) | smoke is never a profile mode |
| invalid     | any              | any              | reject (R1.2) | argparse `choices` blocks earliest |
| unset       | unset            | unset            | accept | fall back, infer profile (R3.1, R5.2 inverse) |
| unset       | any              | any              | accept | legacy behaviour preserved (R3.1, R5.2 inverse) |

#### Inference when `--train-profile` is omitted (R3.1, R5.2 inverse, R13)

```
(run_mode=None,  xgb_device=*    ) → run_mode defaults to "full" if all
                                     three default models selected, else
                                     "quick" (existing logic, unchanged)
(run_mode=quick, xgb_device=cpu  ) → train_profile=quick_cpu        (R13.1)
                                     routed to
                                     experiments/run_history/quick_cpu/<run_id>/
(run_mode=quick, xgb_device=cuda ) → train_profile=quick_gpu        (R13.2)
                                     routed to
                                     experiments/run_history/quick_gpu/<run_id>/
(run_mode=full,  xgb_device=cpu  ) → train_profile=full_cpu         (R13.3)
                                     routed to
                                     experiments/run_history/full_cpu/<run_id>/
(run_mode=full,  xgb_device=cuda ) → train_profile=full_gpu         (R13.4)
                                     routed to
                                     experiments/run_history/full_gpu/<run_id>/
(run_mode=smoke, xgb_device=*    ) → train_profile=unknown,         (R13.6)
                                     speed_mode=unknown, device_mode=unknown,
                                     routed to
                                     experiments/run_history/smoke/<run_id>/
                                     (legacy placement preserved)
any other combination              → train_profile=unknown,
                                     speed_mode=unknown, device_mode=unknown
                                     (defensive fallback)
```

For the four legacy-but-known combinations (R13.1 through R13.4), the new run
is routed into the matching Profile_Folder exactly as if `--train-profile`
had been supplied explicitly (R13.5). This is the same logic as
`infer_train_profile_from_legacy(...)` from `src.utils.train_profiles`, so
CLI-side inference and read-side hydration cannot drift.

---

## Profile mapping table (single canonical source of truth)

The canonical profile mapping lives in `src/utils/train_profiles.py` as
`PROFILE_TO_CONFIG`. It is imported by `src/models/train_model_advanced.py`,
`src/utils/run_history.py`, and the test modules so all three see the same
table:

```python
# src/utils/train_profiles.py

from dataclasses import dataclass
from typing import Iterable

KNOWN_TRAIN_PROFILES: frozenset[str] = frozenset(
    {"quick_cpu", "quick_gpu", "full_cpu", "full_gpu"}
)

PROFILE_TO_CONFIG: dict[str, dict[str, str]] = {
    "quick_cpu": {"run_mode": "quick", "xgb_device": "cpu",  "speed_mode": "quick", "device_mode": "cpu"},
    "quick_gpu": {"run_mode": "quick", "xgb_device": "cuda", "speed_mode": "quick", "device_mode": "gpu"},
    "full_cpu":  {"run_mode": "full",  "xgb_device": "cpu",  "speed_mode": "full",  "device_mode": "cpu"},
    "full_gpu":  {"run_mode": "full",  "xgb_device": "cuda", "speed_mode": "full",  "device_mode": "gpu"},
}

UNKNOWN_PROFILE: dict[str, str] = {
    "train_profile": "unknown",
    "speed_mode": "unknown",
    "device_mode": "unknown",
}


def infer_train_profile_from_legacy(
    run_mode: str, xgb_device: str
) -> tuple[str, str, str]:
    """Inverse of PROFILE_TO_CONFIG. Returns (train_profile, speed_mode, device_mode).

    Used by the trainer (when --train-profile is omitted) and by
    run_history.hydrate_legacy_run (when an old run.json or index.csv row
    lacks the new fields). Centralizing this helper guarantees CLI-side
    inference and read-side inference cannot drift.
    """
    rm = (run_mode or "").strip().lower()
    dev = (xgb_device or "").strip().lower()
    table = {
        ("quick", "cpu"):  ("quick_cpu", "quick", "cpu"),
        ("quick", "cuda"): ("quick_gpu", "quick", "gpu"),
        ("full",  "cpu"):  ("full_cpu",  "full",  "cpu"),
        ("full",  "cuda"): ("full_gpu",  "full",  "gpu"),
    }
    return table.get((rm, dev), ("unknown", "unknown", "unknown"))


def serialize_selected_models(
    models: Iterable[str] | str,
) -> str:
    """CSV-safe stable representation: lowercased, deduped, sorted, comma-joined.

    Lives in train_profiles.py so it is reachable from both run_history.py
    (when writing the index column) and the test modules without dragging
    in either heavy module.
    """
    if isinstance(models, str):
        parts = [m.strip() for m in models.split(",") if m.strip()]
    else:
        parts = [str(m).strip() for m in models if str(m).strip()]
    return ",".join(sorted({p.lower() for p in parts}))
```

The same table rendered as documentation:

| `train_profile` | `run_mode` | `xgb_device` | `speed_mode` | `device_mode` |
|---|---|---|---|---|
| `quick_cpu` | `quick` | `cpu`  | `quick` | `cpu` |
| `quick_gpu` | `quick` | `cuda` | `quick` | `gpu` |
| `full_cpu`  | `full`  | `cpu`  | `full`  | `cpu` |
| `full_gpu`  | `full`  | `cuda` | `full`  | `gpu` |
| `unknown`   | `smoke` or any other combination | any | `unknown` | `unknown` |

Satisfies R2.1-R2.4, R5.2, R5.4, R6.4.

---

## Data Models

### `Evaluation_Protocol`

`Evaluation_Protocol` captures the **evaluation axis** that, together with
`dataset_signature`, `split_protocol`, `train_profile`, and `best_model`,
defines whether two runs are strictly comparable (R7.1).

#### Python representation

A frozen dataclass in `src/utils/run_history.py`:

```python
from dataclasses import dataclass, asdict
from typing import Optional

@dataclass(frozen=True)
class EvaluationProtocol:
    cv_strategy: str          # e.g. "StratifiedGroupKFold" or "GroupKFold"
    n_folds: int              # e.g. 5 (or 2 for smoke)
    holdout_strategy: str     # e.g. "GroupShuffleSplit"
    holdout_test_size: float  # e.g. 0.2
    random_state: int         # e.g. 42
    group_column: Optional[str]  # e.g. "group_id" or "source_file"
```

A `dict` representation is also accepted by the canonicalizer below, so legacy
rows that only have a subset of fields are still hydrated.

#### Canonicalization

Two runs with the same evaluation parameters but different field-insertion
order must produce equal canonical strings, so the comparison engine can use
string equality (R7.1):

```python
import json

def canonical_evaluation_protocol(eval_cfg: dict | EvaluationProtocol) -> str:
    """Return a deterministic JSON string with sorted keys.

    Missing fields are filled with the literal string 'unknown' so that two
    legacy rows that lack the same field collide on the same canonical
    string (treated as equal-but-unknown -> contextual via R7.5).
    """
    if isinstance(eval_cfg, EvaluationProtocol):
        cfg = asdict(eval_cfg)
    else:
        cfg = dict(eval_cfg or {})
    fields = ("cv_strategy", "n_folds", "holdout_strategy",
              "holdout_test_size", "random_state", "group_column")
    canonical = {f: cfg.get(f, "unknown") for f in fields}
    return json.dumps(canonical, sort_keys=True, ensure_ascii=False)
```

#### Where it is computed in the trainer

In `src/models/train_model_advanced.py::main()`, immediately after
`build_holdout_split` and after `build_group_cv` returns the actual splitter
class name (`"StratifiedGroupKFold"` or `"GroupKFold"`):

```python
eval_protocol = EvaluationProtocol(
    cv_strategy=cv_name,                              # already computed
    n_folds=N_FOLDS,                                  # already in scope
    holdout_strategy="GroupShuffleSplit",             # current literal
    holdout_test_size=TEST_SIZE,                      # already in scope
    random_state=RANDOM_STATE,                        # already in scope
    group_column="group_id" if "group_id" in df.columns else "source_file",
)
```

The `EvaluationProtocol` dict and its canonical string are passed through:

- `create_run_context(... config={..., "evaluation_protocol": asdict(eval_protocol), ...})`
- `finalize_run_context(... metrics={..., "evaluation_protocol": canonical_evaluation_protocol(eval_protocol), ...})`

The canonical string is what gets mirrored to the index CSV column
`evaluation_protocol`. The structured dict stays in `run.json` under
`config.evaluation_protocol`. Satisfies R4.1, R4.2.

---

## Run history schema

### Updated `INDEX_COLUMNS`

The new column list **preserves the existing 18 columns and their order**, then
appends new columns. This is backward-compatible for any reader that selects
columns by name (R5.1, R12.2):

```python
INDEX_COLUMNS = [
    # --- existing columns, order preserved ---
    "run_id",
    "mode",
    "run_tier",
    "timestamp",
    "git_commit",
    "dataset_signature",
    "split_protocol",
    "best_model",
    "primary_metric",
    "primary_metric_value",
    "holdout_accuracy",
    "holdout_f1_macro",
    "runtime_seconds",
    "report_grade",
    "summary_path",
    "status",
    "warnings",
    "notes",
    # --- new columns appended below ---
    "train_profile",          # quick_cpu | quick_gpu | full_cpu | full_gpu | unknown
    "speed_mode",             # quick | full | unknown
    "device_mode",            # cpu | gpu | unknown
    "selected_models",        # comma-separated, e.g. "rf,svm,xgb"
    "xgb_device",             # cpu | cuda
    "cv_accuracy_mean",       # mirror of metrics.cv_accuracy_mean
    "cv_f1_macro_mean",       # mirror of metrics.cv_f1_macro_mean
    "cv_f1_macro_std",        # mirror of metrics.cv_f1_macro_std
    "evaluation_protocol",    # canonical JSON string
]
```

Satisfies R4.2, R5.1.

> Note: R4.1 also requires `holdout_accuracy`, `holdout_f1_macro`, and
> `runtime_seconds`; those already exist in the legacy index columns above
> (`holdout_accuracy`, `holdout_f1_macro`, `runtime_seconds`) and are reused
> as-is.

### `run.json` shape

Top-level keys vs the `metrics` sub-object:

```jsonc
{
  "run_id": "20260512T101530_quick_abc1234_advanced-training",
  "mode": "quick",
  "run_tier": "quick",
  "status": "completed",
  "started_at": "2026-05-12T10:15:30",
  "finished_at": "2026-05-12T10:18:02",
  "git_commit": "abc1234",
  "command": "python train_model_advanced.py --train-profile quick_cpu",
  "dataset_signature": "processed-durian-features-v3-all-columns:50dd2ce06137",
  "split_protocol": "group_kfold_5_holdout_0.2",

  // === NEW top-level fields ===
  "train_profile": "quick_cpu",
  "speed_mode": "quick",
  "device_mode": "cpu",
  "selected_models": ["rf", "svm", "xgb"],
  "xgb_device": "cpu",

  "config": {
    "selected_models": ["rf", "svm", "xgb"],
    "xgb_device": "cpu",
    "n_folds": 5,
    "random_state": 42,
    "test_size": 0.2,
    "smoke_test": false,
    "smoke_groups_per_label": 6,
    "evaluation_protocol": {
      "cv_strategy": "StratifiedGroupKFold",
      "n_folds": 5,
      "holdout_strategy": "GroupShuffleSplit",
      "holdout_test_size": 0.2,
      "random_state": 42,
      "group_column": "group_id"
    }
  },

  "metrics": {
    "best_model": "XGBoost + SMOTE",
    "primary_metric": "holdout_test_f1_macro",
    "cv_accuracy_mean": 92.10,
    "cv_f1_macro_mean": 91.50,
    "cv_f1_macro_std": 1.23,
    "holdout_test_accuracy": 90.00,
    "holdout_test_f1_macro": 89.40,
    "runtime_seconds": 152.31,
    // Mirrored convenience copy of the canonicalized evaluation protocol.
    // Keys are alphabetically sorted (matches sort_keys=True from
    // canonical_evaluation_protocol). train_profile is NOT mirrored here
    // because it is a top-level key, not a metric.
    "evaluation_protocol": "{\"cv_strategy\": \"StratifiedGroupKFold\", \"group_column\": \"group_id\", \"holdout_strategy\": \"GroupShuffleSplit\", \"holdout_test_size\": 0.2, \"n_folds\": 5, \"random_state\": 42}"
  },

  "artifacts": { /* unchanged */ },
  "warnings": [],
  "notes": "",
  "report_grade": false,
  "summary_path": "experiments/run_history/summaries/<run_id>-summary.md"
}
```

Selected_models serialization rule (R4.3):

- In `run.json`, `selected_models` is stored as `list[str]`
  (e.g. `["rf", "svm", "xgb"]`) under both top-level and `config`.
- In `index.csv`, the value is serialized via the helper imported from
  `src.utils.train_profiles`:

  ```python
  from src.utils.train_profiles import serialize_selected_models

  # Same definition as documented in the "Profile mapping table" section:
  # lowercased, deduped, sorted, comma-joined.
  ```

  Round-trip is straightforward: `value.split(",")` returns the original
  set ordered alphabetically. The sorting choice makes the column a stable
  comparison key (two runs with the same set of models always produce the same
  string, regardless of CLI ordering).

### Mirror invariant (R4.4)

Every metric field listed in R4.1 that also has a flat column in the index CSV
must satisfy `metrics[field] == row[field]`. This is enforced by a single
helper invoked from `append_run_index`:

```python
_MIRROR_FIELDS = (
    "cv_accuracy_mean",
    "cv_f1_macro_mean",
    "cv_f1_macro_std",
    "holdout_accuracy",       # sourced from metrics["holdout_test_accuracy"]
    "holdout_f1_macro",       # sourced from metrics["holdout_test_f1_macro"]
    "runtime_seconds",
)
_METRIC_KEY_REMAP = {
    "holdout_accuracy": "holdout_test_accuracy",
    "holdout_f1_macro": "holdout_test_f1_macro",
}

def _mirror_metrics_to_columns(metrics: dict, row: dict) -> dict:
    """Copy known metric keys into flat row columns. Empty if missing.

    Guarantees: for every key K in _MIRROR_FIELDS, after this call the row
    column row[K] equals str(metrics[remap.get(K, K)]) when the metric is
    present; otherwise row[K] == "".
    """
    for col in _MIRROR_FIELDS:
        metric_key = _METRIC_KEY_REMAP.get(col, col)
        value = metrics.get(metric_key)
        row[col] = "" if value is None else value
    return row
```

A second helper `_mirror_profile_to_columns(record, row)` does the same for
`train_profile`, `speed_mode`, `device_mode`, `selected_models`, `xgb_device`,
and `evaluation_protocol`, all of which are stored at the top level of
`record` (not under `metrics`).

The `append_run_index` function is updated to call both helpers immediately
before writing the row. A unit test in `test_run_history_profiles.py` asserts
that for every finalized run, the `metrics` sub-object and the flat columns
agree on every mirror field.

---

## Folder routing

### `resolve_run_dir`

```python
from pathlib import Path

def resolve_run_dir(
    run_history_root: Path,
    train_profile: str,
    run_mode: str,
    run_id: str,
) -> Path:
    """Decide where on disk to materialize a new run.

    Rules (in order):
      1. If train_profile is one of the four known values — supplied
         explicitly via `--train-profile` OR inferred per Requirement 13
         from `--run-mode` and `--xgb-device` — place the run at
         <root>/<train_profile>/<run_id>/                              (R6.1, R13.5)
      2. Else if run_mode == 'smoke', place the run at
         <root>/smoke/<run_id>/                                        (R6.4)
      3. Else (train_profile=='unknown' AND run_mode in {'quick','full'}),
         place the run at <root>/<run_mode>/<run_id>/
         (legacy fallback, preserves how legacy CLI invocations behaved
          before this feature; satisfies R6.2 and R3.1)

    The function never deletes or moves an existing directory; it only
    chooses a path. Creation is performed by the caller via mkdir(parents=True).
    """
    if train_profile in {"quick_cpu", "quick_gpu", "full_cpu", "full_gpu"}:
        return run_history_root / train_profile / run_id
    if run_mode == "smoke":
        return run_history_root / "smoke" / run_id
    if run_mode in {"quick", "full"}:
        return run_history_root / run_mode / run_id
    # Defensive default for genuinely malformed input. Use 'unknown/' rather
    # than failing, because trainer code must not crash on profile
    # ambiguity in the middle of a run.
    return run_history_root / "unknown" / run_id
```

**Justification for the legacy fallback over `unknown/`** (rule 3): R3.1
mandates that omitting `--train-profile` and passing `--run-mode=quick`
preserves the existing behaviour. The existing behaviour places the run under
`experiments/run_history/quick/`. Routing legacy quick/full invocations to
`unknown/` would change visible disk layout for users who never opt into the
new flag, which contradicts R3.1. The `unknown/` bucket is used only for
truly ambiguous combinations (e.g. a future caller passes
`run_mode='something_new'`) and is documented as a defensive fallback.

### Loader / discovery

`load_run_history` already reads from `experiments/run_history/index.csv`. The
extension is in `_hydrate_row_from_run_json`, which currently looks up
`run.json` at `<root>/<run_mode>/<run_id>/run.json`. The updated lookup tries
profile folders first, then falls back to legacy mode folders:

```python
def _candidate_run_json_paths(project_root: Path, row: dict) -> list[Path]:
    root = project_root / RUN_HISTORY_DIR
    run_id = row.get("run_id", "")
    train_profile = (row.get("train_profile") or "").strip().lower()
    run_mode = (row.get("mode") or "").strip().lower()
    candidates: list[Path] = []
    # Iteration order: profile folder first (new layout, R6.1),
    # then legacy mode folder (R6.3), then unknown bucket.
    if train_profile in {"quick_cpu", "quick_gpu", "full_cpu", "full_gpu"}:
        candidates.append(root / train_profile / run_id / "run.json")
    if run_mode in {"quick", "full", "smoke"}:
        candidates.append(root / run_mode / run_id / "run.json")
    candidates.append(root / "unknown" / run_id / "run.json")
    return candidates
```

De-duplication: rows are keyed by `run_id`. The candidate path list is
short-circuit-evaluated; the first existing `run.json` wins. If more than one
candidate exists (which can only happen if a user manually copies a run), a
warning is emitted and the profile-folder candidate is preferred. The loader
returns each `run_id` exactly once; this is enforced by the existing
`existing_rows = [row for row in ... if row.get("run_id") != record.get("run_id")]`
guard in `append_run_index`. Satisfies R6.3.

---

## Legacy run hydration

### `hydrate_legacy_run`

Single in-memory pass that fills in profile/speed/device fields from
`run_mode` + `xgb_device`. The actual `(run_mode, xgb_device) → profile`
table is **not redefined here**; instead this function delegates to
`infer_train_profile_from_legacy(...)` from `src.utils.train_profiles`,
so CLI-side inference (R3.1) and read-side inference (R5.2) cannot drift:

```python
from src.utils.train_profiles import infer_train_profile_from_legacy

def hydrate_legacy_run(record: dict) -> dict:
    """Fill missing profile fields in-memory. Never mutates disk (R12.2).

    Idempotent: if the record already carries train_profile, speed_mode,
    and device_mode, the function returns it unchanged.
    """
    out = dict(record)
    if all(out.get(k) for k in ("train_profile", "speed_mode", "device_mode")):
        return out
    run_mode = (out.get("mode") or out.get("run_mode") or "").strip().lower()
    cfg = out.get("config", {}) or {}
    xgb_device = (out.get("xgb_device") or cfg.get("xgb_device") or "").strip().lower()
    train_profile, speed_mode, device_mode = infer_train_profile_from_legacy(
        run_mode, xgb_device
    )
    # Helper returns ("unknown", "unknown", "unknown") for any unrecognized
    # combination, which satisfies R5.4.
    out.setdefault("train_profile", train_profile)
    out.setdefault("speed_mode", speed_mode)
    out.setdefault("device_mode", device_mode)
    return out
```

This function is called:

- In `_hydrate_row_from_run_json`, immediately after a candidate `run.json`
  is read. The hydrated dict is then used to backfill the index row in
  memory only.
- In `comparable_prior_runs` and `classify_comparison`, on every prior row
  before classification (so legacy rows are treated as `unknown` and force
  contextual classification per R7.5).

Disk mutation rule (R5.3, R12.2): `hydrate_legacy_run` never writes. It is
strictly a read-side adapter.

### Index CSV migration on next finalize (R5.5)

`append_run_index` is updated to be migration-safe:

```python
def append_run_index(project_root: Path, record: dict) -> None:
    index_path = project_root / RUN_HISTORY_DIR / "index.csv"
    index_path.parent.mkdir(parents=True, exist_ok=True)

    # 1. Read existing rows verbatim, preserving order. This is unchanged
    #    except that read_run_index() returns dicts whose keys are the OLD
    #    header set if the file is from before the migration.
    existing_rows = read_run_index(project_root)

    # 2. Hydrate each legacy row in-memory. Missing new columns become
    #    empty strings or the inferred unknown value (R5.2, R5.4).
    existing_rows = [hydrate_legacy_run(row) for row in existing_rows]

    # 3. Drop any row that matches the run_id we are about to append, so
    #    re-finalizing the same run replaces its row instead of duplicating
    #    (existing semantics, unchanged).
    existing_rows = [r for r in existing_rows if r.get("run_id") != record.get("run_id")]

    # 4. Build the new row from `record` using _mirror_metrics_to_columns
    #    and _mirror_profile_to_columns.
    new_row = _build_index_row(record)

    # 5. Append, then write the file using the NEW INDEX_COLUMNS as the
    #    fieldnames. csv.DictWriter with extrasaction='ignore' silently
    #    drops any unexpected keys; missing keys become empty strings.
    existing_rows.append(new_row)
    with index_path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=INDEX_COLUMNS, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(existing_rows)
```

Pseudocode for the migration step (steps 1-5 above) covers R5.5: the new file
contains the union of the old rows (preserving their order from disk) plus the
newly finalized row at the end. Existing column values are never reordered or
dropped; new columns appear with the inferred or empty value as required by
the column's mirror rule.

---

## Comparison engine

### `classify_comparison`

```python
from typing import Literal

ComparisonClass = Literal["strict", "contextual", "incomparable"]

# Sub-fields whose presence is required for an evaluation_protocol to count
# as "fully known" for strict-comparison purposes (R7.1).
_EVAL_PROTOCOL_FIELDS = (
    "cv_strategy",
    "n_folds",
    "holdout_strategy",
    "holdout_test_size",
    "random_state",
    "group_column",
)


def _is_blank(value) -> bool:
    """True for None, empty string, and whitespace-only strings."""
    if value is None:
        return True
    if isinstance(value, str) and value.strip() == "":
        return True
    return False


def _eval_protocol_is_fully_known(canonical: str) -> bool:
    """Return True iff `canonical` is a non-empty JSON object whose every
    sub-field in _EVAL_PROTOCOL_FIELDS is present and is not the literal
    string 'unknown'.

    The canonical string comes from `canonical_evaluation_protocol(...)`,
    which fills missing fields with the literal 'unknown' (see Data Models
    section). A row whose evaluation_protocol contains 'unknown' for ANY
    sub-field cannot be used in a strict comparison (R7.1).
    """
    if _is_blank(canonical):
        return False
    try:
        parsed = json.loads(canonical)
    except (TypeError, ValueError):
        return False
    if not isinstance(parsed, dict):
        return False
    for field in _EVAL_PROTOCOL_FIELDS:
        v = parsed.get(field, "unknown")
        if v == "unknown" or _is_blank(v):
            return False
    return True


def classify_comparison(a: dict, b: dict) -> ComparisonClass:
    """Decide whether two runs are strict-, contextual-, or incomparable.

    Hydrates both inputs via hydrate_legacy_run before comparison, so legacy
    rows that lack train_profile are treated as 'unknown' (R7.5).

    Strengthened rules (R7.1, R7.2, R7.5):
      - 'incomparable' when dataset_signature differs OR split_protocol
        differs.
      - 'strict' iff ALL of the following hold:
          * dataset_signature matches,
          * split_protocol matches,
          * train_profile matches AND is not 'unknown' on either side,
          * best_model matches AND is non-blank on both sides
            (empty string / None / whitespace-only count as blank),
          * canonical evaluation_protocol matches AND is fully known
            (no sub-field equals the literal 'unknown', and the string
            itself is non-empty).
      - 'contextual' otherwise (when dataset_signature and split_protocol
        match but any of the strict conditions above fails).
    """
    a = hydrate_legacy_run(a)
    b = hydrate_legacy_run(b)

    if a.get("dataset_signature") != b.get("dataset_signature"):
        return "incomparable"
    if str(a.get("split_protocol", "")).strip() != str(b.get("split_protocol", "")).strip():
        return "incomparable"

    # train_profile must match AND neither side is 'unknown' (R7.5).
    profile_a = a.get("train_profile")
    profile_b = b.get("train_profile")
    if profile_a != profile_b:
        return "contextual"
    if profile_a == "unknown" or profile_b == "unknown":
        return "contextual"

    # best_model must match AND be non-blank on both sides.
    best_a = a.get("best_model")
    best_b = b.get("best_model")
    if _is_blank(best_a) or _is_blank(best_b):
        return "contextual"
    if str(best_a).strip() != str(best_b).strip():
        return "contextual"

    # evaluation_protocol must match AND be fully known on both sides.
    eval_a = _canonical_eval_for(a)
    eval_b = _canonical_eval_for(b)
    if eval_a != eval_b:
        return "contextual"
    if not (_eval_protocol_is_fully_known(eval_a)
            and _eval_protocol_is_fully_known(eval_b)):
        return "contextual"

    return "strict"
```

`_canonical_eval_for(row)` resolves the evaluation-protocol string from
either the index column `evaluation_protocol` (preferred when present) or by
re-canonicalizing `record["config"]["evaluation_protocol"]` from `run.json`
when only the structured form is available.

The existing `compare_two_runs` helper is updated to set its
`same_comparable_group` field via `classify_comparison(...) == "strict"`,
which preserves the public dict shape but tightens the semantics so
cross-profile deltas are no longer flagged as comparable groups (R7.1, R7.2).

---

## Run summary Markdown template

`write_comparison_summary` is updated to produce the following template. Lines
in `{...}` are placeholders; `<empty: -->` reflects the explicit empty marker
required by R8.4.

```markdown
# Run Summary: {run_id}

## Scope

This summary is generated from structured run-history data. It avoids raw CSV
dumps and raw signal samples.

## Current Run

- run_id: `{run_id}`
- train_profile: `{train_profile}`         <!-- R8.1 -->
- speed_mode: `{speed_mode}`
- device_mode: `{device_mode}`
- selected_models: `{selected_models_csv}`
- xgb_device: `{xgb_device}`
- mode: `{mode}`
- run_tier: `{run_tier}`
- git_commit: `{git_commit}`
- dataset_signature: `{dataset_signature}`
- split_protocol: `{split_protocol}`
- best_model: `{best_model}`
- holdout_accuracy: `{holdout_accuracy}`
- holdout_f1_macro: `{holdout_f1_macro}`
- runtime_seconds: `{runtime_seconds}`
- report_grade: `{report_grade}`
- warnings: `{warnings_csv_or_dash}`        <!-- R8.4: '-' when empty -->
- notes: `{notes_or_dash}`                  <!-- R8.4: '-' when empty -->

## Comparison

{comparison_block}

## Report Guidance

{guidance_block}

## Next Steps

- Check per-class recall and confusion matrix before claiming improvement.
- Confirm the dataset signature, split protocol, train_profile, best_model,
  and evaluation_protocol match any prior run used for comparison.
- Repeat promising quick runs as full runs before using them in the report.
```

`{comparison_block}` is rendered by a small helper:

- If no `comparable_prior_runs` exist: `"No directly comparable prior run was found. Treat this run as a baseline candidate, not as a proven improvement."` (R8.3).
- If at least one `strict` comparison exists, render lines of the form:
  `"- [strict] Compared against \`{prior_run_id}\`, primary metric improved by \`{delta:+.4f}\`."`
- For every `contextual` comparison with no strict counterpart, render:
  `"- [contextual] Compared against \`{prior_run_id}\` (differs on: {axes}), delta \`{delta:+.4f}\`. Not a confirmed improvement."`
  where `axes` enumerates the differing axes among
  `{train_profile, best_model, evaluation_protocol}` (R7.4).
- If only contextual comparisons exist, prepend a top-level note:
  `"No strict comparison was possible against any prior run. The deltas below are contextual only."` (R7.4).

Satisfies R8.1, R8.2, R8.3, R8.4.

---

## Backward compatibility & non-destructive guarantees

| Path / artifact | Read | Write | Guarantee |
|---|---|---|---|
| `experiments/run_history/quick/` (legacy) | yes (R6.3) | append-only via `resolve_run_dir` rule 3 | never deletes, never renames (R6.2, R12.2) |
| `experiments/run_history/full/` (legacy)  | yes (R6.3) | append-only via `resolve_run_dir` rule 3 | never deletes, never renames (R6.2, R12.2) |
| `experiments/run_history/smoke/` (legacy) | yes (R6.3) | append-only via `resolve_run_dir` rule 2 | never deletes, never renames (R6.2, R12.2, R6.4) |
| `experiments/run_history/<train_profile>/` (new) | yes | created on demand | never overlaps legacy dirs (R6.1) |
| `experiments/run_history/index.csv` | yes | rewritten on every finalize | append-safe and reorder-safe (R5.5); existing rows are read first, hydrated in memory, retained verbatim, then re-written with new column header. Old columns keep their order (R5.1). |
| `experiments/run_history/summaries/*.md` | yes | new file per run; existing files are not touched | additive only |
| `data/`, `models/`, `reports/figures/` | not touched | not touched | R12.2 |

Index CSV migration is **append-safe** because step 5 of `append_run_index`
writes the same rows that were read in step 1 (with possible additional
columns from hydration), preserving on-disk row order. It is **reorder-safe**
because Python's list semantics preserve insertion order, and the new row is
appended at the end with `existing_rows.append(new_row)`.

---

## Error message catalog

All error strings emit on stderr via `argparse.ArgumentParser.error` (which
produces exit code 2). Verbatim text:

1. **Invalid `--train-profile` value** (R1.2). Emitted by argparse `choices`:
   ```
   error: argument --train-profile: invalid choice: '<value>' (choose from 'quick_cpu', 'quick_gpu', 'full_cpu', 'full_gpu')
   ```

2. **Profile vs `--run-mode` mismatch** (R3.2). Raised by `resolve_train_profile`:
   ```
   error: --train-profile=<profile> requires --run-mode=<expected>, got --run-mode=<actual>
   ```

3. **Profile vs `--xgb-device` mismatch** (R3.3). Raised by `resolve_train_profile`:
   ```
   error: --train-profile=<profile> requires --xgb-device=<expected>, got --xgb-device=<actual>
   ```

4. **Profile + `--run-mode=smoke`** (R3.5). Raised by `resolve_train_profile`:
   ```
   error: --run-mode=smoke is not a valid mode for any --train-profile (smoke runs must omit --train-profile)
   ```

The error helper signature, for reference:

```python
def _profile_argparse_error(parser: argparse.ArgumentParser, message: str) -> "NoReturn":
    parser.error(message)   # exits with code 2
```

When `resolve_train_profile` is called without a `parser`, the same message string is raised via `SystemExit(2)` for unit-test friendliness.

---

## Testing Strategy

This feature has a small, well-bounded surface area: CLI argument parsing,
a deterministic mapping table, an in-memory hydrator, an index-CSV
migration, and a comparison classifier. Every piece is a pure function of its
inputs.

PBT (property-based testing) **does not apply** here because the project's
dependency policy explicitly forbids new dependencies such as Hypothesis
(R12.1). Instead, the testing strategy is dual:

- **Unit tests with `pytest`** for the pure functions (resolver, mapping,
  hydrator, classifier, mirror invariant).
- **Filesystem fixtures with `tmp_path`** for the migration and folder
  routing tests (R9.5). All tests must run end-to-end without invoking real
  training, real CUDA, or real network access (R9.4).

Because PBT is omitted, the **Correctness Properties** section below states
the universal invariants that the unit tests assert as parameterized cases
covering each profile and each conflict scenario. Each invariant is still
phrased as a "for all" statement so it can be lifted to PBT later if the
dependency policy changes.

---

<!-- Correctness Properties section to be inserted here after prework analysis. -->


## Correctness Properties

*A property is a characteristic or behavior that should hold true across all
valid executions of a system — essentially, a formal statement about what the
system should do. Properties serve as the bridge between human-readable
specifications and machine-verifiable correctness guarantees.*

The properties below were derived from the prework analysis of every
acceptance criterion. After the redundancy-elimination pass, fifteen unique
properties remain. Each is universally quantified ("for all"), names the
requirements clauses it validates, and is implementable as a parameterized
unit test (per the testing strategy above; PBT is not adopted because the
project's dependency policy prohibits new test libraries — R12.1).

### Property 1: Train-profile round-trip

*For any* `train_profile` p in `{quick_cpu, quick_gpu, full_cpu, full_gpu}`,
calling `resolve_train_profile` with either `--train-profile=p` or with the
equivalent `--run-mode`/`--xgb-device` pair from `PROFILE_TO_CONFIG[p]` (and
no `--train-profile`) yields the same `ResolvedProfile` tuple
`(train_profile=p, run_mode, xgb_device, speed_mode, device_mode)` matching
the canonical mapping table.

**Validates: Requirements 1.1, 2.1, 2.2, 2.3, 2.4, 3.1, 5.2, 13.1, 13.2, 13.3, 13.4**

### Property 2: Profile vs `--run-mode` mismatch is rejected

*For any* `train_profile` p in the four allowed values and any explicit
`--run-mode` value r in `{quick, full}` such that
`r != PROFILE_TO_CONFIG[p].run_mode`, `resolve_train_profile` exits with a
non-zero status and the error message named in the catalog under
"Profile vs --run-mode mismatch".

**Validates: Requirements 3.2**

### Property 3: Profile vs `--xgb-device` mismatch is rejected

*For any* `train_profile` p in the four allowed values and any explicit
`--xgb-device` value d in `{cpu, cuda}` such that
`d != PROFILE_TO_CONFIG[p].xgb_device`, `resolve_train_profile` exits with a
non-zero status and the error message named in the catalog under
"Profile vs --xgb-device mismatch".

**Validates: Requirements 3.3**

### Property 4: Smoke + train-profile is rejected

*For any* `train_profile` p in the four allowed values, supplying
`--train-profile=p` together with `--run-mode=smoke` causes
`resolve_train_profile` to exit with a non-zero status and the error message
named in the catalog under "Profile + --run-mode=smoke".

**Validates: Requirements 3.5**

### Property 5: Legacy CLI parsing is preserved

*For any* `(run_mode, xgb_device)` pair in
`{smoke, quick, full} × {cpu, cuda}`, omitting `--train-profile` causes
`parse_args` to succeed and produce a namespace where
`args.train_profile is None`, `args.run_mode == run_mode`, and
`args.xgb_device == xgb_device`. Additionally, *for any* `train_profile` p,
explicitly supplying `--train-profile=p` together with the agreeing
`PROFILE_TO_CONFIG[p].run_mode` and/or `PROFILE_TO_CONFIG[p].xgb_device`
also succeeds.

**Validates: Requirements 1.3, 3.1, 3.4, 13.1, 13.2, 13.3, 13.4**

### Property 6: Selected-models round-trip

*For any* iterable `L` of model keys drawn from `{rf, svm, xgb}` (including
duplicates and mixed case),
`set(serialize_selected_models(L).split(","))` (after stripping empties)
equals `{m.lower() for m in L if m.strip()}`. Equivalently, for all valid
`L`, the serialized string is the alphabetically sorted, deduplicated,
lowercased comma-join of `L`, and round-tripping through CSV preserves the
same set.

**Validates: Requirements 4.3**

### Property 7: Mirror invariant between metrics, run.json, and index.csv

*For any* successful finalize call producing `record` with metrics `M`,
`record["metrics"]` equals `M`, every key required by R4.1 is present in
`record` (top-level or under `metrics`), and for every column K in
`_MIRROR_FIELDS`, the appended row in `index.csv` satisfies
`row[K] == "" if M.get(_METRIC_KEY_REMAP.get(K, K)) is None else
str(M[_METRIC_KEY_REMAP.get(K, K)])`. Profile fields likewise satisfy
`row[K] == record[K]` for K in
`{train_profile, speed_mode, device_mode, selected_models, xgb_device,
evaluation_protocol}`.

**Validates: Requirements 4.1, 4.2, 4.4**

### Property 8: Index columns are an extension of the legacy schema

*For any* implementation of `INDEX_COLUMNS`, the first 18 entries are exactly
the legacy column list in the same order, and every new column required by
R4.2 (`train_profile, speed_mode, device_mode, selected_models, xgb_device,
cv_accuracy_mean, cv_f1_macro_mean, cv_f1_macro_std, evaluation_protocol`)
appears in `INDEX_COLUMNS[18:]`.

**Validates: Requirements 5.1**

### Property 9: Legacy hydration is total and uses literal `unknown`

*For any* `(run_mode, xgb_device)` pair in the legacy combination space
including unrecognized values, `hydrate_legacy_run({"mode": run_mode,
"xgb_device": xgb_device, ...})` returns a dict whose `train_profile`,
`speed_mode`, and `device_mode` keys are all non-empty strings, equal to
the canonical mapping returned by `infer_train_profile_from_legacy(run_mode,
xgb_device)` from `src.utils.train_profiles` and equal to the literal string
`"unknown"` for any combination outside the four known profiles. The
function never raises and is idempotent: calling it twice yields the same
dict.

**Validates: Requirements 5.2, 5.3, 5.4**

### Property 10: Index migration preserves legacy rows in order

*For any* pre-existing `index.csv` written with the legacy 18-column header
and any sequence of legacy rows R = [r1, r2, ..., rn], one finalize call
produces an updated `index.csv` whose header equals the new `INDEX_COLUMNS`,
whose first n rows preserve the legacy values of R in the same order
(missing new columns hydrated to `unknown` or empty), and whose row n+1
is the newly finalized row.

**Validates: Requirements 5.5**

### Property 11: Known profiles route to profile-named subfolders

*For any* `train_profile` p in `{quick_cpu, quick_gpu, full_cpu, full_gpu}`
and any `run_id` r and any `run_mode` m,
`resolve_run_dir(root, p, m, r) == root / p / r`.

**Validates: Requirements 6.1, 13.5**

### Property 12: Loader unifies legacy and profile folders

*For any* on-disk run-history tree containing zero or more new-style
`<root>/<train_profile>/<run_id>/run.json` files and zero or more legacy
`<root>/<run_mode>/<run_id>/run.json` files (with disjoint `run_id`s),
`load_run_history(project_root)` returns a list whose `run_id` set equals
the union of run_ids on disk, and each `run_id` appears at most once.

**Validates: Requirements 6.3**

### Property 13: Comparison classification

*For any* pair of run records `(a, b)`,
`classify_comparison(a, b)` returns:

- `"incomparable"` iff `a.dataset_signature != b.dataset_signature` or
  `a.split_protocol != b.split_protocol`;
- `"strict"` iff **all** of the following hold:
  * `a.dataset_signature == b.dataset_signature`,
  * `a.split_protocol == b.split_protocol`,
  * `a.train_profile == b.train_profile` **and** neither equals `"unknown"`,
  * `a.best_model == b.best_model` **and** both are non-blank
    (`None`, empty string, and whitespace-only count as blank),
  * canonical `a.evaluation_protocol == b.evaluation_protocol` **and** the
    canonical string is **fully known** on both sides — non-empty and
    containing no `"unknown"` value for any of the sub-fields
    `cv_strategy`, `n_folds`, `holdout_strategy`, `holdout_test_size`,
    `random_state`, `group_column`;
- `"contextual"` in every other case where `dataset_signature` and
  `split_protocol` are equal — including when at least one of
  `a.train_profile`, `b.train_profile` equals `"unknown"`, when either
  `best_model` is blank, or when the canonical `evaluation_protocol` is
  missing, empty, or contains the literal `"unknown"` for any sub-field.

**Validates: Requirements 7.1, 7.2, 7.5**

### Property 14: Summary labelling and explicit empty markers

*For any* run summary emitted by the updated `write_comparison_summary`,

- every label in
  `{train_profile, speed_mode, device_mode, selected_models, xgb_device,
  dataset_signature, split_protocol, best_model, holdout_accuracy,
  holdout_f1_macro, runtime_seconds, report_grade, warnings, notes}` appears
  on its own line of the form `- <label>: ...` (R8.1);
- every comparison entry is prefixed with `[strict]` or `[contextual]`,
  every `[contextual]` entry contains the substring
  `"Not a confirmed improvement"`, and no `[strict]` entry contains the
  substring `"Not a confirmed improvement"` (R7.3, R8.2);
- when `record["warnings"]` is empty or `record["notes"]` is the empty
  string, the corresponding line ends with the literal token `-` rather
  than being omitted (R8.4);
- when `comparable_prior_runs(record, prior)` is empty, the summary
  contains the line
  `"No directly comparable prior run was found. Treat this run as a baseline candidate, not as a proven improvement."`
  and no comparison entries (R8.3).

**Validates: Requirements 7.3, 7.4, 8.1, 8.2, 8.3, 8.4**

### Property 15: Pre-existing legacy files are not mutated

*For any* finalize call F and any file path P inside
`experiments/run_history/{quick,full,smoke}/` that exists immediately
before F runs, the byte content of P immediately after F runs is identical
to the byte content immediately before. The file is neither deleted, moved,
truncated, nor rewritten.

**Validates: Requirements 6.2, 12.2**

---

## Error Handling

| Failure mode | Detection point | Behaviour |
|---|---|---|
| Invalid `--train-profile` | `argparse` `choices` validation in `parse_args` | argparse calls `parser.error`, prints message + usage on stderr, exits with code 2 (R1.2). |
| Profile vs `--run-mode` mismatch | `resolve_train_profile` after argparse succeeds | calls `parser.error(...)` with the catalog message when invoked with a parser (production path), which prints usage on stderr and exits with code 2; otherwise raises `SystemExit(2)` with the same catalog message (test path) (R3.2). |
| Profile vs `--xgb-device` mismatch | `resolve_train_profile` | calls `parser.error(...)` with the catalog message when invoked with a parser (production path), which prints usage on stderr and exits with code 2; otherwise raises `SystemExit(2)` with the same catalog message (test path) (R3.3). |
| Profile + `--run-mode=smoke` | `resolve_train_profile` | calls `parser.error(...)` with the catalog message when invoked with a parser (production path), which prints usage on stderr and exits with code 2; otherwise raises `SystemExit(2)` with the same catalog message (test path) (R3.5). |
| Legacy `index.csv` with old header | `read_run_index` returns dicts with a smaller key set; `hydrate_legacy_run` fills missing fields | non-fatal; rewrites with the new header on the next finalize (R5.3, R5.5). |
| Legacy `run.json` lacking new fields | `_hydrate_row_from_run_json` reads file, then `hydrate_legacy_run` patches missing keys in memory | non-fatal; on-disk file is left unchanged (R5.3, R12.2). |
| `run.json` missing entirely (orphan index row) | `_candidate_run_json_paths` returns no existing path | the row is returned as-is (with `unknown` profile fields after hydration); existing behaviour preserved. |
| Conflicting layouts (run_id present in both legacy and profile folders) | `_candidate_run_json_paths` short-circuits | profile folder wins; a `warnings.warn(...)` records the duplicate. No file is moved or deleted (R12.2). |
| Trainer crash before `finalize_run_context` | `create_run_context` already wrote `run.json` with `status="started"` | unchanged: the run dir remains on disk with status=started; no index row is appended. |

All error paths surface stderr messages from the catalog and never raise
unhandled exceptions to the user.

---

## Testing Strategy (concrete test plan)

All tests use `tmp_path`, no real CUDA, no real training, and no network
access. Total runtime under 60 seconds (R9.4, R9.5).

### `tests/test_train_profiles.py`

Imports:

```python
import sys
import pytest
from src.utils.train_profiles import (
    PROFILE_TO_CONFIG,
    KNOWN_TRAIN_PROFILES,
    UNKNOWN_PROFILE,
    ResolvedProfile,
    infer_train_profile_from_legacy,
)
from src.models.train_model_advanced import (
    parse_args,            # CLI-specific, lives in trainer
    resolve_train_profile, # CLI-specific, lives in trainer
)
```

Test functions:

| Test function | Asserts | Validates |
|---|---|---|
| `test_parse_accepts_each_profile[profile]` (parametrized over the four profiles) | `parse_args(['--train-profile', profile]).train_profile == profile`; `resolve_train_profile(args)` returns canonical tuple from `PROFILE_TO_CONFIG[profile]` | R1.1, Property 1 |
| `test_parse_rejects_invalid_profile` | `pytest.raises(SystemExit)` for `parse_args(['--train-profile', 'ultra_gpu'])`; captured stderr contains all four allowed values | R1.2 |
| `test_legacy_flags_still_work[run_mode,xgb_device]` (parametrized over 6 combos) | `parse_args(['--run-mode', run_mode, '--xgb-device', xgb_device]).train_profile is None`; `resolve_train_profile(args).train_profile` matches inverse mapping (or `"unknown"` for smoke) | R1.3, R3.1, R13.1, R13.2, R13.3, R13.4, Property 5 |
| `test_profile_runmode_mismatch[profile,bad_mode]` (parametrized over `{quick_cpu→full, quick_gpu→full, full_cpu→quick, full_gpu→quick}`) | `pytest.raises(SystemExit)`; stderr contains `--train-profile=<profile>` and `--run-mode=<expected>` | R3.2, Property 2 |
| `test_profile_xgbdevice_mismatch[profile,bad_device]` (parametrized over `{quick_cpu→cuda, quick_gpu→cpu, full_cpu→cuda, full_gpu→cpu}`) | `pytest.raises(SystemExit)`; stderr names both flags | R3.3, Property 3 |
| `test_profile_with_smoke_rejected[profile]` (parametrized over four profiles) | `pytest.raises(SystemExit)`; stderr contains `smoke is not a valid Run_Mode for any Train_Profile` | R3.5, Property 4 |
| `test_profile_with_agreeing_flags_accepted[profile]` (parametrized over four profiles, each with all three flags supplied with agreeing values) | `resolve_train_profile(args).train_profile == profile` | R3.4, Property 5 |
| `test_smoke_without_profile_yields_unknown` | omitting `--train-profile` and passing `--run-mode=smoke` produces `train_profile="unknown"`, `speed_mode="unknown"`, `device_mode="unknown"` | R6.4, R13.6, Property 1 (inverse case) |

### `tests/test_run_history_profiles.py`

Imports:

```python
import csv, json, shutil
from pathlib import Path
import pytest
from src.utils.train_profiles import (
    PROFILE_TO_CONFIG,
    KNOWN_TRAIN_PROFILES,
    UNKNOWN_PROFILE,
    infer_train_profile_from_legacy,
    serialize_selected_models,
)
from src.utils.run_history import (
    INDEX_COLUMNS,
    EvaluationProtocol,
    canonical_evaluation_protocol,
    classify_comparison,
    create_run_context,
    finalize_run_context,
    hydrate_legacy_run,
    load_run_history,
    resolve_run_dir,
)
```

Test functions:

| Test function | Asserts | Validates |
|---|---|---|
| `test_index_columns_extends_legacy` | `INDEX_COLUMNS[:18] == LEGACY_COLUMNS`; new columns from R4.2 are subset of `INDEX_COLUMNS[18:]` | R5.1, Property 8 |
| `test_serialize_selected_models_roundtrip[input,expected]` (parametrized over 5 representative inputs) | `serialize_selected_models(input) == expected`; `set(expected.split(",")) == {m.lower() for m in input}` | R4.3, Property 6 |
| `test_resolve_run_dir_known_profile[profile]` (parametrized over the four profiles) | `resolve_run_dir(root, profile, "any", "rid")` returns `root/profile/"rid"` | R6.1, Property 11 |
| `test_resolve_run_dir_smoke_fallback` | `resolve_run_dir(root, "unknown", "smoke", "rid")` returns `root/"smoke"/"rid"` | R6.4, Property 11 (negative branch) |
| `test_resolve_run_dir_legacy_fallback[mode]` (parametrized over `quick`, `full`) | `resolve_run_dir(root, "unknown", mode, "rid")` returns `root/mode/"rid"` | R3.1, R6.3 |
| `test_inferred_profile_routes_to_profile_folder[run_mode,xgb_device,expected_profile]` (parametrized over the four legacy-to-profile pairs: `(quick,cpu,quick_cpu)`, `(quick,cuda,quick_gpu)`, `(full,cpu,full_cpu)`, `(full,cuda,full_gpu)`) | when `args.train_profile is None`, `resolve_train_profile(args).train_profile == expected_profile`, then `resolve_run_dir(root, expected_profile, run_mode, "rid")` returns `root/expected_profile/"rid"` (i.e. legacy CLI invocations are routed into the matching Profile_Folder) | R13.5, R6.1, Property 11 |
| `test_hydrate_legacy_run_known[run_mode,xgb_device,expected_profile]` (parametrized over the four mappings) | `hydrate_legacy_run(record).train_profile == expected_profile`; `speed_mode`/`device_mode` match canonical mapping | R5.2, Property 9 |
| `test_hydrate_legacy_run_unknown` | `hydrate_legacy_run({"mode": "smoke", ...})` yields literal `"unknown"` for all three fields; no exception | R5.3, R5.4, Property 9 |
| `test_hydrate_legacy_run_idempotent` | calling twice returns equal dicts | Property 9 (idempotence) |
| `test_finalize_writes_run_json_with_required_fields` (uses tmp_path with fake `dataset_artifacts`) | `run.json` contains every required key from R4.1 (top-level or under `metrics`); `selected_models` is a list | R4.1, Property 7 |
| `test_finalize_appends_index_row_with_required_columns` | row keys equal `INDEX_COLUMNS`; `selected_models` column is the serialized comma-joined string | R4.2, Property 7 |
| `test_finalize_mirror_invariant[mirror_field]` (parametrized over `_MIRROR_FIELDS` and profile fields) | for each mirror field K, `metrics[remap.get(K,K)]` (or top-level for profile fields) equals `row[K]` | R4.4, Property 7 |
| `test_index_csv_migration_preserves_legacy_rows` (sets up tmp_path with a 2-row legacy CSV using only the 18 legacy columns) | after one finalize call, header equals `INDEX_COLUMNS`; first two rows preserve legacy values in original order; row 3 is the new run | R5.5, Property 10 |
| `test_loader_unifies_legacy_and_profile_folders` (sets up tmp_path with one legacy `quick/<run_id>/run.json` and one new `quick_cpu/<run_id>/run.json`) | `load_run_history(project_root)` returns both run_ids exactly once | R6.3, Property 12 |
| `test_finalize_does_not_touch_legacy_files` (pre-populates a legacy `quick/<rid>/run.json` with random bytes) | byte content of legacy file is unchanged after finalize | R6.2, R12.2, Property 15 |
| `test_classify_strict_when_all_axes_match` | `classify_comparison(a, a) == "strict"` for fully populated `a` (with a fully-known evaluation_protocol and a non-blank best_model) | R7.1, Property 13 |
| `test_classify_contextual_when_train_profile_differs` | two records differing only on `train_profile` (both known) → `"contextual"` | R7.2, R9.3, Property 13 |
| `test_classify_contextual_when_unknown_profile` | one record with `train_profile="unknown"` → `"contextual"` regardless of other axes (when dataset+split match) | R7.5, Property 13 |
| `test_classify_contextual_when_evaluation_protocol_contains_unknown` | otherwise-identical records whose canonical `evaluation_protocol` contains `"unknown"` for any sub-field (`cv_strategy`, `n_folds`, `holdout_strategy`, `holdout_test_size`, `random_state`, `group_column`) → `"contextual"` | R7.1, R7.5, Property 13 |
| `test_classify_contextual_when_best_model_empty` (parametrized over `""`, `None`, `"   "`) | otherwise-identical records whose `best_model` is blank on either side → `"contextual"` | R7.1, R7.5, Property 13 |
| `test_classify_incomparable_when_dataset_differs` | differing `dataset_signature` → `"incomparable"` | R7.1 (necessary condition), Property 13 |
| `test_canonical_evaluation_protocol_is_order_independent` | two `EvaluationProtocol` dicts with different field-insertion order produce equal canonical strings | implicit support for R7.1 |
| `test_summary_labels_strict_and_contextual_entries` | summary text contains `[strict]` for matching pair, `[contextual]` for differing pair, and the contextual line contains `"Not a confirmed improvement"` | R7.3, R8.2, Property 14 |
| `test_summary_no_comparable_prior` | summary with empty `prior_rows` contains the explicit "No directly comparable prior run" sentence and no `[strict]`/`[contextual]` lines | R7.4, R8.3, Property 14 |
| `test_summary_renders_dash_for_empty_warnings_and_notes` | summary lines `- warnings:` and `- notes:` end with the literal `-` when input is empty | R8.4, Property 14 |
| `test_summary_includes_required_field_labels` | every label from R8.1 appears as a `- <label>:` line | R8.1, Property 14 |

Total expected runtime: well under 60 seconds (no training, no GPU, all I/O
inside `tmp_path`).

---

## Out of scope / non-goals

The following items are explicitly **not** part of this feature, even though
adjacent ideas may be tempting:

1. **No new dependencies.** No MLflow, Weights & Biases, DVC, Prefect,
   Hypothesis, or similar. Only Python stdlib + pandas (R12.1).
2. **No automatic final-marking.** Nothing in this feature flips a model from
   "candidate" to "final"; that decision remains manual (R12.3).
3. **No long or full training runs.** Tests must not invoke real training
   (R12.4, R9.4); the only training-touching code path is the resolver and
   `finalize_run_context`, both exercised with synthetic metrics.
4. **No moves of raw data, models, or figures.** Files under `data/`,
   `models/`, `reports/figures/` are untouched (R12.2).
5. **No deletion or relocation of legacy run-history folders.**
   `experiments/run_history/{quick,full,smoke}/` continue to exist and are
   read-only from this feature's perspective (R6.2, R12.2).
6. **No backfill of historical runs into profile folders.** Legacy runs stay
   where they are and are surfaced through hydration only.
7. **No distributed-training profile (e.g. multi-GPU).** Out of scope for
   this iteration.
8. **No per-profile hyperparameter tuning.** The four profiles share the
   existing model definitions and hyperparameters; only run-mode and
   xgb-device differ.
9. **No CLI rename.** The existing flags `--run-mode` and `--xgb-device`
   remain. `--train-profile` is additive.
10. **No SQLite/DuckDB migration.** The run history stays as JSON + CSV
    (the existing module docstring already calls this out as a future
    option).

---

## Open questions / risks

1. **Sentinel for "explicit `--xgb-device`".** The current default of `cpu`
   makes it impossible to tell whether the user typed `--xgb-device cpu`
   or relied on the default. The design changes the argparse default to
   `None` and applies the `cpu` fallback inside `resolve_train_profile`. If
   downstream code reads `args.xgb_device` before the resolver runs, this
   subtly changes its observed default. Mitigation: the trainer assigns
   `args.xgb_device = resolved.xgb_device` immediately after resolution so
   any code path past that point sees the same value as before.
2. **`evaluation_protocol` canonicalization across legacy rows.**
   *Resolved* by the strengthened `classify_comparison` rule (see the
   Comparison engine section and Property 13). A comparison can only be
   labelled `strict` if the canonical `evaluation_protocol` is **fully
   known** on both sides — non-empty and containing no literal `"unknown"`
   for any sub-field (`cv_strategy`, `n_folds`, `holdout_strategy`,
   `holdout_test_size`, `random_state`, `group_column`). Legacy rows that
   lack the field, or that have any sub-field filled with the canonical
   `"unknown"` placeholder, therefore force `contextual`. The same rule
   forces `contextual` when either `best_model` is blank, which closes
   the remaining edge case where two manually edited legacy rows might
   otherwise have collided into a `strict` verdict.
3. **Selected-models sort order.** The design sorts model keys
   alphabetically before joining for the CSV column. This means the
   column value loses the user's CLI ordering. We considered preserving
   order, but the sort gives a stable comparison key so two runs with
   the same set always produce the same string. Left as sort-then-join
   pending review.
4. **Summary file overwrite.** `write_comparison_summary` already
   overwrites the per-run `<run_id>-summary.md` on each finalize call.
   The new template changes content but not the path, so re-finalizing
   a run replaces its summary. This matches existing behaviour and is
   not a regression, but worth flagging.
5. **`unknown/` defensive bucket.** The `resolve_run_dir` rule 4 creates
   `experiments/run_history/unknown/` only if a genuinely unrecognized
   `run_mode` is ever supplied. In practice this should never happen
   given the existing argparse `choices` on `--run-mode`. If it does, the
   directory is harmless and visible. We could instead raise; left as a
   quiet fallback to maintain "trainer must not crash on profile
   ambiguity in the middle of a run".
