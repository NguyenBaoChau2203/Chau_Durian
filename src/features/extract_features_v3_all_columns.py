"""
Extract v3 features from every signal column in the raw CSV files.

This script fixes the v2 limitation where only the first CSV column was read.
Each CSV column is treated as one source signal, the first three rows are
skipped only when they match the known metadata/label structure, and each
2048-sample window keeps source metadata for leakage-aware evaluation. When a
source metadata CSV is provided, fruit_id is used as the group_id; otherwise
group_id falls back to source_file + source_column.
"""

from __future__ import annotations

import argparse
import csv
from dataclasses import dataclass
from pathlib import Path
from typing import Mapping

import numpy as np
import pandas as pd

try:
    from extract_features_advanced import extract_window_features
except ImportError:  # pragma: no cover - useful when run as a module
    from src.features.extract_features_advanced import extract_window_features


PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = PROJECT_ROOT / "data"
RAW_DIR = DATA_DIR / "raw"
PROCESSED_DIR = DATA_DIR / "processed"

WINDOW_SIZE = 2048
WAVELET = "db2"
MAX_LEVEL = 3
CLIP_MIN = -32768
CLIP_MAX = 32767

LABEL_CONFIG = {
    "unripe": {"raw_label": "U", "label": 0},
    "ripe": {"raw_label": "R", "label": 1},
    "mid_ripe": {"raw_label": "M", "label": 2},
}
RAW_LABEL_TO_LABEL = {
    config["raw_label"]: config["label"] for config in LABEL_CONFIG.values()
}
VALID_RAW_LABELS = set(RAW_LABEL_TO_LABEL)

METADATA_COLUMNS = [
    "source_file",
    "source_column",
    "raw_label",
    "label",
    "window_id",
    "start_sample",
    "end_sample",
    "group_id",
    "clip_count",
    "clip_ratio",
]

SOURCE_METADATA_COLUMNS = [
    "fruit_id",
    "durian_variety",
    "label_status",
    "collection_date",
    "device",
    "tap_position",
    "tap_count",
    "tapper",
    "collection_conditions",
    "collection_session_id",
    "notes",
]
OPTIONAL_SOURCE_METADATA_COLUMNS = ["group_id_basis", *SOURCE_METADATA_COLUMNS]


@dataclass(frozen=True)
class CsvStructure:
    has_metadata_label_preamble: bool
    metadata_row_count: int
    metadata_row_numbers: str
    label_row_number: int | None
    label_values_seen: str
    column_raw_labels: list[str]


SourceMetadata = dict[tuple[str, int], dict[str, str]]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Extract v3 all-column durian features.",
    )
    parser.add_argument(
        "--source-metadata",
        type=Path,
        default=None,
        help=(
            "Optional CSV keyed by source_file and source_column. If fruit_id is "
            "present for a source, fruit_id becomes group_id; otherwise the "
            "script falls back to source_file + source_column."
        ),
    )
    parser.add_argument(
        "--include-source-metadata-columns",
        action="store_true",
        help=(
            "When used with --source-metadata, also write fruit_id and collection "
            "metadata columns to the feature CSV. By default, source metadata is "
            "used only to choose group_id so existing v4 scripts still see the "
            "same 69 feature columns."
        ),
    )
    return parser.parse_args()


def is_float(value: str) -> bool:
    try:
        float(value)
        return True
    except (TypeError, ValueError):
        return False


def relative_path(path: Path) -> str:
    return path.relative_to(PROJECT_ROOT).as_posix()


def normalize_cell(value: object) -> str:
    if value is None or pd.isna(value):
        return ""
    return str(value).strip()


def normalize_source_file(value: object) -> str:
    text = normalize_cell(value).replace("\\", "/")
    if not text:
        return ""

    path = Path(text)
    if path.is_absolute():
        try:
            return path.resolve().relative_to(PROJECT_ROOT).as_posix()
        except ValueError:
            return path.as_posix()

    return text.lstrip("./")


def normalize_source_column(value: object) -> int:
    text = normalize_cell(value)
    if text.lower().startswith("col_"):
        text = text[4:]
    return int(float(text))


def fallback_group_id(source_file: str, column_index: int) -> str:
    return f"{source_file}::col_{column_index:03d}"


def load_source_metadata(metadata_path: Path | None) -> SourceMetadata:
    if metadata_path is None:
        return {}

    if not metadata_path.is_absolute():
        metadata_path = PROJECT_ROOT / metadata_path

    if not metadata_path.exists():
        raise FileNotFoundError(f"Source metadata file not found: {metadata_path}")

    metadata_df = pd.read_csv(metadata_path, dtype=str, keep_default_na=False)
    required_columns = {"source_file", "source_column"}
    missing_required = sorted(required_columns.difference(metadata_df.columns))
    if missing_required:
        raise RuntimeError(
            f"Source metadata is missing required columns: {missing_required}"
        )

    for column in SOURCE_METADATA_COLUMNS:
        if column not in metadata_df.columns:
            metadata_df[column] = ""

    metadata: SourceMetadata = {}
    duplicate_keys: list[str] = []
    for row_number, row in metadata_df.iterrows():
        source_file = normalize_source_file(row["source_file"])
        source_column_text = normalize_cell(row["source_column"])
        if not source_file and not source_column_text:
            continue
        if not source_file or not source_column_text:
            raise RuntimeError(
                "Source metadata rows must include both source_file and "
                f"source_column. Bad row number: {row_number + 2}"
            )

        try:
            source_column = normalize_source_column(source_column_text)
        except ValueError as exc:
            raise RuntimeError(
                f"Invalid source_column in source metadata row {row_number + 2}: "
                f"{source_column_text!r}"
            ) from exc

        key = (source_file, source_column)
        if key in metadata:
            duplicate_keys.append(f"{source_file}::col_{source_column:03d}")
            continue

        metadata[key] = {
            column: normalize_cell(row.get(column, ""))
            for column in SOURCE_METADATA_COLUMNS
        }

    if duplicate_keys:
        preview = ", ".join(sorted(duplicate_keys)[:5])
        raise RuntimeError(
            "Duplicate source metadata rows for source_file + source_column: "
            f"{preview}"
        )

    return metadata


def resolve_group_id(
    source_metadata: Mapping[tuple[str, int], dict[str, str]],
    source_file: str,
    column_index: int,
) -> tuple[str, str, dict[str, str]]:
    metadata = source_metadata.get((source_file, column_index), {})
    fruit_id = normalize_cell(metadata.get("fruit_id", ""))
    if fruit_id:
        return fruit_id, "fruit_id", metadata
    return fallback_group_id(source_file, column_index), "source_file+source_column", metadata


def detect_csv_structure(file_path: Path) -> CsvStructure:
    with file_path.open("r", newline="", encoding="utf-8-sig") as handle:
        reader = csv.reader(handle)
        first_rows = [row for _, row in zip(range(3), reader)]

    if len(first_rows) < 3:
        return CsvStructure(False, 0, "", None, "", [])

    widths = [len(row) for row in first_rows]
    same_width = len(set(widths)) == 1 and widths[0] > 0
    metadata_rows_are_numeric = all(
        all(is_float(cell.strip()) for cell in row) for row in first_rows[:2]
    )
    labels = [cell.strip() for cell in first_rows[2]]
    label_set = set(labels)
    label_row_is_valid = bool(label_set) and label_set.issubset(VALID_RAW_LABELS)

    has_preamble = same_width and metadata_rows_are_numeric and label_row_is_valid
    if not has_preamble:
        return CsvStructure(False, 0, "", None, "", [])

    return CsvStructure(
        has_metadata_label_preamble=True,
        metadata_row_count=2,
        metadata_row_numbers="1-2",
        label_row_number=3,
        label_values_seen="|".join(sorted(label_set)),
        column_raw_labels=labels,
    )


def read_signal_frame(file_path: Path, structure: CsvStructure) -> pd.DataFrame:
    skip_rows = 3 if structure.has_metadata_label_preamble else 0
    try:
        return pd.read_csv(
            file_path,
            header=None,
            skiprows=skip_rows,
            dtype=np.float64,
            low_memory=False,
        )
    except ValueError:
        raw_df = pd.read_csv(
            file_path,
            header=None,
            skiprows=skip_rows,
            low_memory=False,
        )
        return raw_df.apply(pd.to_numeric, errors="coerce")


def summarize_inventory(
    file_path: Path,
    class_dir: str,
    structure: CsvStructure,
    signal_df: pd.DataFrame,
) -> dict[str, object]:
    expected_raw_label = LABEL_CONFIG[class_dir]["raw_label"]
    sample_counts = signal_df.notna().sum(axis=0).to_numpy(dtype=np.int64)
    valid_signal_mask = sample_counts > 0
    n_columns = int(signal_df.shape[1])
    actual_signal_count = int(valid_signal_mask.sum())
    expected_windows_by_column = sample_counts // WINDOW_SIZE

    clip_neg_count = int((signal_df == CLIP_MIN).sum().sum())
    clip_pos_count = int((signal_df == CLIP_MAX).sum().sum())
    clip_count = clip_neg_count + clip_pos_count
    total_numeric_samples = int(sample_counts.sum())
    clip_ratio = clip_count / total_numeric_samples if total_numeric_samples else 0.0

    labels_seen = structure.label_values_seen
    structure_ok = (
        structure.has_metadata_label_preamble
        and labels_seen == expected_raw_label
        and actual_signal_count == n_columns
        and total_numeric_samples > 0
    )

    if sample_counts.size and int(sample_counts.min()) == int(sample_counts.max()):
        n_samples_per_column: int | str = int(sample_counts[0])
    else:
        n_samples_per_column = f"{int(sample_counts.min())}-{int(sample_counts.max())}"

    if (
        expected_windows_by_column.size
        and int(expected_windows_by_column.min()) == int(expected_windows_by_column.max())
    ):
        windows_per_signal: int | str = int(expected_windows_by_column[0])
    else:
        windows_per_signal = (
            f"{int(expected_windows_by_column.min())}-"
            f"{int(expected_windows_by_column.max())}"
        )

    leftover_by_column = sample_counts % WINDOW_SIZE
    if (
        leftover_by_column.size
        and int(leftover_by_column.min()) == int(leftover_by_column.max())
    ):
        leftover_samples: int | str = int(leftover_by_column[0])
    else:
        leftover_samples = (
            f"{int(leftover_by_column.min())}-{int(leftover_by_column.max())}"
        )

    return {
        "source_file": relative_path(file_path),
        "class_dir": class_dir,
        "expected_raw_label": expected_raw_label,
        "file_name": file_path.name,
        "file_size_bytes": file_path.stat().st_size,
        "total_rows": int(signal_df.shape[0] + (3 if structure.has_metadata_label_preamble else 0)),
        "n_columns": n_columns,
        "metadata_row_count": structure.metadata_row_count,
        "metadata_row_numbers": structure.metadata_row_numbers,
        "label_row_number": structure.label_row_number or "",
        "raw_label": labels_seen,
        "label_values_seen": labels_seen,
        "actual_signal_count": actual_signal_count,
        "n_samples_per_column": n_samples_per_column,
        "total_numeric_samples": total_numeric_samples,
        "expected_windows_per_signal": windows_per_signal,
        "expected_windows": int(expected_windows_by_column.sum()),
        "leftover_samples_per_signal": leftover_samples,
        "clip_neg32768_count": clip_neg_count,
        "clip_pos32767_count": clip_pos_count,
        "clip_count": clip_count,
        "clip_ratio": clip_ratio,
        "skip_first_3_rows": "yes" if structure.has_metadata_label_preamble else "no",
        "structure_ok": "yes" if structure_ok else "no",
    }


def get_column_raw_label(
    class_dir: str,
    column_index: int,
    structure: CsvStructure,
) -> str:
    if (
        structure.has_metadata_label_preamble
        and column_index < len(structure.column_raw_labels)
    ):
        return structure.column_raw_labels[column_index]
    return LABEL_CONFIG[class_dir]["raw_label"]


def clean_feature_values(features: dict[str, object]) -> dict[str, float]:
    cleaned = {}
    for name, value in features.items():
        cleaned[name] = float(np.nan_to_num(value, nan=0.0, posinf=0.0, neginf=0.0))
    return cleaned


def extract_file_features(
    writer: csv.DictWriter,
    file_path: Path,
    class_dir: str,
    structure: CsvStructure,
    signal_df: pd.DataFrame,
    feature_columns: list[str],
    source_metadata: Mapping[tuple[str, int], dict[str, str]],
    optional_metadata_columns: list[str],
) -> int:
    source_file = relative_path(file_path)
    rows_written = 0

    for column_index in range(signal_df.shape[1]):
        raw_label = get_column_raw_label(class_dir, column_index, structure)
        label = RAW_LABEL_TO_LABEL.get(raw_label, LABEL_CONFIG[class_dir]["label"])
        signal = signal_df.iloc[:, column_index].dropna().to_numpy(dtype=np.float64).copy()
        n_windows = len(signal) // WINDOW_SIZE
        group_id, group_id_basis, column_metadata = resolve_group_id(
            source_metadata,
            source_file,
            column_index,
        )

        for window_id in range(n_windows):
            start_sample = window_id * WINDOW_SIZE
            end_sample = start_sample + WINDOW_SIZE
            window = signal[start_sample:end_sample].copy()
            clip_count = int(((window == CLIP_MIN) | (window == CLIP_MAX)).sum())
            clip_ratio = clip_count / WINDOW_SIZE

            features = clean_feature_values(
                extract_window_features(window, wavelet=WAVELET, max_level=MAX_LEVEL)
            )
            if len(features) != len(feature_columns):
                raise RuntimeError(
                    f"Unexpected feature count for {source_file} column "
                    f"{column_index}: {len(features)}"
                )

            row = {
                "source_file": source_file,
                "source_column": column_index,
                "raw_label": raw_label,
                "label": label,
                "window_id": window_id,
                "start_sample": start_sample,
                "end_sample": end_sample,
                "group_id": group_id,
                "clip_count": clip_count,
                "clip_ratio": clip_ratio,
            }
            if optional_metadata_columns:
                row["group_id_basis"] = group_id_basis
                for column in SOURCE_METADATA_COLUMNS:
                    row[column] = column_metadata.get(column, "")

            row.update({name: features[name] for name in feature_columns})
            writer.writerow(row)
            rows_written += 1

    return rows_written


def main() -> None:
    args = parse_args()
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    source_metadata = load_source_metadata(args.source_metadata)
    optional_metadata_columns = (
        OPTIONAL_SOURCE_METADATA_COLUMNS
        if args.source_metadata is not None and args.include_source_metadata_columns
        else []
    )

    inventory_path = PROCESSED_DIR / "raw_inventory_v3.csv"
    feature_path = PROCESSED_DIR / "durian_features_v3_all_columns.csv"
    inventory_tmp_path = inventory_path.with_suffix(".tmp.csv")
    feature_tmp_path = feature_path.with_suffix(".tmp.csv")

    feature_columns = list(
        extract_window_features(
            np.zeros(WINDOW_SIZE, dtype=np.float64),
            wavelet=WAVELET,
            max_level=MAX_LEVEL,
        ).keys()
    )
    if len(feature_columns) != 69:
        raise RuntimeError(f"Expected 69 advanced features, found {len(feature_columns)}")

    inventory_rows: list[dict[str, object]] = []
    total_feature_rows = 0

    print("=" * 72)
    print("V3 all-column feature extraction")
    print("=" * 72)
    print(f"Raw data       : {RAW_DIR}")
    print(f"Inventory out  : {inventory_path}")
    print(f"Feature out    : {feature_path}")
    print(f"Window size    : {WINDOW_SIZE}")
    print(f"Features/window: {len(feature_columns)}")
    if args.source_metadata is not None:
        print(f"Source metadata: {args.source_metadata}")
        print(f"Metadata rows  : {len(source_metadata)}")
        print("Group rule     : fruit_id when present, else source_file + source_column")
    else:
        print("Group rule     : source_file + source_column")
    print("=" * 72)

    with feature_tmp_path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(
            handle,
            fieldnames=METADATA_COLUMNS + optional_metadata_columns + feature_columns,
        )
        writer.writeheader()

        for class_dir in LABEL_CONFIG:
            folder_path = RAW_DIR / class_dir
            if not folder_path.exists():
                print(f"[warn] Missing raw folder: {folder_path}")
                continue

            csv_files = sorted(folder_path.glob("*.csv"))
            print(f"\n[{class_dir}] {len(csv_files)} file(s)")

            for file_path in csv_files:
                structure = detect_csv_structure(file_path)
                signal_df = read_signal_frame(file_path, structure)
                inventory_row = summarize_inventory(
                    file_path=file_path,
                    class_dir=class_dir,
                    structure=structure,
                    signal_df=signal_df,
                )
                inventory_rows.append(inventory_row)

                rows_written = extract_file_features(
                    writer=writer,
                    file_path=file_path,
                    class_dir=class_dir,
                    structure=structure,
                    signal_df=signal_df,
                    feature_columns=feature_columns,
                    source_metadata=source_metadata,
                    optional_metadata_columns=optional_metadata_columns,
                )
                total_feature_rows += rows_written

                print(
                    "  "
                    f"{file_path.name}: "
                    f"{inventory_row['actual_signal_count']} signals, "
                    f"{inventory_row['expected_windows']} expected windows, "
                    f"{rows_written} feature rows, "
                    f"clip_ratio={inventory_row['clip_ratio']:.6f}"
                )

    pd.DataFrame(inventory_rows).to_csv(inventory_tmp_path, index=False)
    inventory_tmp_path.replace(inventory_path)
    feature_tmp_path.replace(feature_path)

    inventory_df = pd.DataFrame(inventory_rows)
    print("\n" + "=" * 72)
    print("Extraction summary")
    print("=" * 72)
    print(f"CSV files inventoried : {len(inventory_df)}")
    print(f"Signals inventoried   : {int(inventory_df['actual_signal_count'].sum())}")
    print(f"Expected windows      : {int(inventory_df['expected_windows'].sum())}")
    print(f"Feature rows written  : {total_feature_rows}")
    print(f"Total clip count      : {int(inventory_df['clip_count'].sum())}")
    total_samples = int(inventory_df["total_numeric_samples"].sum())
    total_clip_ratio = (
        int(inventory_df["clip_count"].sum()) / total_samples if total_samples else 0.0
    )
    print(f"Overall clip ratio    : {total_clip_ratio:.6f}")
    print("\nLabel distribution by feature rows:")
    feature_counts = pd.read_csv(feature_path, usecols=["label"]).value_counts().sort_index()
    for (label,), count in feature_counts.items():
        print(f"  label {label}: {count}")
    print("=" * 72)


if __name__ == "__main__":
    main()
