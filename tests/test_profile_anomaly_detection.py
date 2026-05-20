from __future__ import annotations

from src.evaluation.compare_train_profiles import (
    ACCURACY_UP_F1_DOWN,
    GPU_SLOWER_THAN_CPU,
    METRIC_DROP,
    MISSING_BEST_MODEL,
    MISSING_DATASET_SIGNATURE,
    MISSING_SPLIT_PROTOCOL,
    QUICK_BEATS_FULL_F1,
    REPORT_GRADE_MISSING_F1,
    RUNTIME_CHANGE,
    UNKNOWN_TRAIN_PROFILE,
    detect_anomalies,
    group_by_profile,
    render_report,
    select_per_profile,
)
from src.utils.run_history import canonical_evaluation_protocol


def row(run_id, profile="quick_cpu", ts="2026-01-01T00:00:00", f1="0.8", acc="0.8", runtime="10", **overrides):
    base = {
        "run_id": run_id,
        "timestamp": ts,
        "train_profile": profile,
        "speed_mode": profile.split("_")[0] if "_" in profile else "unknown",
        "device_mode": profile.split("_")[1] if "_" in profile else "unknown",
        "selected_models": "rf",
        "xgb_device": "cuda" if profile.endswith("gpu") else "cpu",
        "git_commit": "abc",
        "dataset_signature": "ds1",
        "split_protocol": "group-v1",
        "best_model": "rf",
        "holdout_accuracy": acc,
        "holdout_f1_macro": f1,
        "cv_f1_macro_mean": f1,
        "runtime_seconds": runtime,
        "report_grade": "False",
        "warnings": "",
        "notes": "",
        "summary_path": "",
        "primary_metric_value": f1,
        "evaluation_protocol": canonical_evaluation_protocol({"cv_strategy":"K","n_folds":5,"holdout_strategy":"H","holdout_test_size":0.2,"random_state":42,"group_column":"g"}),
    }
    base.update(overrides)
    return base


def codes(records, include_unknown=False):
    grouped = group_by_profile(records)
    profiles = ["quick_cpu", "quick_gpu", "full_cpu", "full_gpu"] + (["unknown"] if include_unknown else [])
    selections = {p: select_per_profile(p, grouped.get(p, []), latest_only=False) for p in profiles}
    return [warning.code for warning in detect_anomalies(records, grouped, selections, include_unknown=include_unknown)]


def test_metric_drop_positive_and_negative():
    assert METRIC_DROP in codes([row("old", f1="0.9"), row("new", ts="2026-01-02T00:00:00", f1="0.87")])
    assert METRIC_DROP not in codes([row("old", f1="0.9"), row("new", ts="2026-01-02T00:00:00", f1="0.89")])


def test_accuracy_up_f1_down_positive_and_negative():
    assert ACCURACY_UP_F1_DOWN in codes([row("old", acc="0.8", f1="0.9"), row("new", ts="2026-01-02T00:00:00", acc="0.82", f1="0.89")])
    assert ACCURACY_UP_F1_DOWN not in codes([row("old", acc="0.8", f1="0.9"), row("new", ts="2026-01-02T00:00:00", acc="0.79", f1="0.89")])


def test_runtime_change_positive_and_negative():
    assert RUNTIME_CHANGE in codes([row("old", runtime="10"), row("new", ts="2026-01-02T00:00:00", runtime="16")])
    assert RUNTIME_CHANGE not in codes([row("old", runtime="10"), row("new", ts="2026-01-02T00:00:00", runtime="14")])


def test_missing_field_positive_and_negative_cases():
    result = codes([row("a", dataset_signature="", split_protocol="", best_model="")])
    assert MISSING_DATASET_SIGNATURE in result
    assert MISSING_SPLIT_PROTOCOL in result
    assert MISSING_BEST_MODEL in result
    clean = codes([row("b")])
    assert MISSING_DATASET_SIGNATURE not in clean
    assert MISSING_SPLIT_PROTOCOL not in clean
    assert MISSING_BEST_MODEL not in clean


def test_unknown_train_profile_positive_and_negative():
    assert UNKNOWN_TRAIN_PROFILE in codes([row("u", "unknown")], include_unknown=True)
    assert UNKNOWN_TRAIN_PROFILE not in codes([row("u", "unknown")], include_unknown=False)
    assert UNKNOWN_TRAIN_PROFILE not in codes([row("q", "quick_cpu")], include_unknown=True)


def test_report_grade_missing_f1_positive_and_negative():
    assert REPORT_GRADE_MISSING_F1 in codes([row("a", f1="", report_grade="True")])
    assert REPORT_GRADE_MISSING_F1 not in codes([row("b", f1="0.8", report_grade="True")])


def test_gpu_slower_than_cpu_positive_and_negative():
    assert GPU_SLOWER_THAN_CPU in codes([row("cpu", "quick_cpu", runtime="10"), row("gpu", "quick_gpu", runtime="12")])
    assert GPU_SLOWER_THAN_CPU not in codes([row("cpu", "quick_cpu", runtime="10"), row("gpu", "quick_gpu", runtime="8")])


def test_quick_beats_full_f1_positive_and_negative():
    assert QUICK_BEATS_FULL_F1 in codes([row("q", "quick_gpu", f1="0.86"), row("f", "full_gpu", f1="0.82")])
    assert QUICK_BEATS_FULL_F1 not in codes([row("q", "quick_gpu", f1="0.84"), row("f", "full_gpu", f1="0.82")])


def test_no_short_circuit_rule():
    result = codes([
        row("old", f1="0.9", acc="0.8", runtime="10"),
        row("new", ts="2026-01-02T00:00:00", f1="0.86", acc="0.82", runtime="20"),
        row("missing", "full_cpu", dataset_signature="", split_protocol="", best_model=""),
    ])
    assert METRIC_DROP in result
    assert ACCURACY_UP_F1_DOWN in result
    assert RUNTIME_CHANGE in result
    assert MISSING_DATASET_SIGNATURE in result
    assert MISSING_SPLIT_PROTOCOL in result
    assert MISSING_BEST_MODEL in result


def test_no_anomalies_detected_rendering(tmp_path):
    report = render_report(records=[], grouped={}, selections={}, pairs=[], anomalies=[], output_path=tmp_path / "r.md", generated="now", profiles=[])
    assert "## Anomaly Warnings\nNo anomalies detected." in report

