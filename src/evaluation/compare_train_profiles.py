from __future__ import annotations

import argparse
from dataclasses import dataclass
from datetime import datetime
import math
from pathlib import Path
import sys
from typing import Any, Iterable

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from src.utils.run_history import (
    EvaluationProtocol,
    canonical_evaluation_protocol,
    classify_comparison,
    compare_two_runs,
    load_run_history,
)

KNOWN_PROFILES = ("quick_cpu", "quick_gpu", "full_cpu", "full_gpu")

RUN_ROW_COLUMNS = (
    "run_id",
    "timestamp",
    "train_profile",
    "speed_mode",
    "device_mode",
    "selected_models",
    "xgb_device",
    "git_commit",
    "dataset_signature",
    "split_protocol",
    "best_model",
    "holdout_accuracy",
    "holdout_f1_macro",
    "cv_f1_macro_mean",
    "runtime_seconds",
    "report_grade",
    "warnings",
    "notes",
    "summary_path",
)

PAIR_DEFS = (
    ("A", "quick_cpu", "quick_gpu", "Compare fast CPU vs fast GPU."),
    ("B", "full_cpu", "full_gpu", "Compare full CPU vs full GPU."),
    ("C", "quick_gpu", "full_gpu", "Check whether quick GPU is consistent with full GPU."),
    ("D", "quick_cpu", "full_cpu", "Check whether quick CPU is consistent with full CPU."),
)

METRIC_DROP = "metric_drop"
ACCURACY_UP_F1_DOWN = "accuracy_up_f1_down"
RUNTIME_CHANGE = "runtime_change"
MISSING_DATASET_SIGNATURE = "missing_dataset_signature"
MISSING_SPLIT_PROTOCOL = "missing_split_protocol"
MISSING_BEST_MODEL = "missing_best_model"
UNKNOWN_TRAIN_PROFILE = "unknown_train_profile"
REPORT_GRADE_MISSING_F1 = "report_grade_missing_f1"
GPU_SLOWER_THAN_CPU = "gpu_slower_than_cpu"
QUICK_BEATS_FULL_F1 = "quick_beats_full_f1"


@dataclass(frozen=True)
class ProfileSelections:
    profile: str
    all_runs: list[dict[str, Any]]
    latest: dict[str, Any] | None
    best: dict[str, Any] | None
    fastest: dict[str, Any] | None
    latest_report_grade: dict[str, Any] | None


@dataclass(frozen=True)
class ComparisonPair:
    label: str
    left_profile: str
    right_profile: str
    description: str
    left: dict[str, Any] | None
    right: dict[str, Any] | None
    classification: str
    comparison: dict[str, Any] | None
    incomparable_reason: str | None = None


@dataclass(frozen=True)
class AnomalyWarning:
    code: str
    message: str


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Generate a train profile comparison report.")
    parser.add_argument("--profile", action="append", choices=KNOWN_PROFILES)
    parser.add_argument("--latest-only", action="store_true")
    parser.add_argument("--include-unknown", action="store_true")
    parser.add_argument("--output")
    args = parser.parse_args(argv)
    if args.output and not str(args.output).endswith(".md"):
        parser.error(f"--output must end in .md: {args.output}")
    return args


def _is_blank(value: Any) -> bool:
    return value is None or str(value).strip() == ""


def _finite_float(value: Any) -> float | None:
    if value is None or str(value).strip() == "":
        return None
    try:
        number = float(value)
    except (TypeError, ValueError):
        return None
    return number if math.isfinite(number) else None


def _truthy_report_grade(record: dict[str, Any]) -> bool:
    return str(record.get("report_grade", "")).strip().lower() == "true"


def _present_audit_value(record: dict[str, Any], key: str) -> bool:
    value = str(record.get(key, "")).strip()
    return bool(value) and value != "-"

def is_audit_eligible_fastest_run(record: dict[str, Any]) -> bool:
    runtime_seconds = _finite_float(record.get("runtime_seconds"))
    if runtime_seconds is None or runtime_seconds <= 0:
        return False
    if str(record.get("train_profile", "")).strip() not in KNOWN_PROFILES:
        return False
    return all(
        _present_audit_value(record, key)
        for key in ("dataset_signature", "split_protocol", "selected_models", "best_model")
    )

def filter_records(
    records: Iterable[dict[str, Any]],
    *,
    selected_profiles: Iterable[str] | None,
    include_unknown: bool,
) -> list[dict[str, Any]]:
    selected = tuple(selected_profiles or KNOWN_PROFILES)
    allowed = set(selected)
    if include_unknown:
        allowed.add("unknown")
    return [record for record in records if str(record.get("train_profile", "")).strip() in allowed]


def group_by_profile(records: Iterable[dict[str, Any]]) -> dict[str, list[dict[str, Any]]]:
    grouped: dict[str, list[dict[str, Any]]] = {}
    for record in records:
        profile = str(record.get("train_profile", "")).strip() or "unknown"
        grouped.setdefault(profile, []).append(record)
    return grouped


def _timestamp(record: dict[str, Any]) -> str:
    return str(record.get("timestamp", ""))


def select_per_profile(profile: str, runs: list[dict[str, Any]], *, latest_only: bool) -> ProfileSelections:
    sorted_runs = sorted(runs, key=_timestamp, reverse=True)
    scoped = sorted_runs[:1] if latest_only else sorted_runs
    latest = scoped[0] if scoped else None
    scored = [(run, _finite_float(run.get("holdout_f1_macro"))) for run in scoped]
    best = max(((run, score) for run, score in scored if score is not None), key=lambda item: item[1], default=(None, None))[0]
    timed = [(run, _finite_float(run.get("runtime_seconds"))) for run in scoped if is_audit_eligible_fastest_run(run)]
    fastest = min(timed, key=lambda item: item[1], default=(None, None))[0]
    report_runs = [run for run in scoped if _truthy_report_grade(run)]
    latest_report_grade = max(report_runs, key=_timestamp, default=None)
    return ProfileSelections(profile, sorted_runs, latest, best, fastest, latest_report_grade)


def _incomparable_reason(left: dict[str, Any], right: dict[str, Any]) -> str:
    if left.get("dataset_signature") != right.get("dataset_signature"):
        return "Reason: different dataset_signature"
    if str(left.get("split_protocol", "")).strip() != str(right.get("split_protocol", "")).strip():
        return "Reason: different split_protocol"
    return "Reason: incomparable per Phase 1 classify_comparison"


def build_required_pairs(selections: dict[str, ProfileSelections]) -> list[ComparisonPair]:
    pairs: list[ComparisonPair] = []
    for label, left_profile, right_profile, description in PAIR_DEFS:
        left = selections.get(left_profile).latest if selections.get(left_profile) else None
        right = selections.get(right_profile).latest if selections.get(right_profile) else None
        if left is None or right is None:
            pairs.append(ComparisonPair(label, left_profile, right_profile, description, left, right, "no_comparison", None))
            continue
        classification = classify_comparison(left, right)
        comparison = compare_two_runs(left, right)
        reason = _incomparable_reason(left, right) if classification == "incomparable" else None
        pairs.append(ComparisonPair(label, left_profile, right_profile, description, left, right, classification, comparison, reason))
    return pairs


def _latest(selection: dict[str, ProfileSelections], profile: str) -> dict[str, Any] | None:
    found = selection.get(profile)
    return found.latest if found else None


def detect_anomalies(
    records: list[dict[str, Any]],
    grouped: dict[str, list[dict[str, Any]]],
    selections: dict[str, ProfileSelections],
    *,
    include_unknown: bool,
) -> list[AnomalyWarning]:
    warnings: list[AnomalyWarning] = []
    for profile in sorted(grouped):
        runs = sorted(grouped[profile], key=_timestamp)
        if len(runs) < 2:
            continue
        latest = runs[-1]
        previous = next((run for run in reversed(runs[:-1]) if classify_comparison(run, latest) == "strict"), None)
        if previous is None:
            continue
        prev_f1 = _finite_float(previous.get("holdout_f1_macro"))
        latest_f1 = _finite_float(latest.get("holdout_f1_macro"))
        if prev_f1 is not None and latest_f1 is not None and prev_f1 - latest_f1 > 0.02:
            delta = latest_f1 - prev_f1
            warnings.append(AnomalyWarning(
                METRIC_DROP,
                f"{profile}: run_id {previous.get('run_id', '-')} -> {latest.get('run_id', '-')} "
                f"holdout_f1_macro {prev_f1:g} -> {latest_f1:g}; delta {delta:+.6g}.",
            ))
        prev_acc = _finite_float(previous.get("holdout_accuracy"))
        latest_acc = _finite_float(latest.get("holdout_accuracy"))
        if prev_acc is not None and latest_acc is not None and latest_acc > prev_acc and prev_f1 is not None and latest_f1 is not None and latest_f1 < prev_f1:
            accuracy_delta = latest_acc - prev_acc
            f1_delta = latest_f1 - prev_f1
            warnings.append(AnomalyWarning(
                ACCURACY_UP_F1_DOWN,
                f"{profile}: run_id {previous.get('run_id', '-')} -> {latest.get('run_id', '-')} "
                f"accuracy delta {accuracy_delta:+.6g}; f1 delta {f1_delta:+.6g}.",
            ))
        prev_runtime = _finite_float(previous.get("runtime_seconds"))
        latest_runtime = _finite_float(latest.get("runtime_seconds"))
        if prev_runtime is not None and latest_runtime is not None and prev_runtime > 0 and abs(latest_runtime - prev_runtime) / prev_runtime > 0.5:
            percent_delta = ((latest_runtime - prev_runtime) / prev_runtime) * 100.0
            warnings.append(AnomalyWarning(
                RUNTIME_CHANGE,
                f"{profile}: run_id {previous.get('run_id', '-')} -> {latest.get('run_id', '-')} "
                f"runtime_seconds {prev_runtime:g} -> {latest_runtime:g}; percent delta {percent_delta:+.6g}%.",
            ))

    for record in records:
        run_id = record.get("run_id", "-")
        if _is_blank(record.get("dataset_signature")):
            warnings.append(AnomalyWarning(MISSING_DATASET_SIGNATURE, f"{run_id}: missing dataset_signature."))
        if _is_blank(record.get("split_protocol")):
            warnings.append(AnomalyWarning(MISSING_SPLIT_PROTOCOL, f"{run_id}: missing split_protocol."))
        if _is_blank(record.get("best_model")):
            warnings.append(AnomalyWarning(MISSING_BEST_MODEL, f"{run_id}: missing best_model."))
        if include_unknown and str(record.get("train_profile", "")).strip() not in KNOWN_PROFILES:
            warnings.append(AnomalyWarning(UNKNOWN_TRAIN_PROFILE, f"{run_id}: train_profile is unknown or unsupported."))
        if _truthy_report_grade(record) and _finite_float(record.get("holdout_f1_macro")) is None:
            warnings.append(AnomalyWarning(REPORT_GRADE_MISSING_F1, f"{run_id}: report_grade true but holdout_f1_macro is missing."))

    for speed in ("quick", "full"):
        cpu = _latest(selections, f"{speed}_cpu")
        gpu = _latest(selections, f"{speed}_gpu")
        cpu_runtime = _finite_float(cpu.get("runtime_seconds")) if cpu else None
        gpu_runtime = _finite_float(gpu.get("runtime_seconds")) if gpu else None
        if cpu_runtime is not None and gpu_runtime is not None and gpu_runtime > cpu_runtime:
            runtime_delta = gpu_runtime - cpu_runtime
            warnings.append(AnomalyWarning(
                GPU_SLOWER_THAN_CPU,
                f"CPU profile {cpu.get('train_profile', '-')} run_id {cpu.get('run_id', '-')} runtime {cpu_runtime:g}s; "
                f"GPU profile {gpu.get('train_profile', '-')} run_id {gpu.get('run_id', '-')} runtime {gpu_runtime:g}s; "
                f"runtime delta {runtime_delta:+.6g}s.",
            ))

    for device in ("cpu", "gpu"):
        quick = _latest(selections, f"quick_{device}")
        full = _latest(selections, f"full_{device}")
        quick_f1 = _finite_float(quick.get("holdout_f1_macro")) if quick else None
        full_f1 = _finite_float(full.get("holdout_f1_macro")) if full else None
        if quick_f1 is not None and full_f1 is not None and quick_f1 - full_f1 > 0.03:
            f1_delta = quick_f1 - full_f1
            warnings.append(AnomalyWarning(
                QUICK_BEATS_FULL_F1,
                f"Quick profile {quick.get('train_profile', '-')} run_id {quick.get('run_id', '-')} "
                f"holdout_f1_macro {quick_f1:g}; full profile {full.get('train_profile', '-')} "
                f"run_id {full.get('run_id', '-')} holdout_f1_macro {full_f1:g}; "
                f"macro-F1 delta {f1_delta:+.6g}; quick split may be overfitting.",
            ))
    return warnings


def _display(value: Any) -> str:
    if value is None:
        return "-"
    text = str(value).strip()
    return text if text else "-"


def _render_table_header() -> str:
    return "| " + " | ".join(RUN_ROW_COLUMNS) + " |\n| " + " | ".join(["---"] * len(RUN_ROW_COLUMNS)) + " |"


def _render_run_row(record: dict[str, Any] | None) -> str:
    if record is None:
        return "| " + " | ".join(["-"] * len(RUN_ROW_COLUMNS)) + " |"
    return "| " + " | ".join(_display(record.get(column)).replace("|", "/") for column in RUN_ROW_COLUMNS) + " |"


def _render_per_profile_table(title: str, profiles: list[str], selections: dict[str, ProfileSelections], attr: str) -> str:
    lines = [f"## {title}"]
    if attr == "fastest":
        lines.append("Fastest selection excludes smoke/legacy runs with incomplete audit metadata.")
    lines.append(_render_table_header())
    any_row = False
    for profile in profiles:
        selection = selections.get(profile)
        record = getattr(selection, attr) if selection else None
        if record is not None:
            any_row = True
        lines.append(_render_run_row(record))
    if not any_row:
        lines.append("\nNo data available.")
    return "\n".join(lines)


def _find_strict_pair(profile: str, runs: list[dict[str, Any]]) -> tuple[dict[str, Any], dict[str, Any]] | None:
    sorted_runs = sorted(runs, key=_timestamp)
    if len(sorted_runs) < 2:
        return None
    latest = sorted_runs[-1]
    previous = next((run for run in reversed(sorted_runs[:-1]) if classify_comparison(run, latest) == "strict"), None)
    return (previous, latest) if previous else None


def _format_delta(value: Any, suffix: str = "") -> str:
    number = _finite_float(value)
    return "-" if number is None else f"{number:+.6g}{suffix}"


def _pair_holdout_f1_delta(pair: ComparisonPair) -> float | None:
    if pair.left is None or pair.right is None:
        return None
    left_f1 = _finite_float(pair.left.get("holdout_f1_macro"))
    right_f1 = _finite_float(pair.right.get("holdout_f1_macro"))
    if left_f1 is None or right_f1 is None:
        return None
    return right_f1 - left_f1

def _pair_runtime_delta(pair: ComparisonPair) -> float | None:
    if pair.left is None or pair.right is None:
        return None
    left_runtime = _finite_float(pair.left.get("runtime_seconds"))
    right_runtime = _finite_float(pair.right.get("runtime_seconds"))
    if left_runtime is None or right_runtime is None:
        return None
    return right_runtime - left_runtime

def _render_comparison_entry(pair: ComparisonPair, *, focus: str = "both") -> str:
    title = f"### Pair {pair.label}: {pair.left_profile} vs {pair.right_profile}"
    if pair.classification == "no_comparison":
        return f"{title}\n- [{pair.classification}] {pair.description} No comparison available."
    if pair.classification == "incomparable":
        summary = f"- [incomparable] {pair.description} {pair.incomparable_reason}. Not a confirmed improvement."
    elif pair.classification == "contextual":
        if focus == "runtime":
            detail = f"runtime_seconds delta {_format_delta(_pair_runtime_delta(pair), 's')}"
        elif focus == "metric":
            detail = f"holdout_f1_macro delta {_format_delta(_pair_holdout_f1_delta(pair))}"
        else:
            detail = f"holdout_f1_macro delta {_format_delta(_pair_holdout_f1_delta(pair))}; runtime_seconds delta {_format_delta(_pair_runtime_delta(pair), 's')}"
        summary = f"- [contextual] {pair.description} {detail}. Not a confirmed improvement."
    else:
        if focus == "runtime":
            detail = f"runtime_seconds delta {_format_delta(_pair_runtime_delta(pair), 's')}"
        elif focus == "metric":
            detail = f"holdout_f1_macro delta {_format_delta(_pair_holdout_f1_delta(pair))}"
        else:
            detail = f"holdout_f1_macro delta {_format_delta(_pair_holdout_f1_delta(pair))}; runtime_seconds delta {_format_delta(_pair_runtime_delta(pair), 's')}"
        summary = f"- [strict] {pair.description} {detail}."
    return f"{title}\n{summary}\n{_render_table_header()}\n{_render_run_row(pair.left)}\n{_render_run_row(pair.right)}"

def _render_pair_comparison_section(title: str, pairs: list[ComparisonPair], *, focus: str) -> str:
    lines = [f"## {title}"]
    if not pairs:
        lines.append("No data available.")
    else:
        lines.extend(_render_comparison_entry(pair, focus=focus) for pair in pairs)
    return "\n".join(lines)


def _render_strict_section(profiles: list[str], grouped: dict[str, list[dict[str, Any]]]) -> str:
    lines = ["## Strict Comparisons"]
    found = False
    for profile in profiles:
        pair = _find_strict_pair(profile, grouped.get(profile, []))
        lines.append(f"### {profile}")
        if not pair:
            lines.append("-")
            continue
        found = True
        comparison = compare_two_runs(pair[0], pair[1])
        lines.append(f"- [strict] Latest strict comparable pair. Metric delta {_format_delta(comparison.get('metric_delta'))}; runtime delta {_format_delta(comparison.get('runtime_delta'), 's')}.")
        lines.append(_render_table_header())
        lines.append(_render_run_row(pair[0]))
        lines.append(_render_run_row(pair[1]))
    if not found:
        lines.append("No data available.")
    return "\n".join(lines)


def _render_anomaly_section(warnings: list[AnomalyWarning]) -> str:
    lines = ["## Anomaly Warnings"]
    if not warnings:
        lines.append("No anomalies detected.")
    else:
        lines.extend(f"- `{warning.code}`: {warning.message}" for warning in warnings)
    return "\n".join(lines)


def _profiles_in_scope(selected_profiles: Iterable[str] | None, include_unknown: bool) -> list[str]:
    profiles = list(selected_profiles or KNOWN_PROFILES)
    if include_unknown:
        profiles.append("unknown")
    return profiles


def render_report(
    *,
    records: list[dict[str, Any]],
    grouped: dict[str, list[dict[str, Any]]],
    selections: dict[str, ProfileSelections],
    pairs: list[ComparisonPair],
    anomalies: list[AnomalyWarning],
    output_path: Path,
    generated: str,
    profiles: list[str],
) -> str:
    report_candidates = [selection.latest_report_grade for selection in selections.values() if selection.latest_report_grade]
    lines = [
        "# Train Profile Comparison Report",
        "",
        f"- Generated: {generated}",
        f"- Output: {output_path.as_posix()}",
        f"- Profiles in scope: {', '.join(profiles) if profiles else '-'}",
        "- Source/read-only: Reads Phase 1 run history via load_run_history; writes only this Markdown report.",
        "",
        "## Summary",
        f"- Runs in scope: {len(records)}",
        f"- Profiles with data: {', '.join(sorted(grouped)) if grouped else '-'}",
        f"- Anomaly warnings: {len(anomalies)}",
        "",
        _render_per_profile_table("Latest Run Per Profile", profiles, selections, "latest"),
        "",
        _render_per_profile_table("Best Run Per Profile", profiles, selections, "best"),
        "",
        _render_per_profile_table("Fastest Run Per Profile", profiles, selections, "fastest"),
        "",
        _render_pair_comparison_section("Runtime Comparison", pairs, focus="runtime"),
    ]
    lines.extend(["", _render_pair_comparison_section("Metric Comparison", pairs, focus="metric")])
    lines.extend(["", _render_strict_section(profiles, grouped), "", "## Contextual Cross-Profile Comparisons"])
    lines.extend(_render_comparison_entry(pair) for pair in pairs)
    lines.extend(["", _render_anomaly_section(anomalies), "", "## Report-Grade Candidates"])
    if report_candidates:
        lines.append(_render_table_header())
        lines.extend(_render_run_row(row) for row in report_candidates)
    else:
        lines.append("-")
    lines.extend([
        "",
        "## Notes for Academic Report",
        "- Treat strict comparisons as the only confirmed like-for-like evidence.",
        "- Treat contextual comparisons as descriptive checks only, not confirmed claims.",
        "- Old smoke/legacy anomaly warnings with incomplete audit metadata should not be interpreted as failures of the new 2903bab web training runs.",
        "- Investigate anomalies before quoting metrics in the academic report." if anomalies else "- No anomalies detected in the current scope.",
        "",
        "## Next Recommended Experiments",
        "- Re-run missing profiles under the same dataset signature and split protocol." if any(selection.latest is None for selection in selections.values()) else "- Repeat report-grade candidates to confirm stability.",
    ])
    return "\n".join(lines) + "\n"


def resolve_output_path(*, cli_output: str | None, today: str, project_root: Path) -> Path:
    if cli_output:
        candidate = Path(cli_output)
        if not candidate.is_absolute():
            candidate = project_root / candidate
    else:
        candidate = project_root / "reports" / "experiment_logs" / f"{today}_train_profile_comparison.md"
    if candidate.suffix != ".md":
        raise ValueError(f"Output path must end in .md: {candidate}")
    if not candidate.exists():
        return candidate
    stem = candidate.with_suffix("")
    for suffix in range(2, 1025):
        suffixed = stem.with_name(f"{stem.name}_{suffix}").with_suffix(".md")
        if not suffixed.exists():
            return suffixed
    raise RuntimeError("Could not find available report output path before suffix 1024.")


def main(argv: list[str] | None = None, *, project_root: Path | None = None, today: str | None = None) -> int:
    args = parse_args(argv)
    root = Path(project_root) if project_root is not None else Path(__file__).resolve().parents[2]
    today_value = today or datetime.now().strftime("%Y-%m-%d")
    records = load_run_history(root, limit=None)
    filtered = filter_records(records, selected_profiles=args.profile, include_unknown=args.include_unknown)
    grouped = group_by_profile(filtered)
    profiles = _profiles_in_scope(args.profile, args.include_unknown)
    selections = {profile: select_per_profile(profile, grouped.get(profile, []), latest_only=args.latest_only) for profile in profiles}
    pairs = build_required_pairs(selections)
    anomalies = detect_anomalies(filtered, grouped, selections, include_unknown=args.include_unknown)
    output_path = resolve_output_path(cli_output=args.output, today=today_value, project_root=root)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    report = render_report(
        records=filtered,
        grouped=grouped,
        selections=selections,
        pairs=pairs,
        anomalies=anomalies,
        output_path=output_path,
        generated=datetime.now().isoformat(timespec="seconds"),
        profiles=profiles,
    )
    output_path.write_text(report, encoding="utf-8")
    print(output_path.as_posix())
    return 0


if __name__ == "__main__":
    sys.exit(main())
