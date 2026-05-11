"""Backfill important historical experiment outputs into run_history.

The script records links and metrics for existing experiment folders without
copying large artifacts. Unknown provenance fields are marked explicitly.
"""

from __future__ import annotations

import argparse
import csv
import json
import sys
from pathlib import Path
from typing import Any

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.utils.run_history import (  # noqa: E402
    RUN_HISTORY_DIR,
    append_run_index,
    artifact_reference,
    finalize_run_context,
    create_run_context,
    repo_relative,
    write_json,
)

HISTORICAL_EXPERIMENTS = [
    Path("experiments/v2_advanced_xgboost"),
    Path("experiments/v4_signal_quality_ablation"),
    Path("experiments/v4_signal_normalization_ablation"),
]


def read_json_if_exists(path: Path) -> dict[str, Any]:
    if not path.exists():
        return {}
    with path.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def read_metrics_summary(path: Path) -> dict[str, str]:
    if not path.exists():
        return {}
    with path.open("r", newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        rows = list(reader)
    if not rows:
        return {}
    # Prefer primary/original/all-windows config if present; otherwise first row.
    preferred = rows[0]
    for row in rows:
        name = " ".join(str(value) for value in row.values()).lower()
        if "original" in name or "all_windows" in name:
            preferred = row
            break
    return {key: value for key, value in preferred.items() if value not in (None, "")}


def pick_float(*values: Any) -> float | None:
    for value in values:
        try:
            if value not in (None, ""):
                return round(float(value), 4)
        except (TypeError, ValueError):
            continue
    return None


def pick_percent(*values: Any) -> float | None:
    value = pick_float(*values)
    if value is None:
        return None
    if 0 <= value <= 1.5:
        return round(value * 100, 4)
    return value


def artifacts_in(folder: Path) -> dict[str, str]:
    patterns = ["*.png", "*.csv", "*.json", "*.md"]
    artifacts: dict[str, str] = {}
    for pattern in patterns:
        for path in sorted(folder.glob(pattern)):
            artifacts[path.stem] = repo_relative(PROJECT_ROOT, path)
    return artifacts


def build_historical_record(folder: Path, force: bool = False) -> str:
    abs_folder = PROJECT_ROOT / folder
    training_metadata = read_json_if_exists(abs_folder / "training_metadata.json")
    snapshot = read_json_if_exists(abs_folder / "snapshot.json")
    metrics_summary = read_metrics_summary(abs_folder / "metrics_summary.csv")

    slug = folder.name
    run_id = f"historical_full_{slug}"
    run_dir = PROJECT_ROOT / RUN_HISTORY_DIR / "full" / run_id
    if run_dir.exists() and not force:
        return f"Skipped existing {run_id}"

    feature_file = (
        training_metadata.get("reproducibility", {}).get("feature_file")
        or training_metadata.get("feature_file")
        or snapshot.get("feature_file")
        or "data/processed/durian_features_v3_all_columns.csv"
    )
    feature_path = PROJECT_ROOT / feature_file
    if not feature_path.exists():
        feature_path = PROJECT_ROOT / "data" / "Processed" / "durian_features_v3_all_columns.csv"

    context = create_run_context(
        PROJECT_ROOT,
        mode="full",
        experiment_slug=slug,
        config={
            "source_experiment": repo_relative(PROJECT_ROOT, abs_folder),
            "backfilled": True,
            "created_by_script": training_metadata.get("created_by_script", "unknown"),
        },
        dataset_artifacts=[artifact_reference(PROJECT_ROOT, feature_path, "processed-durian-features-v3-all-columns")],
        notes="Backfilled from existing experiment artifacts. Unknown fields are marked explicitly.",
        run_id=run_id,
    )

    metrics = {
        "best_model": training_metadata.get("best_model")
        or training_metadata.get("reproducibility", {}).get("model_name")
        or metrics_summary.get("model")
        or metrics_summary.get("config")
        or "unknown",
        "primary_metric": "holdout_test_f1_macro",
        "cv_accuracy_mean": pick_percent(training_metadata.get("accuracy_mean"), metrics_summary.get("accuracy_mean")),
        "cv_f1_macro_mean": pick_percent(training_metadata.get("f1_macro_mean"), metrics_summary.get("f1_macro_mean")),
        "holdout_test_accuracy": pick_percent(training_metadata.get("holdout_test_accuracy"), metrics_summary.get("holdout_test_accuracy")),
        "holdout_test_f1_macro": pick_percent(training_metadata.get("holdout_test_f1_macro"), metrics_summary.get("holdout_test_f1_macro")),
        "runtime_seconds": pick_float(training_metadata.get("run_elapsed_seconds")),
    }
    if metrics["holdout_test_f1_macro"] is None:
        metrics["primary_metric"] = "cv_f1_macro_mean"

    missing = [key for key, value in metrics.items() if key != "primary_metric" and value in (None, "unknown")]
    context.record["missing_metadata_fields"] = missing
    context.record["source_experiment"] = repo_relative(PROJECT_ROOT, abs_folder)
    write_json(context.run_dir / "source_training_metadata.json", training_metadata or {"missing": True})
    write_json(context.run_dir / "source_snapshot.json", snapshot or {"missing": True})

    finalize_run_context(
        context,
        metrics=metrics,
        artifacts=artifacts_in(abs_folder),
        warnings=["Backfilled historical run; some provenance fields may be unknown."],
        report_grade=False,
    )
    return f"Backfilled {run_id}"


def main() -> int:
    parser = argparse.ArgumentParser(description="Backfill historical experiment run records.")
    parser.add_argument("--force", action="store_true", help="Rewrite existing historical run folders.")
    args = parser.parse_args()
    for folder in HISTORICAL_EXPERIMENTS:
        print(build_historical_record(folder, force=args.force))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
