"""Utilities for lightweight experiment run history.

The run history intentionally starts with JSON + CSV files so the project can be
inspected in GitHub and Excel. It can later be migrated to SQLite or DuckDB
without changing the information captured by each run.
"""

from __future__ import annotations

import csv
import hashlib
import json
import platform
import re
import subprocess
import sys
import warnings
from dataclasses import asdict, dataclass
from datetime import datetime
from pathlib import Path
from typing import Any, Optional

from src.utils.train_profiles import (
    infer_train_profile_from_legacy,
    serialize_selected_models,
)

RUN_HISTORY_DIR = Path("experiments/run_history")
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
RUN_MODES_ORDER = {"report": 0, "quick": 1, "full": 2, "report-grade": 3}

REPORT_GRADE_WARNING = "87.67% hiá»‡n táº¡i Ä‘áº¿n tá»« quick GPU runs, chÆ°a pháº£i report-grade"


@dataclass(frozen=True)
class EvaluationProtocol:
    """Captures the evaluation axis used for strict-comparison classification.

    Together with ``dataset_signature``, ``split_protocol``, ``train_profile``,
    and ``best_model`` this defines whether two runs are strictly comparable
    (see Requirement 7.1 / Property 13).
    """

    cv_strategy: str          # e.g. "StratifiedGroupKFold" or "GroupKFold"
    n_folds: int              # e.g. 5 (or 2 for smoke)
    holdout_strategy: str     # e.g. "GroupShuffleSplit"
    holdout_test_size: float  # e.g. 0.2
    random_state: int         # e.g. 42
    group_column: Optional[str]  # e.g. "group_id" or "source_file"


def build_evaluation_protocol(
    cv_strategy: str,
    n_folds: int,
    holdout_test_size: float,
    random_state: int,
    group_column: str,
    holdout_strategy: str = "GroupShuffleSplit",
) -> EvaluationProtocol:
    return EvaluationProtocol(
        cv_strategy=cv_strategy,
        n_folds=n_folds,
        holdout_strategy=holdout_strategy,
        holdout_test_size=holdout_test_size,
        random_state=random_state,
        group_column=group_column,
    )


def canonical_evaluation_protocol(eval_cfg: "EvaluationProtocol | dict | None") -> str:
    """Return a deterministic JSON string with sorted keys.

    Missing fields are filled with the literal string ``"unknown"`` so that two
    legacy rows that lack the same field collide on the same canonical string
    (treated as equal-but-unknown -> contextual via Requirement 7.5).

    Accepts either an :class:`EvaluationProtocol` instance or a ``dict``. The
    six fields, in iteration order for filling defaults, are: ``cv_strategy``,
    ``n_folds``, ``holdout_strategy``, ``holdout_test_size``, ``random_state``,
    ``group_column``.
    """
    if isinstance(eval_cfg, EvaluationProtocol):
        cfg = asdict(eval_cfg)
    else:
        cfg = dict(eval_cfg or {})
    fields = (
        "cv_strategy",
        "n_folds",
        "holdout_strategy",
        "holdout_test_size",
        "random_state",
        "group_column",
    )
    canonical = {f: cfg.get(f, "unknown") for f in fields}
    return json.dumps(canonical, sort_keys=True, ensure_ascii=False)


# --- Mirror invariant helpers (R4.4 / Property 7) -----------------------------
#
# Every metric field listed in R4.1 that also has a flat column in the index
# CSV must satisfy ``metrics[field] == row[field]``. ``_mirror_metrics_to_columns``
# enforces that for the metric columns; ``_mirror_profile_to_columns`` mirrors
# the top-level profile fields (which live on the record, not under metrics).

_MIRROR_FIELDS: tuple[str, ...] = (
    "cv_accuracy_mean",
    "cv_f1_macro_mean",
    "cv_f1_macro_std",
    "holdout_accuracy",       # sourced from metrics["holdout_test_accuracy"]
    "holdout_f1_macro",       # sourced from metrics["holdout_test_f1_macro"]
    "runtime_seconds",
)
"""Metric column names mirrored from ``record["metrics"]`` into the index row."""


_METRIC_KEY_REMAP: dict[str, str] = {
    "holdout_accuracy": "holdout_test_accuracy",
    "holdout_f1_macro": "holdout_test_f1_macro",
}
"""Column name -> source key inside ``record["metrics"]`` for renamed fields."""


_PROFILE_MIRROR_FIELDS: tuple[str, ...] = (
    "train_profile",
    "speed_mode",
    "device_mode",
    "selected_models",
    "xgb_device",
    "evaluation_protocol",
)
"""Top-level record fields mirrored into the index row by ``_mirror_profile_to_columns``."""


def _mirror_metrics_to_columns(metrics: dict, row: dict) -> dict:
    """Copy known metric keys into flat row columns.

    For every key ``K`` in :data:`_MIRROR_FIELDS`, sets
    ``row[K] = "" if metrics.get(remap.get(K, K)) is None else metrics[remap.get(K, K)]``.
    Mutates ``row`` in place and returns it for chaining.

    Implements Requirement 4.4 / Property 7: ``metrics`` and the flat
    columns in ``index.csv`` agree on every mirror field, with the
    empty string used for missing values so the CSV stays CSV-safe.
    """
    for col in _MIRROR_FIELDS:
        metric_key = _METRIC_KEY_REMAP.get(col, col)
        value = metrics.get(metric_key)
        row[col] = "" if value is None else value
    return row


def _mirror_profile_to_columns(record: dict, row: dict) -> dict:
    """Copy top-level profile fields from ``record`` into ``row``.

    Covers the six top-level fields ``train_profile``, ``speed_mode``,
    ``device_mode``, ``selected_models``, ``xgb_device``, and
    ``evaluation_protocol``. ``selected_models`` is serialized via
    :func:`serialize_selected_models` from
    :mod:`src.utils.train_profiles` so the column is a stable
    comparison key (lowercased, deduped, alphabetically sorted,
    comma-joined). Missing or ``None`` values become the empty string.

    Mutates ``row`` in place and returns it. Implements R4.1, R4.2,
    R4.3 / Property 7.
    """
    for col in _PROFILE_MIRROR_FIELDS:
        value = record.get(col)
        if col == "selected_models":
            if value is None:
                row[col] = ""
            elif isinstance(value, str):
                # serialize_selected_models accepts strings.
                row[col] = serialize_selected_models(value)
            else:
                # Iterable (list/tuple/set/...). Empty iterable -> "".
                try:
                    serialized = serialize_selected_models(value)
                except TypeError:
                    serialized = ""
                row[col] = serialized
            continue
        row[col] = "" if value is None else value
    return row


def hydrate_legacy_run(record: dict) -> dict:
    """Fill missing profile fields in-memory. Never mutates disk (R12.2).

    Read-side adapter that backfills ``train_profile``, ``speed_mode``,
    and ``device_mode`` on a run record (whether it came from a legacy
    ``run.json`` or a legacy ``index.csv`` row) by delegating to
    :func:`infer_train_profile_from_legacy` from
    :mod:`src.utils.train_profiles`. Centralizing the inference there
    guarantees CLI-side inference (R3.1, R13.1-R13.4) and read-side
    hydration (R5.2) cannot drift.

    Reads ``run_mode`` from ``record["mode"]`` or ``record["run_mode"]``
    and ``xgb_device`` from top-level ``record["xgb_device"]`` or from
    ``record["config"]["xgb_device"]``. Uses :meth:`dict.setdefault` so
    any value already present on the record is preserved (R5.3).

    For unrecognized combinations (including ``mode='smoke'`` per
    R13.6), the helper returns the literal ``"unknown"`` triple as
    required by R5.4.

    Idempotent: ``hydrate_legacy_run(hydrate_legacy_run(r)) ==
    hydrate_legacy_run(r)``. The function only mutates the returned
    in-memory copy; the on-disk file is never touched (R12.2).
    """
    out = dict(record)
    if all(str(out.get(k, "")).strip() for k in ("train_profile", "speed_mode", "device_mode")):
        return out
    run_mode = (out.get("mode") or out.get("run_mode") or "").strip().lower()
    cfg = out.get("config", {}) or {}
    xgb_device = (out.get("xgb_device") or cfg.get("xgb_device") or "").strip().lower()
    train_profile, speed_mode, device_mode = infer_train_profile_from_legacy(
        run_mode, xgb_device
    )
    # Helper returns ("unknown", "unknown", "unknown") for any unrecognized
    # combination, which satisfies R5.4.
    if not str(out.get("train_profile", "")).strip():
        out["train_profile"] = train_profile
    if not str(out.get("speed_mode", "")).strip():
        out["speed_mode"] = speed_mode
    if not str(out.get("device_mode", "")).strip():
        out["device_mode"] = device_mode
    return out


def resolve_run_dir(
    run_history_root: Path,
    train_profile: str,
    run_mode: str,
    run_id: str,
) -> Path:
    """Decide where on disk to materialize a new run.

    Pure function â€” never deletes or moves an existing directory; it only
    chooses a path. The caller is responsible for ``mkdir(parents=True)``
    (R12.2: no destructive disk operations).

    Rules (in order):

    1. If ``train_profile`` is one of the four known values â€” supplied
       explicitly via ``--train-profile`` OR inferred per Requirement 13
       from ``--run-mode`` and ``--xgb-device`` â€” place the run at
       ``<root>/<train_profile>/<run_id>/`` (R6.1, R13.5).
    2. Else if ``run_mode == 'smoke'``, place the run at
       ``<root>/smoke/<run_id>/`` (R6.4).
    3. Else if ``run_mode in {'quick','full'}``, place the run at
       ``<root>/<run_mode>/<run_id>/`` (legacy fallback for R3.1; preserves
       how legacy CLI invocations behaved before this feature).
    4. Defensive default for genuinely malformed input: place the run at
       ``<root>/unknown/<run_id>/`` rather than failing, because trainer
       code must not crash on profile ambiguity mid-run.

    Implements Property 11.
    """
    if train_profile in {"quick_cpu", "quick_gpu", "full_cpu", "full_gpu"}:
        return run_history_root / train_profile / run_id
    if run_mode == "smoke":
        return run_history_root / "smoke" / run_id
    if run_mode in {"quick", "full"}:
        return run_history_root / run_mode / run_id
    return run_history_root / "unknown" / run_id


@dataclass
class RunContext:
    project_root: Path
    run_id: str
    mode: str
    run_dir: Path
    record: dict[str, Any]


def utc_timestamp() -> str:
    return datetime.now().isoformat(timespec="seconds")


def safe_slug(value: str | None, fallback: str = "run") -> str:
    if not value:
        return fallback
    slug = re.sub(r"[^a-zA-Z0-9_-]+", "-", value.strip().lower()).strip("-")
    return slug or fallback


def repo_relative(project_root: Path, path: Path | str) -> str:
    path_obj = Path(path)
    if not path_obj.is_absolute():
        return path_obj.as_posix()
    try:
        return path_obj.relative_to(project_root).as_posix()
    except ValueError:
        return path_obj.as_posix()


def git_commit(project_root: Path) -> str:
    try:
        result = subprocess.run(
            ["git", "rev-parse", "--short", "HEAD"],
            cwd=project_root,
            check=True,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
        return result.stdout.strip()
    except (subprocess.CalledProcessError, FileNotFoundError):
        return "unknown"


def command_line() -> str:
    return " ".join([Path(sys.executable).name, *sys.argv])


def sha256_file(path: Path) -> str | None:
    if not path.exists() or not path.is_file():
        return None
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def artifact_reference(project_root: Path, path: Path, artifact_id: str | None = None) -> dict[str, Any]:
    rel = repo_relative(project_root, path)
    exists = path.exists()
    return {
        "artifact_id": artifact_id or safe_slug(rel.replace("/", "-"), "dataset"),
        "local_path": rel,
        "exists": exists,
        "size_bytes": path.stat().st_size if exists else None,
        "sha256": sha256_file(path) if exists else None,
    }


def json_default(value: Any) -> Any:
    try:
        import numpy as np
        import pandas as pd

        if isinstance(value, np.generic):
            return value.item()
        if isinstance(value, np.ndarray):
            return value.tolist()
        if isinstance(value, pd.DataFrame):
            return value.to_dict(orient="records")
        if isinstance(value, pd.Series):
            return value.to_dict()
    except Exception:
        pass
    if isinstance(value, Path):
        return value.as_posix()
    if isinstance(value, set):
        return sorted(value)
    raise TypeError(f"Object of type {type(value).__name__} is not JSON serializable")


def write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as handle:
        json.dump(payload, handle, ensure_ascii=False, indent=2, default=json_default)


def read_json(path: Path) -> dict[str, Any]:
    with path.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def write_key_value_csv(path: Path, values: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["metric", "value"])
        for key, value in values.items():
            if isinstance(value, (dict, list)):
                value = json.dumps(value, ensure_ascii=False, default=json_default)
            writer.writerow([key, value])


def write_matrix_csv(path: Path, matrix: list[list[int]] | Any, labels: list[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["actual\\predicted", *labels])
        for label, row in zip(labels, matrix):
            writer.writerow([label, *row])


def create_run_context(
    project_root: Path,
    mode: str,
    experiment_slug: str,
    config: dict[str, Any],
    dataset_artifacts: list[dict[str, Any]],
    notes: str | None = None,
    run_id: str | None = None,
    train_profile: str = "unknown",
    speed_mode: str = "unknown",
    device_mode: str = "unknown",
    selected_models: Any = "",
    xgb_device: str = "",
    evaluation_protocol: str = "",
) -> RunContext:
    project_root = project_root.resolve()
    mode = mode.lower()
    if mode not in {"smoke", "quick", "full"}:
        raise ValueError("Run mode must be 'smoke', 'quick', or 'full'.")

    started_at = utc_timestamp()
    commit = git_commit(project_root)
    slug = safe_slug(experiment_slug, "training")
    run_id = run_id or f"{started_at.replace(':', '').replace('-', '')}_{mode}_{commit}_{slug}"
    run_dir = resolve_run_dir(
        project_root / RUN_HISTORY_DIR,
        train_profile,
        mode,
        run_id,
    )
    run_dir.mkdir(parents=True, exist_ok=True)

    dataset_signature = ";".join(
        f"{item.get('artifact_id')}:{str(item.get('sha256') or 'unknown')[:12]}"
        for item in dataset_artifacts
    ) or "unknown"

    record: dict[str, Any] = {
        "run_id": run_id,
        "mode": mode,
        "run_tier": mode,
        "status": "started",
        "started_at": started_at,
        "finished_at": None,
        "git_commit": commit,
        "command": command_line(),
        "config": config,
        "dataset_artifacts": dataset_artifacts,
        "dataset_signature": dataset_signature,
        "split_protocol": config.get("split_protocol", ""),
        "environment": {
            "python": platform.python_version(),
            "platform": platform.platform(),
        },
        "metrics": {},
        "artifacts": {},
        "warnings": [],
        "missing_metadata_fields": [],
        "summary_path": None,
        "notes": notes or "",
        "train_profile": train_profile,
        "speed_mode": speed_mode,
        "device_mode": device_mode,
        "selected_models": selected_models,
        "xgb_device": xgb_device,
        "evaluation_protocol": evaluation_protocol,
    }
    write_json(run_dir / "run.json", record)
    if notes:
        (run_dir / "notes.md").write_text(notes + "\n", encoding="utf-8")
    return RunContext(project_root=project_root, run_id=run_id, mode=mode, run_dir=run_dir, record=record)


def read_run_index(project_root: Path) -> list[dict[str, str]]:
    index_path = project_root / RUN_HISTORY_DIR / "index.csv"
    if not index_path.exists():
        return []
    with index_path.open("r", newline="", encoding="utf-8-sig") as handle:
        return list(csv.DictReader(handle))


def _candidate_run_json_paths(project_root: Path, row: dict) -> list[Path]:
    """Return on-disk candidate `run.json` paths for `row`, in priority order.

    Iteration order (per design):
      1. New profile-folder layout: <root>/<train_profile>/<run_id>/run.json
         (R6.1) â€” only when train_profile is one of the four known values.
      2. Legacy mode-folder layout: <root>/<mode>/<run_id>/run.json
         (R6.3) â€” covers smoke / quick / full.
      3. Defensive bucket: <root>/unknown/<run_id>/run.json.
    """
    hydrated_row = hydrate_legacy_run(row)
    root = project_root / RUN_HISTORY_DIR
    run_id = hydrated_row.get("run_id", "") or ""
    train_profile = (hydrated_row.get("train_profile") or "").strip().lower()
    run_mode = (hydrated_row.get("mode") or hydrated_row.get("run_mode") or "").strip().lower()
    candidates: list[Path] = []
    # Iteration order: profile folder first (new layout, R6.1),
    # then legacy mode folder (R6.3), then unknown bucket.
    if train_profile in {"quick_cpu", "quick_gpu", "full_cpu", "full_gpu"}:
        candidates.append(root / train_profile / run_id / "run.json")
    if run_mode in {"quick", "full", "smoke"}:
        candidates.append(root / run_mode / run_id / "run.json")
    candidates.append(root / "unknown" / run_id / "run.json")
    return candidates


def _hydrate_row_from_run_json(project_root: Path, row: dict[str, str]) -> dict[str, str]:
    """Fill missing fields in a CSV row by reading the corresponding run.json.

    Old versions of index.csv may lack columns such as ``run_tier``,
    ``split_protocol``, ``runtime_seconds``, ``summary_path``, and
    ``primary_metric_value``.  When a value is empty or absent in the row
    we attempt to recover it from the authoritative ``run.json`` stored
    alongside each experiment run.

    Path discovery uses :func:`_candidate_run_json_paths`, which prefers
    the new profile-folder layout (R6.1) and falls back to the legacy
    mode folder (R6.3). When ``run.json`` exists in BOTH the profile
    folder and the legacy mode folder for the same ``run_id``, a
    one-shot :func:`warnings.warn` is emitted and the profile-folder
    copy wins; no file is moved or deleted (R12.2).
    """
    hydrate_fields = ("runtime_seconds", "run_tier", "split_protocol",
                      "summary_path", "primary_metric_value", "xgb_device")
    # Quick check: if all fields already present and non-empty, skip I/O.
    if all(row.get(f, "").strip() for f in hydrate_fields):
        return row

    run_id = row.get("run_id", "")
    if not run_id:
        return row

    candidates = _candidate_run_json_paths(project_root, row)
    existing = [p for p in candidates if p.exists()]
    if not existing:
        return row

    if len(existing) > 1:
        warnings.warn(
            f"run_history: run_id={run_id!r} has run.json in multiple "
            f"layouts ({', '.join(p.as_posix() for p in existing)}); "
            "using the first candidate in priority order. No files are moved "
            "or deleted (R12.2).",
            stacklevel=2,
        )

    run_json_path = existing[0]

    try:
        record = read_json(run_json_path)
    except Exception:  # noqa: BLE001
        return row

    metrics = record.get("metrics", {})

    # --- run_tier ---
    if not row.get("run_tier", "").strip():
        row["run_tier"] = str(
            record.get("run_tier")
            or record.get("mode")
            or row.get("mode", "")
        )

    # --- split_protocol ---
    if not row.get("split_protocol", "").strip():
        sp = record.get("split_protocol") or record.get("config", {}).get("split_protocol", "")
        row["split_protocol"] = str(sp)

    # --- runtime_seconds ---
    if not row.get("runtime_seconds", "").strip():
        rt = metrics.get("runtime_seconds")
        if rt is not None:
            row["runtime_seconds"] = str(rt)

    # --- summary_path ---
    if not row.get("summary_path", "").strip():
        sp = record.get("summary_path", "")
        if sp:
            row["summary_path"] = str(sp)

    # --- primary_metric_value ---
    if not row.get("primary_metric_value", "").strip():
        pm = row.get("primary_metric") or metrics.get("primary_metric", "holdout_f1_macro")
        pmv = metrics.get(pm)
        if pmv is not None:
            row["primary_metric_value"] = str(pmv)

    # --- xgb_device ---
    # Surface xgb_device from the run.json (top-level or config) so that
    # downstream `hydrate_legacy_run(row)` can infer the profile triple
    # for legacy index.csv rows that pre-date the new column.
    if not row.get("xgb_device", "").strip():
        dev = record.get("xgb_device") or record.get("config", {}).get("xgb_device", "")
        if dev:
            row["xgb_device"] = str(dev)

    return row


def load_run_history(
    project_root: Path,
    *,
    limit: int | None = 50,
    mode: str | None = None,
    report_grade: bool | None = None,
) -> list[dict[str, str]]:
    rows = read_run_index(project_root)
    # Hydrate missing fields from per-run run.json files.
    rows = [hydrate_legacy_run(_hydrate_row_from_run_json(project_root, row)) for row in rows]
    if mode:
        mode = mode.strip().lower()
        rows = [row for row in rows if row.get("mode", "").strip().lower() == mode]
    if report_grade is not None:
        wanted = "true" if report_grade else "false"
        rows = [row for row in rows if str(row.get("report_grade", "")).strip().lower() == wanted]
    rows.sort(
        key=lambda row: (
            row.get("timestamp", ""),
            RUN_MODES_ORDER.get(row.get("mode", "").strip().lower(), -1),
        ),
        reverse=True,
    )
    if limit is not None:
        rows = rows[: max(limit, 0)]
    return rows


def _build_index_row(record: dict[str, Any]) -> dict[str, Any]:
    """Build a single ``index.csv`` row from a finalized run ``record``.

    Encapsulates the row-assembly logic referenced by the design's
    "Index CSV migration on next finalize (R5.5)" pseudocode. The helper:

    1. Defensively passes ``record`` through :func:`hydrate_legacy_run`
       so callers may supply records that lack the new profile fields
       (``train_profile``, ``speed_mode``, ``device_mode``); known legacy
       combinations are inferred and unknown ones become the literal
       ``"unknown"`` triple (R5.2 / R5.4). The on-disk ``run.json`` is
       never touched (R12.2).
    2. Populates the legacy 18 columns from top-level record keys and
       from ``record["metrics"]``.
    3. Calls :func:`_mirror_metrics_to_columns` to fill the metric
       mirror columns (``cv_accuracy_mean``, ``cv_f1_macro_mean``,
       ``cv_f1_macro_std``, ``holdout_accuracy``, ``holdout_f1_macro``,
       ``runtime_seconds``) â€” also re-fills the legacy holdout/runtime
       columns via ``_METRIC_KEY_REMAP``, which matches the design.
    4. Calls :func:`_mirror_profile_to_columns` to fill
       ``train_profile``, ``speed_mode``, ``device_mode``,
       ``selected_models``, ``xgb_device``, and ``evaluation_protocol``.

    Implements Requirements R4.2, R4.3, R4.4 / Property 7.
    """
    record = hydrate_legacy_run(record)
    metrics = record.get("metrics", {})
    primary_metric = metrics.get("primary_metric", "holdout_f1_macro")
    row: dict[str, Any] = {
        "run_id": record.get("run_id", ""),
        "mode": record.get("mode", ""),
        "run_tier": record.get("run_tier", record.get("mode", "")),
        "timestamp": record.get("finished_at") or record.get("started_at", ""),
        "git_commit": record.get("git_commit", ""),
        "dataset_signature": record.get("dataset_signature", ""),
        "split_protocol": record.get("split_protocol", ""),
        "best_model": metrics.get("best_model", ""),
        "primary_metric": primary_metric,
        "primary_metric_value": metrics.get(primary_metric, ""),
        "holdout_accuracy": metrics.get("holdout_test_accuracy", ""),
        "holdout_f1_macro": metrics.get("holdout_test_f1_macro", ""),
        "runtime_seconds": metrics.get("runtime_seconds", ""),
        "report_grade": str(record.get("report_grade", False)),
        "summary_path": record.get("summary_path") or "",
        "status": record.get("status", ""),
        "warnings": " | ".join(record.get("warnings", [])),
        "notes": record.get("notes", ""),
    }
    _mirror_metrics_to_columns(metrics, row)
    _mirror_profile_to_columns(record, row)
    return row


def append_run_index(project_root: Path, record: dict[str, Any]) -> None:
    """Append ``record`` to ``index.csv`` in a migration-safe way.

    Implements the pseudocode from the design's
    "Index CSV migration on next finalize (R5.5)" section:

    1. Read existing rows verbatim with :func:`read_run_index` so legacy
       header sets are preserved.
    2. Hydrate each existing row in-memory by passing it through
       :func:`_hydrate_row_from_run_json` (recovers fields from per-run
       ``run.json``, R6.2 / R6.3) and then through
       :func:`hydrate_legacy_run` (fills missing profile fields using
       the inverse mapping, R5.2 / R5.4). Existing on-disk row order is
       preserved.
    3. Drop any prior row whose ``run_id`` matches the new record's
       ``run_id`` so re-finalizing the same run replaces its row
       (existing semantics).
    4. Build the new row via :func:`_build_index_row`, which mirrors
       the metric and profile fields onto flat columns (R4.4 /
       Property 7).
    5. Append the new row to the end and rewrite the file using the new
       :data:`INDEX_COLUMNS` as fieldnames. ``extrasaction="ignore"``
       silently drops unexpected keys, and ``DictWriter`` fills missing
       keys with empty strings â€” so legacy rows that lack the new
       columns end up with empty / hydrated values without losing data
       (R5.5, Property 15).

    Never deletes legacy run-history files (R6.2 / R12.2). Only the
    ``index.csv`` itself is rewritten.

    Validates Properties 7, 10, 15.
    """
    index_path = project_root / RUN_HISTORY_DIR / "index.csv"
    index_path.parent.mkdir(parents=True, exist_ok=True)

    # Steps 1 + 2: read + hydrate each existing row (order preserved).
    existing_rows = [
        hydrate_legacy_run(_hydrate_row_from_run_json(project_root, row))
        for row in read_run_index(project_root)
    ]
    # Step 3: drop any prior row that matches the new run_id.
    existing_rows = [
        row for row in existing_rows if row.get("run_id") != record.get("run_id")
    ]

    # Step 4: build the new row.
    new_row = _build_index_row(record)

    # Step 5: append + rewrite using the new INDEX_COLUMNS schema.
    existing_rows.append(new_row)
    with index_path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(
            handle, fieldnames=INDEX_COLUMNS, extrasaction="ignore"
        )
        writer.writeheader()
        writer.writerows(existing_rows)


def _float_or_none(value: Any) -> float | None:
    try:
        if value in (None, ""):
            return None
        return float(value)
    except (TypeError, ValueError):
        return None


def _is_same_protocol(row: dict[str, str], record: dict[str, Any]) -> bool:
    protocol = str(record.get("config", {}).get("split_protocol", "")).strip()
    row_protocol = str(row.get("split_protocol", "")).strip()
    if protocol and row_protocol and protocol != row_protocol:
        return False
    return True


def _row_value(row: dict[str, str], key: str) -> float | None:
    return _float_or_none(row.get(key))


def comparable_prior_runs(record: dict[str, Any], prior_rows: list[dict[str, str]]) -> list[dict[str, str]]:
    target_mode = record.get("mode")
    target_tier = record.get("run_tier", target_mode)
    target_dataset = record.get("dataset_signature")
    target_protocol = str(record.get("split_protocol") or record.get("config", {}).get("split_protocol", "")).strip()
    target_model = str(record.get("metrics", {}).get("best_model", "")).strip()
    current_row = _build_index_row(record)
    return [
        row for row in prior_rows
        if row.get("run_id") != record.get("run_id")
        and row.get("dataset_signature") == target_dataset
        and row.get("status") == "completed"
        and classify_comparison(row, current_row) != "incomparable"
    ]

def _evaluation_protocol_known(value: str) -> bool:
    if not str(value or "").strip():
        return False
    try:
        parsed = json.loads(value)
    except (TypeError, json.JSONDecodeError):
        return False
    required = (
        "cv_strategy",
        "n_folds",
        "holdout_strategy",
        "holdout_test_size",
        "random_state",
        "group_column",
    )
    return all(str(parsed.get(field, "")).strip() not in {"", "unknown"} for field in required)

def classify_comparison(a: dict[str, Any], b: dict[str, Any]) -> str:
    if a.get("dataset_signature") != b.get("dataset_signature"):
        return "incomparable"
    if str(a.get("split_protocol", "")).strip() != str(b.get("split_protocol", "")).strip():
        return "incomparable"

    train_profile_a = str(a.get("train_profile", "")).strip()
    train_profile_b = str(b.get("train_profile", "")).strip()
    best_model_a = str(a.get("best_model", "")).strip()
    best_model_b = str(b.get("best_model", "")).strip()
    eval_a = str(a.get("evaluation_protocol", "")).strip()
    eval_b = str(b.get("evaluation_protocol", "")).strip()

    if all(
        [
            train_profile_a == train_profile_b,
            train_profile_a != "unknown",
            best_model_a == best_model_b,
            bool(best_model_a),
            bool(best_model_b),
            eval_a == eval_b,
            _evaluation_protocol_known(eval_a),
            _evaluation_protocol_known(eval_b),
        ]
    ):
        return "strict"
    return "contextual"


def compare_two_runs(
    first: dict[str, str],
    second: dict[str, str],
) -> dict[str, Any]:
    primary_first = _row_value(first, "primary_metric_value")
    primary_second = _row_value(second, "primary_metric_value")
    runtime_first = _row_value(first, "runtime_seconds")
    runtime_second = _row_value(second, "runtime_seconds")
    return {
        "first": first,
        "second": second,
        "same_dataset": first.get("dataset_signature") == second.get("dataset_signature"),
        "same_mode": first.get("mode") == second.get("mode"),
        "same_tier": first.get("run_tier") == second.get("run_tier"),
        "same_model": first.get("best_model") == second.get("best_model"),
        "same_protocol": str(first.get("split_protocol", "")).strip() == str(second.get("split_protocol", "")).strip(),
        "metric_first": primary_first,
        "metric_second": primary_second,
        "metric_delta": (primary_second - primary_first) if None not in (primary_first, primary_second) else None,
        "runtime_first": runtime_first,
        "runtime_second": runtime_second,
        "runtime_delta": (runtime_second - runtime_first) if None not in (runtime_first, runtime_second) else None,
        "second_faster": runtime_first is not None and runtime_second is not None and runtime_second < runtime_first,
        "first_report_grade": str(first.get("report_grade", "")).lower() == "true",
        "second_report_grade": str(second.get("report_grade", "")).lower() == "true",
        "comparison_class": classify_comparison(first, second),
        "same_comparable_group": classify_comparison(first, second) == "strict",
    }


def _format_run_line(row: dict[str, str]) -> str:
    return (
        f"`{row.get('run_id', 'unknown')}` | mode `{row.get('mode', '-')}` | tier `{row.get('run_tier', '-')}` | "
        f"metric `{row.get('primary_metric_value', '-')}` | runtime `{row.get('runtime_seconds', '-')}`s | "
        f"model `{row.get('best_model', '-')}` | report-grade `{row.get('report_grade', '-')}`"
    )

def _display(value: Any) -> str:
    if value is None:
        return "-"
    if isinstance(value, list):
        return " | ".join(str(item) for item in value) if value else "-"
    text = str(value).strip()
    return text if text else "-"


def write_comparison_summary(
    project_root: Path,
    record: dict[str, Any],
    prior_rows: list[dict[str, str]],
) -> Path:
    summaries_dir = project_root / RUN_HISTORY_DIR / "summaries"
    summaries_dir.mkdir(parents=True, exist_ok=True)
    summary_path = summaries_dir / f"{record['run_id']}-summary.md"
    metrics = record.get("metrics", {})
    primary_metric = metrics.get("primary_metric", "holdout_f1_macro")
    primary_value = _float_or_none(metrics.get(primary_metric))
    comparable = comparable_prior_runs(record, prior_rows)

    run_tier = record.get("run_tier", record.get("mode", "unknown"))
    warnings_list = list(record.get("warnings", []))
    current_row = _build_index_row(record)
    strict_rows = [row for row in comparable if classify_comparison(row, current_row) == "strict"]
    contextual_rows = [row for row in comparable if classify_comparison(row, current_row) == "contextual"]
    lines = [
        f"# Run Summary: {record['run_id']}",
        "",
        "## Scope",
        "",
        "This summary is generated from structured run-history data. It avoids raw CSV dumps and raw signal samples.",
        "",
        "## Current Run",
        "",
        f"- Run ID: `{record.get('run_id')}`",
        f"- Train profile: `{_display(record.get('train_profile'))}`",
        f"- Speed mode: `{_display(record.get('speed_mode'))}`",
        f"- Device mode: `{_display(record.get('device_mode'))}`",
        f"- Selected models: `{_display(serialize_selected_models(record.get('selected_models', '')) )}`",
        f"- XGBoost device: `{_display(record.get('xgb_device'))}`",
        f"- Mode: `{_display(record.get('mode'))}`",
        f"- Run tier: `{_display(run_tier)}`",
        f"- Git commit: `{_display(record.get('git_commit'))}`",
        f"- Dataset signature: `{_display(record.get('dataset_signature'))}`",
        f"- Split protocol: `{_display(record.get('split_protocol'))}`",
        f"- Best model: `{_display(metrics.get('best_model'))}`",
        f"- Holdout accuracy: `{_display(metrics.get('holdout_test_accuracy'))}`",
        f"- Holdout macro F1: `{_display(metrics.get('holdout_test_f1_macro'))}`",
        f"- Runtime seconds: `{_display(metrics.get('runtime_seconds'))}`",
        f"- Report-grade: `{record.get('report_grade', False)}`",
        f"- Warnings: `{_display(warnings_list)}`",
        f"- Notes: `{_display(record.get('notes'))}`",
    ]
    lines.extend([
        "",
        "## Comparison",
        "",
    ])

    if not comparable:
        lines.extend([
            "No directly comparable prior run was found. Treat this run as a baseline candidate, not as a proven improvement.",
        ])
    else:
        if not strict_rows and contextual_rows:
            lines.append("No strict comparison was possible against any prior run. The deltas below are contextual only.")
        for comparison_class, rows_for_class in (("strict", strict_rows), ("contextual", contextual_rows)):
            for row in rows_for_class:
                prior_value = _float_or_none(row.get("primary_metric_value"))
                delta = (primary_value - prior_value) if None not in (primary_value, prior_value) else None
                delta_text = f"{delta:.4f}" if delta is not None else "unknown"
                suffix = " Not a confirmed improvement." if comparison_class == "contextual" else ""
                lines.append(
                    f"- [{comparison_class}] Compared with `{row.get('run_id')}`: primary metric delta `{delta_text}`.{suffix}"
                )

    lines.extend([
        "",
        "## Report Guidance",
        "",
    ])
    if record.get("report_grade"):
        lines.append(
            "This run is report-grade because it is a full run with complete audit metadata, dataset checksums, split protocol, and evaluation artifacts recorded."
        )
    else:
        lines.append(
            "This run is not report-grade. Use it for exploration or demo purposes unless the missing metadata is resolved."
        )
    lines.extend([
        "",
        f"Warning for reporting: {REPORT_GRADE_WARNING}.",
        "Pipeline note: the pipeline has guardrails chá»‘ng leakage in the code path, but that does not imply zero risk.",
        "",
        "## Next Steps",
        "",
        "- Check per-class recall and confusion matrix before claiming improvement.",
        "- Confirm the dataset signature, split protocol, and best model match any prior run used for comparison.",
        "- Repeat promising quick runs as full runs before using them in the report."
    ])

    summary_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return summary_path


def finalize_run_context(
    context: RunContext,
    metrics: dict[str, Any],
    artifacts: dict[str, str],
    warnings: list[str] | None = None,
    status: str = "completed",
    report_grade: bool | None = None,
) -> dict[str, Any]:
    prior_rows = read_run_index(context.project_root)
    record = context.record
    record["status"] = status
    record["finished_at"] = utc_timestamp()
    record["metrics"] = metrics
    record["artifacts"] = artifacts
    record["warnings"] = warnings or []
    has_checksums = all(item.get("sha256") for item in record.get("dataset_artifacts", []))
    record["report_grade"] = bool(report_grade) if report_grade is not None else bool(record.get("mode") == "full" and has_checksums and not record["warnings"])

    write_key_value_csv(context.run_dir / "metrics_summary.csv", metrics)
    summary_path = write_comparison_summary(context.project_root, record, prior_rows)
    record["summary_path"] = repo_relative(context.project_root, summary_path)
    write_json(context.run_dir / "run.json", record)
    append_run_index(context.project_root, record)
    return record

