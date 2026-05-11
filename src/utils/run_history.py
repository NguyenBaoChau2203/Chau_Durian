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
    "best_model",
    "primary_metric",
    "primary_metric_value",
    "holdout_accuracy",
    "holdout_f1_macro",
    "report_grade",
    "summary_path",
    "status",
    "warnings",
    "notes",
]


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
    with index_path.open("r", newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def append_run_index(project_root: Path, record: dict[str, Any]) -> None:
    index_path = project_root / RUN_HISTORY_DIR / "index.csv"
    index_path.parent.mkdir(parents=True, exist_ok=True)
    existing_rows = read_run_index(project_root)
    existing_rows = [row for row in existing_rows if row.get("run_id") != record.get("run_id")]

    metrics = record.get("metrics", {})
    row = {
        "run_id": record.get("run_id", ""),
        "mode": record.get("mode", ""),
        "run_tier": record.get("run_tier", record.get("mode", "")),
        "timestamp": record.get("finished_at") or record.get("started_at", ""),
        "git_commit": record.get("git_commit", ""),
        "dataset_signature": record.get("dataset_signature", ""),
        "best_model": metrics.get("best_model", ""),
        "primary_metric": metrics.get("primary_metric", "holdout_f1_macro"),
        "primary_metric_value": metrics.get(metrics.get("primary_metric", "holdout_f1_macro"), ""),
        "holdout_accuracy": metrics.get("holdout_test_accuracy", ""),
        "holdout_f1_macro": metrics.get("holdout_test_f1_macro", ""),
        "report_grade": str(record.get("report_grade", False)),
        "summary_path": record.get("summary_path") or "",
        "status": record.get("status", ""),
        "warnings": " | ".join(record.get("warnings", [])),
        "notes": record.get("notes", ""),
    }
    existing_rows.append(row)
    with index_path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=INDEX_COLUMNS)
        writer.writeheader()
        writer.writerows(existing_rows)


def comparable_prior_runs(record: dict[str, Any], prior_rows: list[dict[str, str]]) -> list[dict[str, str]]:
    return [
        row for row in prior_rows
        if row.get("run_id") != record.get("run_id")
        and row.get("mode") == record.get("mode")
        and row.get("dataset_signature") == record.get("dataset_signature")
        and row.get("status") == "completed"
    ]


def _float_or_none(value: Any) -> float | None:
    try:
        if value in (None, ""):
            return None
        return float(value)
    except (TypeError, ValueError):
        return None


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

    run_tier = record.get('run_tier', record.get('mode', 'unknown'))
    lines = [
        f"# Run Summary: {record['run_id']}",
        "",
        "## Scope",
        "",
        "This summary uses structured metrics and metadata only. It does not include raw CSV rows or raw signal samples.",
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
        "",
        "## Comparison",
        "",
    ]

    if not comparable:
        lines.extend([
            "No directly comparable prior run was found with the same mode and dataset signature.",
            "Treat this run as a new baseline candidate rather than a proven improvement.",
        ])
    else:
        prior = comparable[-1]
        prior_value = _float_or_none(prior.get("primary_metric_value"))
        if primary_value is not None and prior_value is not None:
            delta = primary_value - prior_value
            direction = "improved" if delta > 0 else "regressed" if delta < 0 else "matched"
            lines.extend([
                f"Compared against `{prior.get('run_id')}`, the primary metric {direction} by `{delta:.4f}` percentage points.",
                f"Previous primary value: `{prior_value}`.",
            ])
            if prior.get("best_model") and prior.get("best_model") != metrics.get("best_model"):
                lines.append(
                    "Comparability note: the best model differs from the prior run, "
                    "so treat this as a model/protocol comparison rather than a same-model rerun."
                )
        else:
            lines.append(f"Comparable prior run found: `{prior.get('run_id')}`, but a numeric primary metric delta could not be computed.")

    lines.extend([
        "",
        "## Report Guidance",
        "",
    ])
    if record.get("report_grade"):
        lines.append(
            "This run is report-grade because it is a full run with complete audit metadata, dataset checksums, and evaluation artifacts recorded."
        )
    else:
        lines.append(
            "This run is not report-grade. Use it for exploration, smoke testing, or quick review unless the missing metadata is resolved."
        )

    lines.extend([
        "",
        "## Next Steps",
        "",
        "- Check per-class recall and confusion matrix before claiming improvement.",
        "- Confirm the dataset checksum and evaluation protocol match any prior run used for comparison.",
        "- If this is a promising quick run, repeat it as a full run before using it in the report.",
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
