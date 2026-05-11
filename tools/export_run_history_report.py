"""Export a lightweight Markdown report from experiment run history.

The report uses structured run-history metadata only. It intentionally avoids raw
CSV dumps and raw signal samples so it stays small enough for Git and slides.
"""

from __future__ import annotations

import argparse
from pathlib import Path
import sys
from typing import Any

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from src.utils.run_history import compare_two_runs, load_run_history  # noqa: E402

DEFAULT_OUTPUT = PROJECT_ROOT / "reports" / "run_history_report.md"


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


def _run_line(row: dict[str, str]) -> str:
    return (
        f"| `{_cell(row.get('run_id'))}` | {_cell(row.get('mode'))} | "
        f"`{_cell(row.get('git_commit'))}` | {_cell(row.get('best_model'))} | "
        f"{_cell(row.get('primary_metric_value'))} | {_cell(row.get('runtime_seconds'))} | "
        f"{_cell(row.get('report_grade'))} | `{_cell(row.get('dataset_signature'))}` |"
    )


def build_report(rows: list[dict[str, str]], *, mode: str | None, report_grade: bool | None) -> str:
    completed = [row for row in rows if row.get("status") == "completed"]
    latest = completed[0] if completed else None
    lines = [
        "# Run History Report",
        "",
        "Source: `experiments/run_history/index.csv` plus per-run `run.json` metadata when available.",
        "",
        "## Scope",
        "",
        "This report is generated from structured run-history metadata only. It does not read raw signal samples or raw CSV rows.",
        "",
        "## Filters",
        "",
        f"- Mode: `{mode or 'all'}`",
        f"- Report-grade: `{report_grade if report_grade is not None else 'all'}`",
        "",
        "## Latest Run",
        "",
    ]

    if latest:
        lines.extend([
            f"- Run ID: `{latest.get('run_id', '-')}`",
            f"- Mode: `{latest.get('mode', '-')}`",
            f"- Git commit: `{latest.get('git_commit', '-')}`",
            f"- Best model: `{latest.get('best_model', '-')}`",
            f"- Primary metric: `{latest.get('primary_metric', '-')}` = `{latest.get('primary_metric_value', '-')}`",
            f"- Holdout F1-macro: `{latest.get('holdout_f1_macro', '-')}`",
            f"- Runtime seconds: `{latest.get('runtime_seconds', '-')}`",
            f"- Report-grade: `{latest.get('report_grade', '-')}`",
            f"- Dataset signature: `{latest.get('dataset_signature', '-')}`",
        ])
        if str(latest.get("report_grade", "")).lower() != "true":
            lines.extend([
                "",
                "> Warning: the latest run is not report-grade. Use it for demo/exploration unless a full report-grade run is available.",
            ])
    else:
        lines.append("No completed runs matched the selected filters.")

    lines.extend([
        "",
        "## Recent Runs",
        "",
        "| Run | Mode | Commit | Best model | Metric | Runtime (s) | Report-grade | Dataset |",
        "|---|---|---|---|---:|---:|---|---|",
    ])
    for row in completed:
        lines.append(_run_line(row))

    lines.extend(["", "## Latest Pair Comparison", ""])
    if len(completed) >= 2:
        prior = completed[1]
        current = completed[0]
        comparison = compare_two_runs(prior, current)
        metric_delta = comparison.get("metric_delta")
        runtime_delta = comparison.get("runtime_delta")
        lines.extend([
            f"- Prior run: `{prior.get('run_id', '-')}`",
            f"- Current run: `{current.get('run_id', '-')}`",
            f"- Same comparable group: `{comparison.get('same_comparable_group')}`",
            f"- Metric delta: `{metric_delta if metric_delta is not None else 'unknown'}`",
            f"- Runtime delta seconds: `{runtime_delta if runtime_delta is not None else 'unknown'}`",
        ])
        if not comparison.get("same_comparable_group"):
            lines.append("- Comparability warning: dataset, mode, tier, model, or split protocol differs. Treat the comparison as contextual only.")
    else:
        lines.append("At least two completed runs are required for pair comparison.")

    lines.extend([
        "",
        "## Report Guidance",
        "",
        "- Quick runs are useful for demo and sanity checks, but they are not final report conclusions.",
        "- Report-grade claims should come from full runs with complete audit metadata and resolved warnings.",
        "- The pipeline has leakage guardrails in code paths, but this is not a proof of zero hidden dataset leakage.",
    ])
    return "\n".join(lines) + "\n"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Export a Markdown report from run history.")
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT, help="Markdown output path.")
    parser.add_argument("--limit", type=int, default=25, help="Number of recent runs to include.")
    parser.add_argument("--mode", choices=["smoke", "quick", "full"], help="Optional run mode filter.")
    parser.add_argument("--report-grade", type=_bool_arg, help="Optional report-grade true/false filter.")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    output = args.output
    if not output.is_absolute():
        output = PROJECT_ROOT / output
    rows = load_run_history(PROJECT_ROOT, limit=args.limit, mode=args.mode, report_grade=args.report_grade)
    report = build_report(rows, mode=args.mode, report_grade=args.report_grade)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(report, encoding="utf-8")
    print(output.relative_to(PROJECT_ROOT).as_posix())


if __name__ == "__main__":
    main()
