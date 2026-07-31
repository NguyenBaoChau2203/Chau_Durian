"""Export detailed Markdown reports from experiment run history.

The exporter uses structured run-history metadata only. It intentionally avoids
raw CSV dumps and raw signal samples so the reports stay small enough for Git,
slides, and AI review prompts.
"""

from __future__ import annotations

import argparse
from datetime import datetime
import json
from pathlib import Path
import sys
from typing import Any

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from src.utils.run_history import compare_two_runs, load_run_history  # noqa: E402

DEFAULT_OUTPUT = PROJECT_ROOT / "reports" / "run_history_report.md"
DEFAULT_REPORTS_ROOT = PROJECT_ROOT / "reports" / "run_history"


def _bool_arg(value: str) -> bool:
    normalized = value.strip().lower()
    if normalized in {"1", "true", "yes", "y"}:
        return True
    if normalized in {"0", "false", "no", "n"}:
        return False
    raise argparse.ArgumentTypeError("Expected true/false.")


def _cell(value: Any) -> str:
    text = "" if value is None else str(value)
    text = text.replace("|", "\\|").replace("\n", " ").strip()
    return text or "-"


def _as_float(value: Any) -> float | None:
    if value in (None, ""):
        return None
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def _format_number(value: Any, *, suffix: str = "") -> str:
    number = _as_float(value)
    if number is None:
        return _cell(value)
    return f"{number:.2f}{suffix}"


def _format_duration(value: Any) -> str:
    seconds = _as_float(value)
    if seconds is None:
        return _cell(value)
    sign = "-" if seconds < 0 else ""
    absolute = abs(seconds)
    rounded = int(round(absolute))
    minutes, rem = divmod(rounded, 60)
    if minutes:
        return f"{sign}{absolute:.2f}s ({sign}{minutes}m {rem:02d}s)"
    return f"{sign}{absolute:.2f}s"


def _format_bytes(value: Any) -> str:
    size = _as_float(value)
    if size is None:
        return _cell(value)
    return f"{size / 1024 / 1024:.2f} MB"


def _short_signature(value: Any) -> str:
    text = _cell(value)
    if len(text) <= 72:
        return text
    return f"{text[:69]}..."


def _list_text(value: Any) -> str:
    if isinstance(value, list):
        return ", ".join(str(item) for item in value) or "-"
    return _cell(value)


def _safe_mode(value: Any) -> str:
    mode = _cell(value).strip().lower()
    return mode if mode in {"smoke", "quick", "full"} else "unknown"


def _run_json_path(row: dict[str, str]) -> Path:
    return PROJECT_ROOT / "experiments" / "run_history" / _safe_mode(row.get("mode")) / row.get("run_id", "") / "run.json"


def _load_record(row: dict[str, str]) -> dict[str, Any]:
    path = _run_json_path(row)
    if not path.exists():
        return {}
    try:
        return json.loads(path.read_text(encoding="utf-8-sig"))
    except (OSError, json.JSONDecodeError):
        return {}


def _relative(path: Path) -> str:
    try:
        return path.relative_to(PROJECT_ROOT).as_posix()
    except ValueError:
        return path.as_posix()


def _per_run_report_path(reports_root: Path, row: dict[str, str]) -> Path:
    return reports_root / _safe_mode(row.get("mode")) / f"{row.get('run_id', 'unknown-run')}.md"


def _mode_index_path(reports_root: Path, mode: str) -> Path:
    return reports_root / _safe_mode(mode) / "index.md"


def _mode_latest_path(reports_root: Path, mode: str) -> Path:
    return reports_root / _safe_mode(mode) / "latest.md"


def _metric(record: dict[str, Any], row: dict[str, str], key: str, fallback_key: str | None = None) -> Any:
    metrics = record.get("metrics", {})
    if key in metrics:
        return metrics[key]
    if fallback_key and row.get(fallback_key) not in (None, ""):
        return row.get(fallback_key)
    return row.get(key, "-")


def _warning_list(value: Any) -> list[str]:
    if isinstance(value, list):
        return [str(item) for item in value if str(item).strip()]
    if isinstance(value, str) and value.strip():
        return [part.strip() for part in value.split("|") if part.strip()]
    return []


def _completed_rows(rows: list[dict[str, str]]) -> list[dict[str, str]]:
    return [row for row in rows if row.get("status") == "completed"]


def _same_mode_rows(rows: list[dict[str, str]], mode: str) -> list[dict[str, str]]:
    wanted = _safe_mode(mode)
    return [row for row in rows if _safe_mode(row.get("mode")) == wanted]


def _latest_same_mode_pair(rows: list[dict[str, str]], mode: str | None = None) -> tuple[dict[str, str], dict[str, str]] | None:
    completed = _completed_rows(rows)
    if not completed:
        return None
    target_mode = _safe_mode(mode or completed[0].get("mode"))
    same_mode = _same_mode_rows(completed, target_mode)
    if len(same_mode) < 2:
        return None
    return same_mode[1], same_mode[0]


def _prior_same_mode(rows: list[dict[str, str]], row: dict[str, str]) -> dict[str, str] | None:
    same_mode = _same_mode_rows(_completed_rows(rows), row.get("mode", ""))
    run_id = row.get("run_id")
    for index, item in enumerate(same_mode):
        if item.get("run_id") == run_id and index + 1 < len(same_mode):
            return same_mode[index + 1]
    return None


def _run_line(row: dict[str, str], record: dict[str, Any], reports_root: Path) -> str:
    metrics = record.get("metrics", {})
    timestamp = record.get("finished_at") or row.get("timestamp")
    runtime = metrics.get("runtime_seconds", row.get("runtime_seconds"))
    run_report = _relative(_per_run_report_path(reports_root, row))
    return (
        f"| `{_cell(row.get('run_id'))}` | {_cell(timestamp)} | {_cell(row.get('mode'))} | "
        f"`{_cell(row.get('git_commit'))}` | {_cell(row.get('best_model'))} | "
        f"{_format_number(row.get('primary_metric_value'))} | "
        f"{_format_number(row.get('holdout_f1_macro'))} | {_format_duration(runtime)} | "
        f"{_cell(row.get('report_grade'))} | `{_short_signature(row.get('dataset_signature'))}` | "
        f"`{run_report}` |"
    )


def _metric_rows(record: dict[str, Any], row: dict[str, str]) -> list[str]:
    metrics = record.get("metrics", {})
    primary_metric = metrics.get("primary_metric", row.get("primary_metric", "-"))
    definitions = [
        ("Primary metric", primary_metric, metrics.get(primary_metric, row.get("primary_metric_value")),
         "Main score used to rank this run."),
        ("CV accuracy mean", "cv_accuracy_mean", metrics.get("cv_accuracy_mean"),
         "Average accuracy across cross-validation folds."),
        ("CV F1-macro mean", "cv_f1_macro_mean", metrics.get("cv_f1_macro_mean"),
         "Average macro F1 across cross-validation folds."),
        ("CV predict accuracy", "cv_predict_accuracy", metrics.get("cv_predict_accuracy"),
         "Out-of-fold prediction accuracy used for audit."),
        ("CV predict F1-macro", "cv_predict_f1_macro", metrics.get("cv_predict_f1_macro"),
         "Out-of-fold macro F1 used for audit."),
        ("Holdout accuracy", "holdout_test_accuracy", _metric(record, row, "holdout_test_accuracy", "holdout_accuracy"),
         "Accuracy on the held-out group split."),
        ("Holdout F1-macro", "holdout_test_f1_macro", _metric(record, row, "holdout_test_f1_macro", "holdout_f1_macro"),
         "Balanced F1 across classes on the held-out group split."),
        ("Runtime", "runtime_seconds", metrics.get("runtime_seconds", row.get("runtime_seconds")),
         "Wall-clock training time recorded for this run."),
    ]
    lines = ["| Item | Field | Value | Meaning |", "|---|---|---:|---|"]
    for label, field, value, meaning in definitions:
        formatted = _format_duration(value) if field == "runtime_seconds" else _format_number(value)
        lines.append(f"| {label} | `{field}` | {formatted} | {meaning} |")
    return lines


def _run_detail_lines(row: dict[str, str], record: dict[str, Any], *, title: str = "Run Detail") -> list[str]:
    metrics = record.get("metrics", {})
    config = record.get("config", {})
    environment = record.get("environment", {})
    artifacts = record.get("artifacts", {})
    dataset_artifacts = record.get("dataset_artifacts", [])
    warnings = _warning_list(record.get("warnings", row.get("warnings")))
    missing = record.get("missing_metadata_fields", []) or []
    started_at = record.get("started_at", "-")
    finished_at = record.get("finished_at") or row.get("timestamp", "-")
    runtime = metrics.get("runtime_seconds", row.get("runtime_seconds"))
    report_grade = str(record.get("report_grade", row.get("report_grade", ""))).lower() == "true"

    lines = [
        f"## {title}",
        "",
        "### Identity",
        "",
        f"- Run ID: `{row.get('run_id', '-')}`",
        f"- Mode / tier: `{row.get('mode', '-')}` / `{row.get('run_tier', row.get('mode', '-'))}`",
        f"- Status: `{row.get('status', '-')}`",
        f"- Report-grade: `{'True' if report_grade else 'False'}`",
        f"- Git commit: `{row.get('git_commit', '-')}`",
        f"- Notes: {_cell(record.get('notes', row.get('notes', '-')))}",
        "",
        "### Timing",
        "",
        f"- Started at: `{started_at}`",
        f"- Finished at: `{finished_at}`",
        f"- Runtime: `{_format_duration(runtime)}`",
        "",
        "### Training Setup",
        "",
        f"- Best model: `{metrics.get('best_model', row.get('best_model', '-'))}`",
        f"- Selected models: `{_list_text(config.get('selected_models'))}`",
        f"- XGBoost device: `{config.get('xgb_device', '-')}`",
        f"- CV folds: `{config.get('n_folds', '-')}`",
        f"- Random state: `{config.get('random_state', '-')}`",
        f"- Holdout test size: `{config.get('test_size', '-')}`",
        f"- Smoke test: `{config.get('smoke_test', '-')}`",
        f"- Python: `{environment.get('python', '-')}`",
        f"- Platform: `{environment.get('platform', '-')}`",
        "",
        "### Metrics",
        "",
        *_metric_rows(record, row),
        "",
        "### Data Volume",
        "",
        "| Item | Value |",
        "|---|---:|",
        f"| Total samples | {_cell(metrics.get('n_samples_total'))} |",
        f"| Train samples | {_cell(metrics.get('n_samples_train'))} |",
        f"| Test samples | {_cell(metrics.get('n_samples_test'))} |",
        f"| Total groups | {_cell(metrics.get('n_groups_total'))} |",
        f"| Train groups | {_cell(metrics.get('n_groups_train'))} |",
        f"| Test groups | {_cell(metrics.get('n_groups_test'))} |",
        "",
        "### Dataset Provenance",
        "",
        f"- Dataset signature: `{row.get('dataset_signature', '-')}`",
        "",
        "| Artifact | Local path | Size | SHA256 |",
        "|---|---|---:|---|",
    ]
    if dataset_artifacts:
        for artifact in dataset_artifacts:
            lines.append(
                f"| `{_cell(artifact.get('artifact_id'))}` | `{_cell(artifact.get('local_path'))}` | "
                f"{_format_bytes(artifact.get('size_bytes'))} | `{_cell(artifact.get('sha256'))}` |"
            )
    else:
        lines.append("| - | - | - | - |")

    lines.extend([
        "",
        "### Command",
        "",
        "```powershell",
        _cell(record.get("command", "-")),
        "```",
        "",
        "### Output Artifacts",
        "",
        "| Artifact | Path |",
        "|---|---|",
    ])
    if artifacts:
        for name, path in artifacts.items():
            lines.append(f"| `{_cell(name)}` | `{_cell(path)}` |")
    else:
        lines.append("| - | - |")

    lines.extend(["", "### Warnings And Audit Notes", ""])
    if warnings:
        lines.extend(f"- `{warning}`" for warning in warnings)
    else:
        lines.append("- No run warnings were recorded.")
    if missing:
        lines.append(f"- Missing metadata fields: `{', '.join(str(item) for item in missing)}`")
    else:
        lines.append("- No missing metadata fields were recorded.")
    if not report_grade:
        lines.append("- This run is not report-grade, so use it for demo/exploration unless a full report-grade run is available.")
    return lines


def _comparison_lines(prior: dict[str, str], current: dict[str, str]) -> list[str]:
    comparison = compare_two_runs(prior, current)
    metric_delta = comparison.get("metric_delta")
    runtime_delta = comparison.get("runtime_delta")
    lines = [
        f"- Prior run: `{prior.get('run_id', '-')}`",
        f"- Current run: `{current.get('run_id', '-')}`",
        f"- Same comparable group: `{comparison.get('same_comparable_group')}`",
        f"- Metric delta: `{_format_number(metric_delta) if metric_delta is not None else 'unknown'}` percentage points",
        f"- Runtime delta: `{_format_duration(runtime_delta) if runtime_delta is not None else 'unknown'}`",
    ]
    if runtime_delta is not None:
        if runtime_delta < 0:
            lines.append(f"- Runtime interpretation: current run was faster by `{_format_duration(abs(runtime_delta))}`.")
        elif runtime_delta > 0:
            lines.append(f"- Runtime interpretation: current run was slower by `{_format_duration(runtime_delta)}`.")
        else:
            lines.append("- Runtime interpretation: both runs took the same recorded time.")
    if metric_delta is not None:
        if metric_delta > 0:
            lines.append("- Metric interpretation: current run improved on the primary metric.")
        elif metric_delta < 0:
            lines.append("- Metric interpretation: current run regressed on the primary metric.")
        else:
            lines.append("- Metric interpretation: current run matched the prior primary metric.")
    if not comparison.get("same_comparable_group"):
        lines.append("- Comparability warning: dataset, mode, tier, model, or split protocol differs. Treat the comparison as contextual only.")
    return lines


def _recent_runs_table(rows: list[dict[str, str]], records: dict[str, dict[str, Any]], reports_root: Path) -> list[str]:
    lines = [
        "| Run | Finished at | Mode | Commit | Best model | Primary metric | Holdout F1 | Runtime | Report-grade | Dataset | Run report |",
        "|---|---|---|---|---|---:|---:|---:|---|---|---|",
    ]
    for row in rows:
        lines.append(_run_line(row, records.get(row.get("run_id", ""), {}), reports_root))
    return lines


def _how_to_read_lines() -> list[str]:
    return [
        "## How To Read This Report",
        "",
        "- `quick` means a fast exploration/demo run. Do not use it as the final report conclusion.",
        "- `full` means a complete training run and can become a report-grade candidate.",
        "- `report-grade` means the run has enough audit metadata, dataset provenance, and warnings review for formal reporting.",
        "- `Holdout F1-macro` is the most useful single score here because it balances performance across classes.",
        "- `Dataset signature` is the fingerprint proving which processed dataset produced the result.",
        "- Same-mode comparisons are safer than mixing quick and full runs.",
    ]


def build_report(
    rows: list[dict[str, str]],
    *,
    mode: str | None,
    report_grade: bool | None,
    reports_root: Path = DEFAULT_REPORTS_ROOT,
) -> str:
    completed = _completed_rows(rows)
    records = {row.get("run_id", ""): _load_record(row) for row in completed}
    latest = completed[0] if completed else None
    lines = [
        "# Run History Report",
        "",
        f"Generated at: `{datetime.now().isoformat(timespec='seconds')}` local machine time.",
        "",
        "Source: `experiments/run_history/index.csv` plus per-run `run.json` metadata when available.",
        "",
        "## Scope",
        "",
        "This report is generated from structured run-history metadata only. It does not read raw signal samples or raw CSV rows.",
        "",
        *_how_to_read_lines(),
        "",
        "## Report File Structure",
        "",
        f"- Master report: `{_relative(DEFAULT_OUTPUT)}`",
        f"- Quick report index: `{_relative(_mode_index_path(reports_root, 'quick'))}`",
        f"- Full report index: `{_relative(_mode_index_path(reports_root, 'full'))}`",
        f"- Per-run reports: `{_relative(reports_root)}/<mode>/<run_id>.md`",
        "",
        "## Filters",
        "",
        f"- Mode: `{mode or 'all'}`",
        f"- Report-grade: `{report_grade if report_grade is not None else 'all'}`",
        f"- Completed runs included: `{len(completed)}`",
        "",
    ]

    if latest:
        lines.extend(_run_detail_lines(latest, records.get(latest.get("run_id", ""), {}), title="Latest Run Detail"))
    else:
        lines.extend(["## Latest Run Detail", "", "No completed runs matched the selected filters."])

    lines.extend(["", "## Recent Runs", "", *_recent_runs_table(completed, records, reports_root)])

    lines.extend(["", "## Latest Same-Mode Pair Comparison", ""])
    pair = _latest_same_mode_pair(completed, mode=mode)
    if pair:
        prior, current = pair
        lines.extend(_comparison_lines(prior, current))
    else:
        lines.append("At least two completed runs with the same mode are required for same-mode comparison.")

    lines.extend([
        "",
        "## Report Guidance",
        "",
        "- Quick runs are useful for demo and sanity checks, but they are not final report conclusions.",
        "- Full runs are the right candidates for report-grade claims, but still require complete metadata and warning review.",
        "- Report-grade claims should come from full runs with complete audit metadata and resolved warnings.",
        "- The pipeline has leakage guardrails in code paths, but this is not a proof of zero hidden dataset leakage.",
        "- When presenting to an instructor, cite the run ID, mode, dataset signature, git commit, and whether the run is report-grade.",
    ])
    return "\n".join(lines) + "\n"


def build_mode_index(
    rows: list[dict[str, str]],
    *,
    mode: str,
    reports_root: Path = DEFAULT_REPORTS_ROOT,
) -> str:
    mode_rows = _same_mode_rows(_completed_rows(rows), mode)
    records = {row.get("run_id", ""): _load_record(row) for row in mode_rows}
    lines = [
        f"# {mode.upper()} Run History Index",
        "",
        f"Generated at: `{datetime.now().isoformat(timespec='seconds')}` local machine time.",
        "",
        f"Mode folder: `{_relative(reports_root / _safe_mode(mode))}`",
        f"Latest report: `{_relative(_mode_latest_path(reports_root, mode))}`",
        "",
        *_how_to_read_lines(),
        "",
        "## Runs",
        "",
        *_recent_runs_table(mode_rows, records, reports_root),
        "",
        "## Latest Same-Mode Pair Comparison",
        "",
    ]
    pair = _latest_same_mode_pair(mode_rows, mode=mode)
    if pair:
        prior, current = pair
        lines.extend(_comparison_lines(prior, current))
    else:
        lines.append(f"At least two completed `{mode}` runs are required for comparison.")
    return "\n".join(lines) + "\n"


def build_single_run_report(
    row: dict[str, str],
    record: dict[str, Any],
    *,
    all_rows: list[dict[str, str]],
    reports_root: Path = DEFAULT_REPORTS_ROOT,
) -> str:
    mode = _safe_mode(row.get("mode"))
    lines = [
        f"# Run Report: {row.get('run_id', 'unknown-run')}",
        "",
        f"Generated at: `{datetime.now().isoformat(timespec='seconds')}` local machine time.",
        "",
        f"Mode index: `{_relative(_mode_index_path(reports_root, mode))}`",
        f"Master report: `{_relative(DEFAULT_OUTPUT)}`",
        "",
        *_how_to_read_lines(),
        "",
        *_run_detail_lines(row, record, title="Run Detail"),
        "",
        "## Previous Same-Mode Run Comparison",
        "",
    ]
    prior = _prior_same_mode(all_rows, row)
    if prior:
        lines.extend(_comparison_lines(prior, row))
    else:
        lines.append(f"No older completed `{mode}` run was found for direct same-mode comparison.")
    lines.extend([
        "",
        "## Suggested Questions For AI Review",
        "",
        "- Are this run and the previous same-mode run directly comparable?",
        "- Did primary metric, holdout F1, holdout accuracy, or runtime materially change?",
        "- Is the run quick-only exploration or a full report-grade candidate?",
        "- Are there any leakage, split, dataset, or provenance risks to mention before reporting?",
        "- What should be the next experiment step?",
    ])
    return "\n".join(lines) + "\n"


def write_report_archive(
    rows: list[dict[str, str]],
    *,
    reports_root: Path = DEFAULT_REPORTS_ROOT,
) -> list[Path]:
    completed = _completed_rows(rows)
    written: list[Path] = []
    records = {row.get("run_id", ""): _load_record(row) for row in completed}
    reports_root.mkdir(parents=True, exist_ok=True)

    for row in completed:
        output = _per_run_report_path(reports_root, row)
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(
            build_single_run_report(row, records.get(row.get("run_id", ""), {}), all_rows=completed, reports_root=reports_root),
            encoding="utf-8",
        )
        written.append(output)

    for mode in sorted({_safe_mode(row.get("mode")) for row in completed} | {"quick", "full"}):
        index_path = _mode_index_path(reports_root, mode)
        index_path.parent.mkdir(parents=True, exist_ok=True)
        index_path.write_text(build_mode_index(completed, mode=mode, reports_root=reports_root), encoding="utf-8")
        written.append(index_path)
        mode_rows = _same_mode_rows(completed, mode)
        latest_path = _mode_latest_path(reports_root, mode)
        if mode_rows:
            latest = mode_rows[0]
            latest_path.write_text(
                build_single_run_report(latest, records.get(latest.get("run_id", ""), {}), all_rows=completed, reports_root=reports_root),
                encoding="utf-8",
            )
            written.append(latest_path)

    return written


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Export Markdown reports from run history.")
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT, help="Master Markdown output path.")
    parser.add_argument("--reports-root", type=Path, default=DEFAULT_REPORTS_ROOT, help="Per-run report archive root.")
    parser.add_argument("--limit", type=int, default=25, help="Number of recent runs to include in the master report.")
    parser.add_argument("--mode", choices=["smoke", "quick", "full"], help="Optional run mode filter for the master report and archive export.")
    parser.add_argument("--report-grade", type=_bool_arg, help="Optional report-grade true/false filter.")
    parser.add_argument("--no-run-files", action="store_true", help="Only write the master report; skip per-run archives and mode indexes.")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    output = args.output
    if not output.is_absolute():
        output = PROJECT_ROOT / output
    reports_root = args.reports_root
    if not reports_root.is_absolute():
        reports_root = PROJECT_ROOT / reports_root

    rows = load_run_history(PROJECT_ROOT, limit=args.limit, mode=args.mode, report_grade=args.report_grade)
    archive_rows = load_run_history(PROJECT_ROOT, limit=None, mode=args.mode, report_grade=args.report_grade)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(build_report(rows, mode=args.mode, report_grade=args.report_grade, reports_root=reports_root), encoding="utf-8")
    print(output.relative_to(PROJECT_ROOT).as_posix())

    if not args.no_run_files:
        written = write_report_archive(archive_rows, reports_root=reports_root)
        print(f"wrote {len(written)} run-history report files under {reports_root.relative_to(PROJECT_ROOT).as_posix()}")


if __name__ == "__main__":
    main()