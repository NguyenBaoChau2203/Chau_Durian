"""Inventory large project artifacts and write a lightweight catalog.

This script does not upload files. It records local path, size, checksum,
tracking state, and recommended storage handling so GitHub can stay light while
large datasets remain restorable by the team.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import subprocess
from dataclasses import dataclass
from pathlib import Path

DEFAULT_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_OUTPUT = Path("data/artifacts/artifact_catalog.csv")
SCAN_DIRS = ("data", "models", "archive", "reports", "experiments")
SIZE_THRESHOLD_MB = 25
GITHUB_WARNING_MB = 50
GITHUB_HARD_LIMIT_MB = 100


@dataclass(frozen=True)
class ArtifactRecord:
    artifact_id: str
    role: str
    local_path: str
    size_bytes: int
    size_mb: float
    sha256: str
    git_tracked: bool
    github_status: str
    privacy_level: str
    storage_backend: str
    storage_uri: str
    restore_action: str
    notes: str


def run_git(root: Path, args: list[str]) -> str:
    try:
        result = subprocess.run(
            ["git", *args],
            cwd=root,
            check=True,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
    except (subprocess.CalledProcessError, FileNotFoundError):
        return ""
    return result.stdout.strip()


def tracked_paths(root: Path) -> set[str]:
    output = run_git(root, ["ls-files"])
    return {line.replace("\\", "/") for line in output.splitlines() if line.strip()}


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def classify(path: Path) -> str:
    normalized = path.as_posix().lower()
    suffix = path.suffix.lower()
    if normalized.startswith("data/raw/"):
        return "raw-data"
    if normalized.startswith("data/processed/") or normalized.startswith("data/processed/"):
        return "processed-data"
    if normalized.startswith("models/") or suffix in {".pkl", ".joblib"}:
        return "model-artifact"
    if normalized.startswith("archive/") or suffix in {".zip", ".rar", ".7z"}:
        return "archive"
    if normalized.startswith("reports/"):
        return "report-artifact"
    if normalized.startswith("experiments/"):
        return "experiment-artifact"
    return "project-artifact"


def github_status(size_mb: float) -> str:
    if size_mb >= GITHUB_HARD_LIMIT_MB:
        return "blocked-over-100mb"
    if size_mb >= GITHUB_WARNING_MB:
        return "warning-over-50mb"
    return "ok-under-50mb"


def artifact_id_for(path: Path) -> str:
    stem = path.as_posix().lower()
    for char in "/\\ ._()[]":
        stem = stem.replace(char, "-")
    stem = "-".join(part for part in stem.split("-") if part)
    return stem[:120]


def recommended_backend(role: str, tracked: bool, status: str) -> tuple[str, str, str]:
    if status == "blocked-over-100mb":
        return (
            "artifact-storage-required",
            "store outside Git before push; use DVC remote or private shared drive",
            "Required: remove from normal Git history and keep checksum in catalog.",
        )
    if role in {"raw-data", "processed-data", "archive", "model-artifact"} and status == "warning-over-50mb":
        return (
            "artifact-storage-recommended",
            "move to DVC remote or private shared drive in next cleanup",
            "GitHub currently accepts this file, but clone/push size will keep growing.",
        )
    if role == "report-artifact":
        return (
            "git-ok-if-small",
            "keep in Git if report artifact remains below threshold",
            "Report figures are useful in Git when small enough.",
        )
    return (
        "git-ok-for-now" if tracked else "local-or-storage",
        "keep in Git only while below threshold" if tracked else "record external location if needed",
        "No immediate migration required.",
    )


def iter_candidate_files(root: Path) -> list[Path]:
    files: list[Path] = []
    threshold = SIZE_THRESHOLD_MB * 1024 * 1024
    for folder in SCAN_DIRS:
        base = root / folder
        if not base.exists():
            continue
        for path in base.rglob("*"):
            if path.is_file() and path.stat().st_size >= threshold:
                files.append(path)
    return sorted(files, key=lambda item: item.stat().st_size, reverse=True)


def build_records(root: Path) -> list[ArtifactRecord]:
    tracked = tracked_paths(root)
    records: list[ArtifactRecord] = []
    for path in iter_candidate_files(root):
        rel = path.relative_to(root).as_posix()
        size_bytes = path.stat().st_size
        size_mb = round(size_bytes / 1024 / 1024, 2)
        role = classify(Path(rel))
        is_tracked = rel in tracked
        status = github_status(size_mb)
        backend, restore_action, notes = recommended_backend(role, is_tracked, status)
        records.append(
            ArtifactRecord(
                artifact_id=artifact_id_for(Path(rel)),
                role=role,
                local_path=rel,
                size_bytes=size_bytes,
                size_mb=size_mb,
                sha256=sha256_file(path),
                git_tracked=is_tracked,
                github_status=status,
                privacy_level="private-team-until-approved",
                storage_backend=backend,
                storage_uri="TODO",
                restore_action=restore_action,
                notes=notes,
            )
        )
    return records


def write_catalog(root: Path, output: Path, records: list[ArtifactRecord]) -> Path:
    output_path = output if output.is_absolute() else root / output
    output_path.parent.mkdir(parents=True, exist_ok=True)
    fieldnames = list(ArtifactRecord.__dataclass_fields__.keys())
    with output_path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        for record in records:
            writer.writerow(record.__dict__)
    return output_path


def main() -> int:
    parser = argparse.ArgumentParser(description="Inventory large project artifacts.")
    parser.add_argument("--root", type=Path, default=DEFAULT_ROOT)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    args = parser.parse_args()

    root = args.root.resolve()
    records = build_records(root)
    output_path = write_catalog(root, args.output, records)
    over_50 = sum(1 for record in records if record.github_status == "warning-over-50mb")
    over_100 = sum(1 for record in records if record.github_status == "blocked-over-100mb")
    print(f"Wrote {len(records)} artifact records to {output_path}")
    print(f"GitHub warning files (>50 MB): {over_50}")
    print(f"GitHub blocked files (>100 MB): {over_100}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
