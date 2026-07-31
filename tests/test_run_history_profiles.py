import csv
import json
from pathlib import Path

import pytest

from src.utils.run_history import (
    INDEX_COLUMNS,
    RUN_HISTORY_DIR,
    EvaluationProtocol,
    _build_index_row,
    _mirror_metrics_to_columns,
    _mirror_profile_to_columns,
    append_run_index,
    build_evaluation_protocol,
    canonical_evaluation_protocol,
    classify_comparison,
    compare_two_runs,
    create_run_context,
    finalize_run_context,
    hydrate_legacy_run,
    load_run_history,
    resolve_run_dir,
    write_comparison_summary,
    write_json,
)
from src.utils.train_profiles import serialize_selected_models


LEGACY_COLUMNS = [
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


def protocol(**overrides):
    base = {
        "cv_strategy": "GroupKFold",
        "n_folds": 5,
        "holdout_strategy": "GroupShuffleSplit",
        "holdout_test_size": 0.2,
        "random_state": 42,
        "group_column": "group_id",
    }
    base.update(overrides)
    return canonical_evaluation_protocol(base)


def row(run_id="run-a", **overrides):
    base = {
        "run_id": run_id,
        "mode": "quick",
        "run_tier": "quick",
        "timestamp": "2026-05-20T00:00:00",
        "git_commit": "abc",
        "dataset_signature": "dataset:123",
        "split_protocol": "group-split",
        "best_model": "xgb",
        "primary_metric": "holdout_f1_macro",
        "primary_metric_value": "0.8",
        "holdout_accuracy": "0.7",
        "holdout_f1_macro": "0.8",
        "runtime_seconds": "1.0",
        "report_grade": "False",
        "summary_path": "",
        "status": "completed",
        "warnings": "",
        "notes": "",
        "train_profile": "quick_cpu",
        "speed_mode": "quick",
        "device_mode": "cpu",
        "selected_models": "rf,xgb",
        "xgb_device": "cpu",
        "cv_accuracy_mean": "0.75",
        "cv_f1_macro_mean": "0.76",
        "cv_f1_macro_std": "0.02",
        "evaluation_protocol": protocol(),
    }
    base.update(overrides)
    return base


def minimal_record(run_id="new-run", **overrides):
    base = {
        "run_id": run_id,
        "mode": "quick",
        "run_tier": "quick",
        "started_at": "2026-05-20T00:00:00",
        "finished_at": "2026-05-20T00:01:00",
        "git_commit": "abc",
        "dataset_signature": "dataset:123",
        "split_protocol": "group-split",
        "status": "completed",
        "warnings": [],
        "notes": "",
        "summary_path": "",
        "train_profile": "quick_cpu",
        "speed_mode": "quick",
        "device_mode": "cpu",
        "selected_models": ["xgb", "rf"],
        "xgb_device": "cpu",
        "evaluation_protocol": protocol(),
        "dataset_artifacts": [{"artifact_id": "dataset", "sha256": "123456789abc"}],
        "metrics": {
            "best_model": "xgb",
            "primary_metric": "holdout_f1_macro",
            "cv_accuracy_mean": 0.75,
            "cv_f1_macro_mean": 0.76,
            "cv_f1_macro_std": 0.02,
            "holdout_test_accuracy": 0.7,
            "holdout_test_f1_macro": 0.8,
            "runtime_seconds": 1.0,
        },
    }
    base.update(overrides)
    return base


def test_index_columns_extends_legacy_schema():
    assert INDEX_COLUMNS[: len(LEGACY_COLUMNS)] == LEGACY_COLUMNS
    assert INDEX_COLUMNS[len(LEGACY_COLUMNS) :] == [
        "train_profile",
        "speed_mode",
        "device_mode",
        "selected_models",
        "xgb_device",
        "cv_accuracy_mean",
        "cv_f1_macro_mean",
        "cv_f1_macro_std",
        "evaluation_protocol",
    ]


def test_serialize_selected_models_roundtrip():
    assert serialize_selected_models("xgb, rf,rf") == "rf,xgb"


def test_resolve_run_dir_known_profiles(tmp_path):
    assert resolve_run_dir(tmp_path, "quick_gpu", "quick", "r1") == tmp_path / "quick_gpu" / "r1"


def test_resolve_run_dir_smoke_fallback(tmp_path):
    assert resolve_run_dir(tmp_path, "unknown", "smoke", "r1") == tmp_path / "smoke" / "r1"


def test_resolve_run_dir_legacy_fallback(tmp_path):
    assert resolve_run_dir(tmp_path, "unknown", "full", "r1") == tmp_path / "full" / "r1"


def test_inferred_profile_routes_to_profile_folder(tmp_path):
    context = create_run_context(
        tmp_path,
        "quick",
        "demo",
        {"split_protocol": "group-split"},
        [],
        run_id="r1",
        train_profile="quick_cpu",
        speed_mode="quick",
        device_mode="cpu",
        selected_models=["rf"],
        xgb_device="cpu",
        evaluation_protocol=protocol(),
    )
    assert context.run_dir == tmp_path / RUN_HISTORY_DIR / "quick_cpu" / "r1"


@pytest.mark.parametrize(
    "mode,device,expected",
    [
        ("quick", "cpu", "quick_cpu"),
        ("quick", "cuda", "quick_gpu"),
        ("full", "cpu", "full_cpu"),
        ("full", "cuda", "full_gpu"),
    ],
)
def test_hydrate_legacy_run_known_mappings(mode, device, expected):
    assert hydrate_legacy_run({"mode": mode, "xgb_device": device})["train_profile"] == expected


def test_hydrate_legacy_run_unknown():
    assert hydrate_legacy_run({"mode": "smoke", "xgb_device": "cpu"})["train_profile"] == "unknown"


def test_hydrate_legacy_run_idempotent():
    hydrated = hydrate_legacy_run({"mode": "quick", "xgb_device": "cpu"})
    assert hydrate_legacy_run(hydrated) == hydrated


def test_finalize_writes_required_run_json_fields(tmp_path):
    context = create_run_context(
        tmp_path,
        "quick",
        "demo",
        {"split_protocol": "group-split"},
        [],
        run_id="r1",
        train_profile="quick_cpu",
        speed_mode="quick",
        device_mode="cpu",
        selected_models=["rf", "xgb"],
        xgb_device="cpu",
        evaluation_protocol=protocol(),
    )
    record = finalize_run_context(context, minimal_record()["metrics"], {})
    stored = json.loads((context.run_dir / "run.json").read_text(encoding="utf-8"))
    for field in ["train_profile", "speed_mode", "device_mode", "selected_models", "xgb_device", "evaluation_protocol"]:
        assert field in stored
        assert field in record


def test_finalize_appends_index_row_with_required_columns(tmp_path):
    context = create_run_context(
        tmp_path,
        "quick",
        "demo",
        {"split_protocol": "group-split"},
        [],
        run_id="r1",
        train_profile="quick_cpu",
        speed_mode="quick",
        device_mode="cpu",
        selected_models=["rf", "xgb"],
        xgb_device="cpu",
        evaluation_protocol=protocol(),
    )
    finalize_run_context(context, minimal_record()["metrics"], {})
    rows = list(csv.DictReader((tmp_path / RUN_HISTORY_DIR / "index.csv").open(encoding="utf-8")))
    assert rows[0]["train_profile"] == "quick_cpu"
    assert rows[0]["selected_models"] == "rf,xgb"


def test_mirror_invariant():
    record = minimal_record()
    row_data = _build_index_row(record)
    assert row_data["holdout_accuracy"] == record["metrics"]["holdout_test_accuracy"]
    assert row_data["selected_models"] == "rf,xgb"


def test_index_csv_migration_preserves_legacy_rows(tmp_path):
    index_path = tmp_path / RUN_HISTORY_DIR / "index.csv"
    index_path.parent.mkdir(parents=True)
    with index_path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=["run_id", "mode", "xgb_device", "status"])
        writer.writeheader()
        writer.writerow({"run_id": "old", "mode": "quick", "xgb_device": "cpu", "status": "completed"})

    append_run_index(tmp_path, minimal_record("new"))
    rows = list(csv.DictReader(index_path.open(encoding="utf-8")))
    assert [item["run_id"] for item in rows] == ["old", "new"]
    assert rows[0]["train_profile"] == "quick_cpu"


def test_loader_unifies_legacy_and_profile_folders(tmp_path):
    index_path = tmp_path / RUN_HISTORY_DIR / "index.csv"
    index_path.parent.mkdir(parents=True)
    with index_path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=["run_id", "mode", "xgb_device", "status"])
        writer.writeheader()
        writer.writerow({"run_id": "legacy", "mode": "quick", "xgb_device": "cpu", "status": "completed"})
    legacy_dir = tmp_path / RUN_HISTORY_DIR / "quick" / "legacy"
    legacy_dir.mkdir(parents=True)
    write_json(legacy_dir / "run.json", minimal_record("legacy", xgb_device="cpu"))

    rows = load_run_history(tmp_path, limit=None)
    assert rows[0]["train_profile"] == "quick_cpu"


def test_loader_infers_profile_before_checking_profile_folder(tmp_path):
    run_id = "profile-only"
    index_path = tmp_path / RUN_HISTORY_DIR / "index.csv"
    index_path.parent.mkdir(parents=True)
    with index_path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=["run_id", "mode", "xgb_device", "status"])
        writer.writeheader()
        writer.writerow({"run_id": run_id, "mode": "quick", "xgb_device": "cpu", "status": "completed"})

    profile_dir = tmp_path / RUN_HISTORY_DIR / "quick_cpu" / run_id
    profile_dir.mkdir(parents=True)
    write_json(profile_dir / "run.json", minimal_record(run_id, xgb_device="cpu"))

    rows = load_run_history(tmp_path, limit=None)

    assert rows[0]["run_id"] == run_id
    assert rows[0]["train_profile"] == "quick_cpu"


def test_finalize_does_not_touch_legacy_files(tmp_path):
    legacy_file = tmp_path / RUN_HISTORY_DIR / "quick" / "legacy" / "run.json"
    legacy_file.parent.mkdir(parents=True)
    legacy_file.write_text("legacy", encoding="utf-8")

    context = create_run_context(
        tmp_path,
        "quick",
        "demo",
        {"split_protocol": "group-split"},
        [],
        run_id="r1",
        train_profile="quick_cpu",
        speed_mode="quick",
        device_mode="cpu",
        selected_models=["rf"],
        xgb_device="cpu",
        evaluation_protocol=protocol(),
    )
    finalize_run_context(context, minimal_record()["metrics"], {})
    assert legacy_file.read_text(encoding="utf-8") == "legacy"


def test_classify_strict_when_all_axes_match():
    assert classify_comparison(row("a"), row("b")) == "strict"


def test_classify_contextual_when_train_profile_differs():
    assert classify_comparison(row("a"), row("b", train_profile="quick_gpu")) == "contextual"


def test_classify_contextual_when_profile_unknown():
    assert classify_comparison(row("a"), row("b", train_profile="unknown")) == "contextual"


def test_classify_contextual_when_evaluation_protocol_contains_unknown():
    assert classify_comparison(row("a"), row("b", evaluation_protocol=protocol(group_column="unknown"))) == "contextual"


def test_classify_contextual_when_best_model_blank():
    assert classify_comparison(row("a"), row("b", best_model="")) == "contextual"


def test_classify_incomparable_when_dataset_differs():
    assert classify_comparison(row("a"), row("b", dataset_signature="other")) == "incomparable"


def test_compare_two_runs_same_comparable_group_follows_strictness():
    fully_known_first = row("a")
    fully_known_second = row("b")
    unknown_protocol_second = row("c", evaluation_protocol=protocol(group_column="unknown"))

    assert classify_comparison(fully_known_first, fully_known_second) == "strict"
    assert compare_two_runs(fully_known_first, fully_known_second)["same_comparable_group"] is True
    assert classify_comparison(fully_known_first, unknown_protocol_second) == "contextual"
    assert compare_two_runs(fully_known_first, unknown_protocol_second)["same_comparable_group"] is False


def test_canonical_evaluation_protocol_order_independence():
    assert canonical_evaluation_protocol({"n_folds": 5, "cv_strategy": "GroupKFold"}) == canonical_evaluation_protocol(
        {"cv_strategy": "GroupKFold", "n_folds": 5}
    )


def test_build_evaluation_protocol_preserves_actual_cv_strategy_and_group_column():
    evaluation_protocol = build_evaluation_protocol(
        cv_strategy="StratifiedGroupKFold",
        n_folds=5,
        holdout_test_size=0.2,
        random_state=42,
        group_column="group_id",
    )

    assert evaluation_protocol.cv_strategy == "StratifiedGroupKFold"
    assert evaluation_protocol.group_column == "group_id"


def test_canonical_evaluation_protocol_distinguishes_cv_strategy():
    group_kfold = canonical_evaluation_protocol(
        build_evaluation_protocol("GroupKFold", 5, 0.2, 42, "source_file")
    )
    stratified_group_kfold = canonical_evaluation_protocol(
        build_evaluation_protocol("StratifiedGroupKFold", 5, 0.2, 42, "group_id")
    )

    assert group_kfold != stratified_group_kfold


def test_summary_labels_strict_contextual_entries(tmp_path):
    record = minimal_record("current")
    path = write_comparison_summary(tmp_path, record, [row("strict"), row("context", train_profile="quick_gpu")])
    text = path.read_text(encoding="utf-8")
    assert "[strict]" in text
    assert "[contextual]" in text
    assert "Not a confirmed improvement." in text


def test_summary_no_comparable_prior(tmp_path):
    path = write_comparison_summary(tmp_path, minimal_record("current"), [])
    assert "No directly comparable prior run was found. Treat this run as a baseline candidate, not as a proven improvement." in path.read_text(encoding="utf-8")


def test_summary_renders_dash_for_empty_warnings_and_notes(tmp_path):
    text = write_comparison_summary(tmp_path, minimal_record("current"), []).read_text(encoding="utf-8")
    assert "- Warnings: `-`" in text
    assert "- Notes: `-`" in text


def test_summary_includes_required_labels(tmp_path):
    text = write_comparison_summary(tmp_path, minimal_record("current"), []).read_text(encoding="utf-8")
    for label in ["Train profile", "Speed mode", "Device mode", "Selected models", "XGBoost device", "Split protocol"]:
        assert label in text
