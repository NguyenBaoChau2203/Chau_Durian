from __future__ import annotations

import csv
import json
import os
from pathlib import Path

import pytest

from src.evaluation.compare_train_profiles import (
    KNOWN_PROFILES,
    RUN_ROW_COLUMNS,
    build_required_pairs,
    filter_records,
    group_by_profile,
    main,
    parse_args,
    render_report,
    resolve_output_path,
    select_per_profile,
)
from src.utils.run_history import INDEX_COLUMNS, canonical_evaluation_protocol
from tools import local_demo_app


def row(run_id, profile="quick_cpu", ts="2026-01-01T00:00:00", f1="0.8", runtime="10", **overrides):
    base = {
        "run_id": run_id,
        "timestamp": ts,
        "train_profile": profile,
        "speed_mode": profile.split("_")[0] if "_" in profile else "unknown",
        "device_mode": profile.split("_")[1] if "_" in profile else "unknown",
        "selected_models": "rf,xgb",
        "xgb_device": "cuda" if profile.endswith("gpu") else "cpu",
        "git_commit": "abc",
        "dataset_signature": "ds1",
        "split_protocol": "group-v1",
        "best_model": "rf",
        "holdout_accuracy": "0.8",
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


def test_cli_flag_parsing_and_validation():
    args = parse_args(["--profile", "quick_cpu", "--profile", "full_gpu", "--latest-only", "--include-unknown", "--output", "x.md"])
    assert args.profile == ["quick_cpu", "full_gpu"]
    assert args.latest_only is True
    with pytest.raises(SystemExit):
        parse_args(["--profile", "bad"])
    with pytest.raises(SystemExit):
        parse_args(["--output", "bad.txt"])


def test_filter_scope_membership():
    records = [row("a", "quick_cpu"), row("b", "full_gpu"), row("c", "unknown")]
    assert [r["run_id"] for r in filter_records(records, selected_profiles=["quick_cpu"], include_unknown=False)] == ["a"]
    assert [r["run_id"] for r in filter_records(records, selected_profiles=["quick_cpu"], include_unknown=True)] == ["a", "c"]


def test_latest_only_latest_best_fastest_and_report_grade():
    runs = [
        row("old", ts="2026-01-01T00:00:00", f1="0.9", runtime="5", report_grade="True"),
        row("new", ts="2026-01-02T00:00:00", f1="0.7", runtime="20", report_grade="False"),
    ]
    selection = select_per_profile("quick_cpu", runs, latest_only=False)
    assert selection.latest["run_id"] == "new"
    assert selection.best["run_id"] == "old"
    assert selection.fastest["run_id"] == "old"
    assert selection.latest_report_grade["run_id"] == "old"
    collapsed = select_per_profile("quick_cpu", runs, latest_only=True)
    assert collapsed.latest["run_id"] == "new"
    assert collapsed.best["run_id"] == "new"
    assert collapsed.fastest["run_id"] == "new"
    assert collapsed.latest_report_grade is None


def test_fastest_excludes_smoke_legacy_runs_with_incomplete_audit_metadata():
    runs = [
        row(
            "smoke_legacy",
            ts="2026-05-11T00:00:00",
            f1="0.99",
            runtime="6.77",
            split_protocol="-",
            selected_models="-",
        ),
        row(
            "real_audit",
            ts="2026-05-20T00:00:00",
            f1="0.80",
            runtime="183.99",
            split_protocol="group-aware-holdout-and-group-kfold-cv",
            selected_models="rf,xgb",
            dataset_signature="durian-ds-v2",
            best_model="rf",
        ),
    ]

    selection = select_per_profile("quick_cpu", runs, latest_only=False)

    assert selection.fastest["run_id"] == "real_audit"

def test_fastest_is_none_and_report_renders_empty_row_when_all_runs_incomplete(tmp_path):
    records = [
        row(
            "smoke_legacy",
            "quick_cpu",
            runtime="6.77",
            split_protocol="-",
            selected_models="-",
        ),
    ]
    grouped = group_by_profile(records)
    profiles = ["quick_cpu"]
    selections = {profile: select_per_profile(profile, grouped.get(profile, []), latest_only=False) for profile in profiles}

    assert selections["quick_cpu"].fastest is None

    report = render_report(
        records=records,
        grouped=grouped,
        selections=selections,
        pairs=[],
        anomalies=[],
        output_path=tmp_path / "r.md",
        generated="now",
        profiles=profiles,
    )
    fastest_section = _section(report, "Fastest Run Per Profile")
    assert "Fastest selection excludes smoke/legacy runs with incomplete audit metadata." in fastest_section
    assert "| " + " | ".join(["-"] * len(RUN_ROW_COLUMNS)) + " |" in fastest_section
    assert "No data available." in fastest_section

def test_pair_classification_reuse_and_pair_order():
    records = [
        row("qc", "quick_cpu"), row("qg", "quick_gpu"), row("fc", "full_cpu"), row("fg", "full_gpu"),
    ]
    grouped = group_by_profile(records)
    selections = {p: select_per_profile(p, grouped[p], latest_only=False) for p in KNOWN_PROFILES}
    pairs = build_required_pairs(selections)
    assert [(p.label, p.left_profile, p.right_profile) for p in pairs] == [
        ("A", "quick_cpu", "quick_gpu"), ("B", "full_cpu", "full_gpu"), ("C", "quick_gpu", "full_gpu"), ("D", "quick_cpu", "full_cpu")
    ]
    assert {p.classification for p in pairs} == {"contextual"}


def test_report_layout_rendering_rules_and_schema(tmp_path):
    records = [
        row("qc", "quick_cpu", report_grade="True"),
        row("qg", "quick_gpu"),
        row("fc", "full_cpu"),
        row("fg", "full_gpu"),
    ]
    grouped = group_by_profile(records)
    profiles = list(KNOWN_PROFILES)
    selections = {p: select_per_profile(p, grouped.get(p, []), latest_only=False) for p in profiles}
    report = render_report(records=records, grouped=grouped, selections=selections, pairs=build_required_pairs(selections), anomalies=[], output_path=tmp_path / "r.md", generated="now", profiles=profiles)
    sections = [line for line in report.splitlines() if line.startswith("## ")]
    assert sections == [
        "## Summary", "## Latest Run Per Profile", "## Best Run Per Profile", "## Fastest Run Per Profile", "## Runtime Comparison", "## Metric Comparison", "## Strict Comparisons", "## Contextual Cross-Profile Comparisons", "## Anomaly Warnings", "## Report-Grade Candidates", "## Notes for Academic Report", "## Next Recommended Experiments",
    ]
    assert "### Pair A: quick_cpu vs quick_gpu" in report
    assert "### Pair D: quick_cpu vs full_cpu" in report
    assert "Not a confirmed improvement." in report
    assert "No anomalies detected." in report
    assert "| " + " | ".join(RUN_ROW_COLUMNS) + " |" in report
    assert "| qc |" in report
    assert "No data available." in report or "\n-\n" in report


def _section(report: str, title: str) -> str:
    start = report.index(f"## {title}")
    next_start = report.find("\n## ", start + 1)
    return report[start:] if next_start == -1 else report[start:next_start]

def _entry(section: str, label: str) -> str:
    start = section.index(f"### Pair {label}:")
    next_start = section.find("\n### Pair ", start + 1)
    return section[start:] if next_start == -1 else section[start:next_start]

def test_runtime_and_metric_sections_render_pair_entries_with_full_rows(tmp_path):
    records = [
        row("qc", "quick_cpu", f1="0.80", runtime="10"),
        row("qg", "quick_gpu", f1="0.81", runtime="8"),
        row("fc", "full_cpu", f1="0.82", runtime="30"),
        row("fg", "full_gpu", f1="0.83", runtime="20"),
    ]
    grouped = group_by_profile(records)
    profiles = list(KNOWN_PROFILES)
    selections = {p: select_per_profile(p, grouped.get(p, []), latest_only=False) for p in profiles}
    report = render_report(records=records, grouped=grouped, selections=selections, pairs=build_required_pairs(selections), anomalies=[], output_path=tmp_path / "r.md", generated="now", profiles=profiles)
    runtime = _section(report, "Runtime Comparison")
    metric = _section(report, "Metric Comparison")
    expected = {"A": ("qc", "qg"), "B": ("fc", "fg"), "C": ("qg", "fg"), "D": ("qc", "fc")}
    for section in (runtime, metric):
        for label, (left_id, right_id) in expected.items():
            entry = _entry(section, label)
            assert "| " + " | ".join(RUN_ROW_COLUMNS) + " |" in entry
            assert f"| {left_id} |" in entry
            assert f"| {right_id} |" in entry
    assert "runtime_seconds delta" in runtime
    assert "holdout_f1_macro delta" in metric

def test_missing_side_pair_renders_no_comparison_available(tmp_path):
    records = [row("qc", "quick_cpu")]
    grouped = group_by_profile(records)
    profiles = list(KNOWN_PROFILES)
    selections = {p: select_per_profile(p, grouped.get(p, []), latest_only=False) for p in profiles}
    report = render_report(records=records, grouped=grouped, selections=selections, pairs=build_required_pairs(selections), anomalies=[], output_path=tmp_path / "r.md", generated="now", profiles=profiles)
    assert "### Pair A: quick_cpu vs quick_gpu" in _section(report, "Runtime Comparison")
    assert "No comparison available." in _entry(_section(report, "Runtime Comparison"), "A")
    assert "No comparison available." in _entry(_section(report, "Metric Comparison"), "A")
def test_output_path_resolver_non_overwrite(tmp_path):
    first = resolve_output_path(cli_output=None, today="2026-05-20", project_root=tmp_path)
    assert first == tmp_path / "reports" / "experiment_logs" / "2026-05-20_train_profile_comparison.md"
    first.parent.mkdir(parents=True)
    first.write_text("x", encoding="utf-8")
    assert resolve_output_path(cli_output=None, today="2026-05-20", project_root=tmp_path).name.endswith("_2.md")
    custom = resolve_output_path(cli_output="custom/out.md", today="2026-05-20", project_root=tmp_path)
    assert custom == tmp_path / "custom" / "out.md"

def test_latest_phase2_report_path_selects_newest_suffixed_report(tmp_path, monkeypatch):
    report_dir = tmp_path / "reports" / "experiment_logs"
    report_dir.mkdir(parents=True)
    base = report_dir / "2026-05-20_train_profile_comparison.md"
    suffixed = report_dir / "2026-05-20_train_profile_comparison_2.md"
    ignored = report_dir / "2026-05-20_other.md"
    base.write_text("base", encoding="utf-8")
    suffixed.write_text("new", encoding="utf-8")
    ignored.write_text("ignored", encoding="utf-8")
    os.utime(base, (1_000_000, 1_000_000))
    os.utime(suffixed, (1_000_100, 1_000_100))
    os.utime(ignored, (1_000_200, 1_000_200))
    monkeypatch.setattr(local_demo_app, "PROJECT_ROOT", tmp_path)
    assert local_demo_app.latest_phase2_report_path() == suffixed


def write_index(root: Path, rows: list[dict[str, str]]):
    path = root / "experiments" / "run_history"
    path.mkdir(parents=True, exist_ok=True)
    with (path / "index.csv").open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=INDEX_COLUMNS)
        writer.writeheader()
        for source in rows:
            full = {column: "" for column in INDEX_COLUMNS}
            full.update(source)
            writer.writerow(full)


def test_main_read_only_filesystem_invariant_and_legacy_hydration(tmp_path, capsys):
    legacy_run_dir = tmp_path / "experiments" / "run_history" / "quick" / "legacy1"
    legacy_run_dir.mkdir(parents=True)
    run_json = legacy_run_dir / "run.json"
    run_json.write_text(json.dumps({
        "run_id": "legacy1", "mode": "quick", "started_at": "2026-01-01T00:00:00", "dataset_signature": "ds1", "split_protocol": "group-v1", "xgb_device": "cpu",
        "evaluation_protocol": json.loads(canonical_evaluation_protocol({"cv_strategy":"K","n_folds":5,"holdout_strategy":"H","holdout_test_size":0.2,"random_state":42,"group_column":"g"})),
        "metrics": {"best_model": "rf", "holdout_test_accuracy": 0.8, "holdout_test_f1_macro": 0.81, "runtime_seconds": 12, "primary_metric": "holdout_f1_macro"},
    }), encoding="utf-8")
    write_index(tmp_path, [{"run_id": "legacy1", "mode": "quick", "timestamp": "2026-01-01T00:00:00", "summary_path": str(legacy_run_dir / "summary.md")}])
    before_index = (tmp_path / "experiments" / "run_history" / "index.csv").read_text(encoding="utf-8")
    before_json = run_json.read_text(encoding="utf-8")
    assert main(["--output", "reports/experiment_logs/report.md"], project_root=tmp_path, today="2026-05-20") == 0
    out = capsys.readouterr().out.strip()
    assert out.endswith("reports/experiment_logs/report.md")
    report = (tmp_path / "reports" / "experiment_logs" / "report.md").read_text(encoding="utf-8")
    assert "legacy1" in report
    assert "quick_cpu" in report
    assert (tmp_path / "experiments" / "run_history" / "index.csv").read_text(encoding="utf-8") == before_index
    assert run_json.read_text(encoding="utf-8") == before_json

