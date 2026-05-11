"""Generate or refresh a run-history comparison summary.

The summary uses metrics and metadata only. It never reads raw dataset rows.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.utils.run_history import (  # noqa: E402
    RUN_HISTORY_DIR,
    read_json,
    read_run_index,
    repo_relative,
    write_comparison_summary,
    write_json,
)


def find_run_json(project_root: Path, run_id: str | None) -> Path:
    candidates = list((project_root / RUN_HISTORY_DIR).glob("quick/*/run.json"))
    candidates += list((project_root / RUN_HISTORY_DIR).glob("full/*/run.json"))
    if not candidates:
        raise FileNotFoundError("No run.json files found under experiments/run_history/.")
    if run_id:
        for path in candidates:
            if path.parent.name == run_id:
                return path
        raise FileNotFoundError(f"Run ID not found: {run_id}")
    return max(candidates, key=lambda path: path.stat().st_mtime)


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate run comparison summary.")
    parser.add_argument("--run-id", help="Run ID to summarize. Defaults to latest run.")
    parser.add_argument("--root", type=Path, default=PROJECT_ROOT)
    args = parser.parse_args()

    project_root = args.root.resolve()
    run_json = find_run_json(project_root, args.run_id)
    record = read_json(run_json)
    prior_rows = read_run_index(project_root)
    summary_path = write_comparison_summary(project_root, record, prior_rows)
    record["summary_path"] = repo_relative(project_root, summary_path)
    write_json(run_json, record)
    print(f"Wrote summary: {summary_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
