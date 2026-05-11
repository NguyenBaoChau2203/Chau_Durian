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
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Any

RUN_HISTORY_DIR = Path("experiments/run_history")
INDEX_COLUMNS = [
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
]
RUN_MODES_ORDER = {"report": 0, "quick": 1, "full": 2, "report-grade": 3}

REPORT_GRADE_WARNING = "87.67% hiện tại đến từ quick GPU runs, chưa phải report-grade"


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
) -> RunContext:
    project_root = project_root.resolve()
    mode = mode.lower()
    if mode not in {"smoke", "quick", "full"}:
        raise ValueError("Run mode must be 'smoke', 'quick', or 'full'.")

    started_at = utc_timestamp()
    commit = git_commit(project_root)
    slug = safe_slug(experiment_slug, "training")
    run_id = run_id or f"{started_at.replace(':', '').replace('-', '')}_{mode}_{commit}_{slug}"
    run_dir = project_root / RUN_HISTORY_DIR / mode / run_id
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


def _hydrate_row_from_run_json(project_root: Path, row: dict[str, str]) -> dict[str, str]:
    """Fill missing fields in a CSV row by reading the corresponding run.json.

    Old versions of index.csv may lack columns such as ``run_tier``,
    ``split_protocol``, ``runtime_seconds``, ``summary_path``, and
    ``primary_metric_value``.  When a value is empty or absent in the row
    we attempt to recover it from the authoritative ``run.json`` stored
    alongside each experiment run.
    """
    hydrate_fields = ("runtime_seconds", "run_tier", "split_protocol",
                      "summary_path", "primary_metric_value")
    # Quick check: if all fields already present and non-empty, skip I/O.
    if all(row.get(f, "").strip() for f in hydrate_fields):
        return row

    run_id = row.get("run_id", "")
    run_mode = row.get("mode", "").strip().lower()
    if not run_id or not run_mode:
        return row

    run_json_path = project_root / RUN_HISTORY_DIR / run_mode / run_id / "run.json"
    if not run_json_path.exists():
        return row

    try:
        record = read_json(run_json_path)
    except Exception:  # noqa: BLE001
        return row

    metrics = record.get("metrics", {})

    # --- run_tier ---
    if not row.get("run_tier", "").strip():
        row["run_tier"] = str(record.get("run_tier") or record.get("mode") or run_mode)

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
    rows = [_hydrate_row_from_run_json(project_root, row) for row in rows]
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


def append_run_index(project_root: Path, record: dict[str, Any]) -> None:
    index_path = project_root / RUN_HISTORY_DIR / "index.csv"
    index_path.parent.mkdir(parents=True, exist_ok=True)
    existing_rows = [
        _hydrate_row_from_run_json(project_root, row)
        for row in read_run_index(project_root)
    ]
    existing_rows = [row for row in existing_rows if row.get("run_id") != record.get("run_id")]

    metrics = record.get("metrics", {})
    primary_metric = metrics.get("primary_metric", "holdout_f1_macro")
    row = {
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
        "report_grade": str(record.get("report_grade", False)),
        "summary_path": record.get("summary_path") or "",
        "status": record.get("status", ""),
        "warnings": " | ".join(record.get("warnings", [])),
        "notes": record.get("notes", ""),
    }
    runtime = metrics.get("runtime_seconds")
    if runtime is not None:
        row["runtime_seconds"] = runtime
    existing_rows.append(row)
    with index_path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=INDEX_COLUMNS, extrasaction="ignore")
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
    return [
        row for row in prior_rows
        if row.get("run_id") != record.get("run_id")
        and row.get("dataset_signature") == target_dataset
        and row.get("status") == "completed"
        and row.get("mode") == target_mode
        and row.get("run_tier") == target_tier
        and (
            not target_model
            or not str(row.get("best_model", "")).strip()
            or str(row.get("best_model", "")).strip() == target_model
        )
        and (
            not target_protocol
            or not str(row.get("split_protocol", "")).strip()
            or str(row.get("split_protocol", "")).strip() == target_protocol
        )
    ]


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
        "same_comparable_group": all([
            first.get("dataset_signature") == second.get("dataset_signature"),
            first.get("mode") == second.get("mode"),
            first.get("run_tier") == second.get("run_tier"),
            first.get("best_model") == second.get("best_model"),
            str(first.get("split_protocol", "")).strip() == str(second.get("split_protocol", "")).strip(),
        ]),
    }


def _format_run_line(row: dict[str, str]) -> str:
    return (
        f"`{row.get('run_id', 'unknown')}` | mode `{row.get('mode', '-')}` | tier `{row.get('run_tier', '-')}` | "
        f"metric `{row.get('primary_metric_value', '-')}` | runtime `{row.get('runtime_seconds', '-')}`s | "
        f"model `{row.get('best_model', '-')}` | report-grade `{row.get('report_grade', '-')}`"
    )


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
    warnings = list(record.get("warnings", []))
    lines = [
        f"# Run Summary: {record['run_id']}",
        "",
        "## Scope",
        "",
        "This summary is generated from structured run-history data. It avoids raw CSV dumps and raw signal samples.",
        "",
        "## Current Run",
        "",
        f"- Mode: `{record.get('mode')}`",
        f"- Run tier: `{run_tier}`",
        f"- Git commit: `{record.get('git_commit')}`",
        f"- Dataset signature: `{record.get('dataset_signature')}`",
        f"- Best model: `{metrics.get('best_model', 'unknown')}`",
        f"- Primary metric: `{primary_metric}` = `{metrics.get(primary_metric, 'unknown')}`",
        f"- Holdout accuracy: `{metrics.get('holdout_test_accuracy', 'unknown')}`",
        f"- Holdout macro F1: `{metrics.get('holdout_test_f1_macro', 'unknown')}`",
        f"- Runtime seconds: `{metrics.get('runtime_seconds', 'unknown')}`",
        f"- Report-grade: `{record.get('report_grade', False)}`",
    ]
    if warnings:
        lines.append(f"- Warnings: {' | '.join(warnings)}")
    lines.extend([
        "",
        "## Comparison",
        "",
    ])

    if not comparable:
        lines.extend([
            "No directly comparable prior run was found with the same dataset signature and protocol.",
            "Treat this run as a baseline candidate, not as a proven improvement.",
        ])
    else:
        best_match = comparable[-1]
        best_match_value = _float_or_none(best_match.get("primary_metric_value"))
        if primary_value is not None and best_match_value is not None:
            delta = primary_value - best_match_value
            direction = "improved" if delta > 0 else "regressed" if delta < 0 else "matched"
            lines.extend([
                f"Compared against `{best_match.get('run_id')}`, the primary metric {direction} by `{delta:.4f}` points.",
                f"Previous primary value: `{best_match_value}`.",
            ])
        else:
            lines.append(
                f"Comparable prior run found: `{best_match.get('run_id')}`, but a numeric metric delta could not be computed."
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
        "Pipeline note: the pipeline has guardrails chống leakage in the code path, but that does not imply zero risk.",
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

