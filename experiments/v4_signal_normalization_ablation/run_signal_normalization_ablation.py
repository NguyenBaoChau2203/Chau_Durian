"""
Run v4 ablation for signal-level normalization and scale-dependent features.

The experiment checks whether the model relies on recording amplitude, gain, or
knocking force instead of ripeness. All reported metrics use group-level
cross-validation with the group_id stored in the v3 feature file.
"""

from __future__ import annotations

import gc
import json
import subprocess
import sys
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from time import perf_counter
from typing import Callable

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.base import clone
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    accuracy_score,
    balanced_accuracy_score,
    classification_report,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
)
from sklearn.model_selection import GroupKFold, StratifiedGroupKFold


PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.features.extract_features_v3_all_columns import (  # noqa: E402
    CLIP_MAX,
    CLIP_MIN,
    LABEL_CONFIG,
    MAX_LEVEL,
    METADATA_COLUMNS as BASE_METADATA_COLUMNS,
    OPTIONAL_SOURCE_METADATA_COLUMNS,
    RAW_DIR,
    RAW_LABEL_TO_LABEL,
    WAVELET,
    WINDOW_SIZE,
    clean_feature_values,
    detect_csv_structure,
    get_column_raw_label,
    read_signal_frame,
    relative_path,
)
from src.features.extract_features_advanced import extract_window_features  # noqa: E402


EXPERIMENT_DIR = PROJECT_ROOT / "experiments" / "v4_signal_normalization_ablation"
BASE_FEATURE_PATH = PROJECT_ROOT / "data" / "processed" / "durian_features_v3_all_columns.csv"
RANDOM_STATE = 42
N_SPLITS = 5
LABEL_ORDER = [0, 1, 2]
LABEL_NAMES = {0: "Xanh", 1: "Chin", 2: "Vua"}
TARGET_NAMES = [LABEL_NAMES[label] for label in LABEL_ORDER]
PRIMARY_RESULT_CONFIG = "01_original_full"
SECONDARY_METRICS = [
    "accuracy_mean",
    "balanced_accuracy_mean",
    "precision_macro_mean",
    "recall_macro_mean",
    "f1_macro_std",
    "confusion_matrix",
]

SCALE_DEPENDENT_SUFFIXES = (
    "_Mean",
    "_Variance",
    "_StdDev",
    "_Max",
    "_Min",
    "_Median",
    "_Energy",
    "_RMS",
    "_PeakToPeak",
    "_MAD",
    "_IQR",
)
RAW_SCALE_DEPENDENT_FEATURES = {"Raw_Energy", "Raw_RMS"}
DERIVED_METADATA_COLUMNS = [
    "label_name",
    "window_sample_count",
    "clip_severity",
    "has_any_clip",
    "high_clip_gt_5pct",
]
METADATA_COLUMNS = list(BASE_METADATA_COLUMNS)
METADATA_EXCLUDED_FROM_X = list(
    dict.fromkeys(
        [
            *BASE_METADATA_COLUMNS,
            *OPTIONAL_SOURCE_METADATA_COLUMNS,
            *DERIVED_METADATA_COLUMNS,
        ]
    )
)


@dataclass(frozen=True)
class AblationConfig:
    name: str
    display_name: str
    source: str
    transform: str | None
    drop_scale_dependent: bool
    description: str


CONFIGS = [
    AblationConfig(
        name="01_original_full",
        display_name="Original full features",
        source="cached_v3_features",
        transform=None,
        drop_scale_dependent=False,
        description="Feature v3 goc day du, khong bien doi tin hieu truoc trich feature.",
    ),
    AblationConfig(
        name="02_remove_dc",
        display_name="Remove DC before features",
        source="raw_signal_reextract",
        transform="remove_dc",
        drop_scale_dependent=False,
        description="Tru mean cua tung window truoc khi trich feature.",
    ),
    AblationConfig(
        name="03_rms_normalized",
        display_name="RMS normalization",
        source="raw_signal_reextract",
        transform="rms_normalize",
        drop_scale_dependent=False,
        description="Chia tung window cho RMS cua chinh window truoc khi trich feature.",
    ),
    AblationConfig(
        name="04_peak_normalized",
        display_name="Peak normalization",
        source="raw_signal_reextract",
        transform="peak_normalize",
        drop_scale_dependent=False,
        description="Chia tung window cho peak abs cua chinh window truoc khi trich feature.",
    ),
    AblationConfig(
        name="05_drop_scale_dependent_features",
        display_name="Drop scale-dependent features",
        source="cached_v3_features",
        transform=None,
        drop_scale_dependent=True,
        description=(
            "Dung feature v3 goc nhung bo energy/RMS va cac thong ke bien do "
            "tuyet doi nhu mean, variance, std, max, min, median, peak-to-peak, MAD, IQR."
        ),
    ),
]


def expected_v3_feature_columns() -> list[str]:
    feature_names = list(
        extract_window_features(
            np.zeros(WINDOW_SIZE, dtype=np.float64),
            wavelet=WAVELET,
            max_level=MAX_LEVEL,
        ).keys()
    )
    if len(feature_names) != 69:
        raise RuntimeError(f"Expected 69 advanced v3 features, found {len(feature_names)}")
    return feature_names


EXPECTED_V3_FEATURE_COLUMNS = expected_v3_feature_columns()


def metadata_columns_present(df: pd.DataFrame) -> list[str]:
    return [col for col in METADATA_EXCLUDED_FROM_X if col in df.columns]


def validate_and_select_feature_columns(df: pd.DataFrame) -> tuple[pd.DataFrame, list[str]]:
    duplicate_columns = df.columns[df.columns.duplicated()].tolist()
    if duplicate_columns:
        raise RuntimeError(f"Duplicate columns in feature file: {duplicate_columns[:10]}")

    excluded = set(METADATA_EXCLUDED_FROM_X)
    expected = set(EXPECTED_V3_FEATURE_COLUMNS)
    missing_features = [col for col in EXPECTED_V3_FEATURE_COLUMNS if col not in df.columns]
    if missing_features:
        raise RuntimeError(
            "Missing expected v3 feature columns: "
            f"{missing_features[:10]}"
            + ("..." if len(missing_features) > 10 else "")
        )

    unexpected_columns = [
        col for col in df.columns if col not in excluded and col not in expected
    ]
    if unexpected_columns:
        raise RuntimeError(
            "Unexpected non-metadata columns in feature file: "
            f"{unexpected_columns[:10]}"
            + ("..." if len(unexpected_columns) > 10 else "")
            + ". Update the explicit metadata exclusion list or v3 feature schema "
            "before training."
        )

    feature_columns = list(EXPECTED_V3_FEATURE_COLUMNS)
    converted_features = pd.DataFrame(index=df.index)
    non_numeric: dict[str, object] = {}
    for col in feature_columns:
        converted = pd.to_numeric(df[col], errors="coerce")
        invalid_mask = df[col].notna() & converted.isna()
        if invalid_mask.any():
            first_bad_index = invalid_mask[invalid_mask].index[0]
            non_numeric[col] = df.at[first_bad_index, col]
        converted_features[col] = converted

    if non_numeric:
        preview = {
            col: repr(value)
            for col, value in list(non_numeric.items())[:5]
        }
        raise RuntimeError(
            "Non-numeric values found in selected v3 feature columns: "
            f"{preview}"
        )

    feature_matrix = converted_features.to_numpy(dtype=np.float64)
    non_finite = np.argwhere(~np.isfinite(feature_matrix))
    if len(non_finite) > 0:
        row_idx, col_idx = non_finite[0]
        feature_name = feature_columns[int(col_idx)]
        raise RuntimeError(
            "Non-finite numeric value found in selected v3 feature columns: "
            f"row={int(row_idx)}, feature={feature_name!r}, "
            f"value={converted_features.iat[int(row_idx), int(col_idx)]!r}"
        )

    safe_df = df.copy()
    safe_df.loc[:, feature_columns] = converted_features
    return safe_df, feature_columns


def describe_group_key(df: pd.DataFrame) -> str:
    if "group_id_basis" not in df.columns:
        return "existing group_id from feature file"

    basis_values = sorted(
        str(value)
        for value in df["group_id_basis"].dropna().unique()
        if str(value).strip()
    )
    if not basis_values:
        return "existing group_id from feature file"
    if basis_values == ["fruit_id"]:
        return "group_id from fruit_id"
    if basis_values == ["source_file+source_column"]:
        return "group_id from source_file + source_column"
    return "existing group_id from feature file (mixed basis: " + ", ".join(basis_values) + ")"


def expected_metadata_lookup(
    expected_metadata: pd.DataFrame,
) -> dict[tuple[str, int, int], dict[str, object]]:
    lookup_frame = expected_metadata.copy()
    for column in ["source_column", "window_id"]:
        lookup_frame[column] = pd.to_numeric(lookup_frame[column], errors="raise").astype(int)

    duplicate_mask = lookup_frame.duplicated(
        ["source_file", "source_column", "window_id"],
        keep=False,
    )
    if duplicate_mask.any():
        duplicate = lookup_frame.loc[
            duplicate_mask,
            ["source_file", "source_column", "window_id"],
        ].head(1)
        raise RuntimeError(
            "Duplicate expected metadata rows for "
            f"{duplicate.to_dict(orient='records')[0]}"
        )

    rows: dict[tuple[str, int, int], dict[str, object]] = {}
    for _, row in lookup_frame.iterrows():
        key = (
            str(row["source_file"]),
            int(row["source_column"]),
            int(row["window_id"]),
        )
        rows[key] = row.to_dict()
    return rows


def validate_reextracted_metadata(
    metadata_row: dict[str, object],
    source_file: str,
    column_index: int,
    raw_label: str,
    label: int,
    window_id: int,
    start_sample: int,
    end_sample: int,
    clip_count: int,
    clip_ratio: float,
) -> None:
    mismatches: list[str] = []
    if str(metadata_row["raw_label"]) != str(raw_label):
        mismatches.append(
            f"raw_label expected {metadata_row['raw_label']!r}, got {raw_label!r}"
        )
    if int(metadata_row["label"]) != int(label):
        mismatches.append(f"label expected {metadata_row['label']!r}, got {label!r}")
    if int(metadata_row["start_sample"]) != int(start_sample):
        mismatches.append(
            f"start_sample expected {metadata_row['start_sample']!r}, got {start_sample!r}"
        )
    if int(metadata_row["end_sample"]) != int(end_sample):
        mismatches.append(
            f"end_sample expected {metadata_row['end_sample']!r}, got {end_sample!r}"
        )
    if int(metadata_row["clip_count"]) != int(clip_count):
        mismatches.append(
            f"clip_count expected {metadata_row['clip_count']!r}, got {clip_count!r}"
        )
    if not np.isclose(float(metadata_row["clip_ratio"]), float(clip_ratio), rtol=1e-12, atol=1e-12):
        mismatches.append(
            f"clip_ratio expected {metadata_row['clip_ratio']!r}, got {clip_ratio!r}"
        )

    if mismatches:
        raise RuntimeError(
            "Raw re-extraction metadata mismatch for "
            f"{source_file} column {column_index} window {window_id}: "
            + "; ".join(mismatches)
        )


def transform_window(window: np.ndarray, transform: str | None) -> np.ndarray:
    transformed = window.astype(np.float64, copy=True)
    if transform is None:
        return transformed
    if transform == "remove_dc":
        return transformed - float(np.mean(transformed))
    if transform == "rms_normalize":
        rms = float(np.sqrt(np.mean(transformed**2)))
        return transformed / rms if rms > 0 else np.zeros_like(transformed)
    if transform == "peak_normalize":
        peak = float(np.max(np.abs(transformed)))
        return transformed / peak if peak > 0 else np.zeros_like(transformed)
    raise ValueError(f"Unknown transform: {transform}")


def is_scale_dependent_feature(feature_name: str) -> bool:
    if feature_name in RAW_SCALE_DEPENDENT_FEATURES:
        return True
    return feature_name.endswith(SCALE_DEPENDENT_SUFFIXES)


def selected_feature_columns(
    all_feature_columns: list[str],
    config: AblationConfig,
) -> list[str]:
    if not config.drop_scale_dependent:
        return list(all_feature_columns)
    return [
        name for name in all_feature_columns if not is_scale_dependent_feature(name)
    ]


def load_base_feature_frame() -> tuple[pd.DataFrame, list[str]]:
    if not BASE_FEATURE_PATH.exists():
        raise FileNotFoundError(
            f"Missing v3 feature file: {BASE_FEATURE_PATH}. "
            "Run src/features/extract_features_v3_all_columns.py first."
        )

    base_df = pd.read_csv(BASE_FEATURE_PATH)
    missing_metadata = [col for col in BASE_METADATA_COLUMNS if col not in base_df.columns]
    if missing_metadata:
        raise RuntimeError(f"Missing metadata columns: {missing_metadata}")

    base_df, feature_columns = validate_and_select_feature_columns(base_df)

    if base_df["group_id"].isna().any():
        raise RuntimeError("group_id has missing values.")
    if base_df.groupby("group_id")["label"].nunique().max() != 1:
        raise RuntimeError("At least one group_id has multiple labels.")

    return base_df, feature_columns


def build_transformed_feature_frame(
    transform: str,
    expected_metadata: pd.DataFrame,
    feature_columns: list[str],
) -> pd.DataFrame:
    rows: list[dict[str, object]] = []
    metadata_columns = expected_metadata.columns.tolist()
    metadata_by_window = expected_metadata_lookup(expected_metadata)
    transform_start = perf_counter()
    print(f"\n[extract] Building transformed features: {transform}")

    for class_dir in LABEL_CONFIG:
        folder_path = RAW_DIR / class_dir
        csv_files = sorted(folder_path.glob("*.csv"))
        print(f"  [{class_dir}] {len(csv_files)} file(s)")

        for file_path in csv_files:
            structure = detect_csv_structure(file_path)
            signal_df = read_signal_frame(file_path, structure)
            source_file = relative_path(file_path)
            file_rows = 0

            for column_index in range(signal_df.shape[1]):
                raw_label = get_column_raw_label(class_dir, column_index, structure)
                label = RAW_LABEL_TO_LABEL.get(raw_label, LABEL_CONFIG[class_dir]["label"])
                signal = (
                    signal_df.iloc[:, column_index]
                    .dropna()
                    .to_numpy(dtype=np.float64)
                    .copy()
                )
                n_windows = len(signal) // WINDOW_SIZE

                for window_id in range(n_windows):
                    start_sample = window_id * WINDOW_SIZE
                    end_sample = start_sample + WINDOW_SIZE
                    raw_window = signal[start_sample:end_sample].copy()
                    clip_count = int(((raw_window == CLIP_MIN) | (raw_window == CLIP_MAX)).sum())
                    clip_ratio = clip_count / WINDOW_SIZE
                    metadata_key = (source_file, column_index, window_id)
                    metadata_row = metadata_by_window.pop(metadata_key, None)
                    if metadata_row is None:
                        raise RuntimeError(
                            "Missing expected metadata for raw re-extraction key "
                            f"{source_file} column {column_index} window {window_id}."
                        )
                    validate_reextracted_metadata(
                        metadata_row,
                        source_file,
                        column_index,
                        raw_label,
                        label,
                        window_id,
                        start_sample,
                        end_sample,
                        clip_count,
                        clip_ratio,
                    )
                    window = transform_window(raw_window, transform)

                    features = clean_feature_values(
                        extract_window_features(
                            window,
                            wavelet=WAVELET,
                            max_level=MAX_LEVEL,
                        )
                    )
                    if len(features) != len(feature_columns):
                        raise RuntimeError(
                            f"Unexpected feature count for {source_file} column "
                            f"{column_index}: {len(features)}"
                        )

                    row = dict(metadata_row)
                    row.update({name: features[name] for name in feature_columns})
                    rows.append(row)
                    file_rows += 1

            print(f"    {file_path.name}: {file_rows} windows")

    if metadata_by_window:
        preview = [
            f"{source_file}::col_{source_column:03d}::window_{window_id:04d}"
            for source_file, source_column, window_id in list(metadata_by_window)[:5]
        ]
        raise RuntimeError(
            "Expected metadata rows were not re-extracted from raw signals: "
            f"{preview}"
        )

    transformed_df = pd.DataFrame(rows, columns=metadata_columns + feature_columns)
    pd.testing.assert_frame_equal(
        transformed_df[metadata_columns].reset_index(drop=True),
        expected_metadata.reset_index(drop=True),
        check_dtype=False,
    )
    elapsed = perf_counter() - transform_start
    print(f"  Built {len(transformed_df):,} rows in {elapsed:.1f}s")
    return transformed_df


def make_group_splits(metadata_df: pd.DataFrame) -> list[tuple[int, np.ndarray, np.ndarray]]:
    y = metadata_df["label"].to_numpy(dtype=int)
    groups = metadata_df["group_id"].to_numpy()
    x_dummy = np.zeros(len(metadata_df), dtype=np.int8)

    splitter_name = "StratifiedGroupKFold"
    try:
        splitter = StratifiedGroupKFold(
            n_splits=N_SPLITS,
            shuffle=True,
            random_state=RANDOM_STATE,
        )
        raw_splits = list(splitter.split(x_dummy, y, groups))
    except ValueError:
        splitter_name = "GroupKFold"
        splitter = GroupKFold(n_splits=N_SPLITS)
        raw_splits = list(splitter.split(x_dummy, y, groups))

    splits: list[tuple[int, np.ndarray, np.ndarray]] = []
    for fold_idx, (train_idx, test_idx) in enumerate(raw_splits, start=1):
        train_groups = set(groups[train_idx])
        test_groups = set(groups[test_idx])
        overlap = train_groups.intersection(test_groups)
        if overlap:
            raise RuntimeError(f"Fold {fold_idx} has leaked groups: {sorted(overlap)[:5]}")
        splits.append((fold_idx, train_idx, test_idx))

    print(f"[cv] Using {splitter_name} with {N_SPLITS} folds and no group overlap.")
    return splits


def save_fold_assignments(metadata_df: pd.DataFrame, splits: list[tuple[int, np.ndarray, np.ndarray]]) -> None:
    rows = []
    for fold_idx, _, test_idx in splits:
        fold_groups = (
            metadata_df.iloc[test_idx][["group_id", "label", "source_file", "source_column"]]
            .drop_duplicates("group_id")
            .copy()
        )
        fold_groups["fold"] = fold_idx
        rows.append(fold_groups)

    assignments = pd.concat(rows, ignore_index=True)
    assignments = assignments[["fold", "group_id", "label", "source_file", "source_column"]]
    assignments.to_csv(EXPERIMENT_DIR / "fold_assignments.csv", index=False)


def make_model() -> RandomForestClassifier:
    return RandomForestClassifier(
        n_estimators=100,
        class_weight="balanced",
        max_features="sqrt",
        min_samples_leaf=1,
        random_state=RANDOM_STATE,
        n_jobs=1,
    )


def evaluate_config(
    config: AblationConfig,
    feature_df: pd.DataFrame,
    feature_columns: list[str],
    splits: list[tuple[int, np.ndarray, np.ndarray]],
) -> dict[str, object]:
    print(f"\n[eval] {config.name}: {config.display_name}")
    x = feature_df[feature_columns].to_numpy(dtype=np.float64)
    y = feature_df["label"].to_numpy(dtype=int)

    model_template = make_model()
    y_pred = np.empty_like(y)
    fold_metric_rows = []
    importance_rows = []

    for fold_idx, train_idx, test_idx in splits:
        model = clone(model_template)
        model.set_params(random_state=RANDOM_STATE + fold_idx)
        model.fit(x[train_idx], y[train_idx])
        pred = model.predict(x[test_idx])
        y_pred[test_idx] = pred

        fold_metric_rows.append(
            {
                "config": config.name,
                "display_name": config.display_name,
                "fold": fold_idx,
                "n_train": int(len(train_idx)),
                "n_test": int(len(test_idx)),
                "accuracy": accuracy_score(y[test_idx], pred),
                "balanced_accuracy": balanced_accuracy_score(y[test_idx], pred),
                "f1_macro": f1_score(y[test_idx], pred, average="macro", zero_division=0),
                "precision_macro": precision_score(
                    y[test_idx],
                    pred,
                    average="macro",
                    zero_division=0,
                ),
                "recall_macro": recall_score(
                    y[test_idx],
                    pred,
                    average="macro",
                    zero_division=0,
                ),
            }
        )

        importance_rows.append(model.feature_importances_)
        print(
            f"  fold {fold_idx}: "
            f"f1_macro={fold_metric_rows[-1]['f1_macro']:.4f}, "
            f"acc={fold_metric_rows[-1]['accuracy']:.4f}"
        )

    fold_metrics = pd.DataFrame(fold_metric_rows)
    pooled = {
        "accuracy_pooled": accuracy_score(y, y_pred),
        "balanced_accuracy_pooled": balanced_accuracy_score(y, y_pred),
        "f1_macro_pooled": f1_score(y, y_pred, average="macro", zero_division=0),
        "precision_macro_pooled": precision_score(
            y,
            y_pred,
            average="macro",
            zero_division=0,
        ),
        "recall_macro_pooled": recall_score(
            y,
            y_pred,
            average="macro",
            zero_division=0,
        ),
    }

    summary = {
        "config": config.name,
        "display_name": config.display_name,
        "description": config.description,
        "source": config.source,
        "transform": config.transform or "none",
        "drop_scale_dependent": config.drop_scale_dependent,
        "n_samples": int(len(y)),
        "n_features": int(len(feature_columns)),
        "n_groups": int(feature_df["group_id"].nunique()),
        "accuracy_mean": fold_metrics["accuracy"].mean(),
        "accuracy_std": fold_metrics["accuracy"].std(ddof=1),
        "balanced_accuracy_mean": fold_metrics["balanced_accuracy"].mean(),
        "balanced_accuracy_std": fold_metrics["balanced_accuracy"].std(ddof=1),
        "f1_macro_mean": fold_metrics["f1_macro"].mean(),
        "f1_macro_std": fold_metrics["f1_macro"].std(ddof=1),
        "precision_macro_mean": fold_metrics["precision_macro"].mean(),
        "precision_macro_std": fold_metrics["precision_macro"].std(ddof=1),
        "recall_macro_mean": fold_metrics["recall_macro"].mean(),
        "recall_macro_std": fold_metrics["recall_macro"].std(ddof=1),
        **pooled,
    }

    report_rows = classification_report_rows(config, y, y_pred)
    cm = confusion_matrix(y, y_pred, labels=LABEL_ORDER)
    cm_rows = confusion_matrix_rows(config, cm)
    importance_df = feature_importance_frame(config, feature_columns, importance_rows)

    plot_confusion_matrix(cm, config)
    plot_feature_importance(importance_df, config)

    return {
        "summary": summary,
        "fold_metrics": fold_metrics,
        "classification_report": report_rows,
        "confusion_matrix": cm_rows,
        "feature_importance": importance_df,
    }


def classification_report_rows(
    config: AblationConfig,
    y_true: np.ndarray,
    y_pred: np.ndarray,
) -> list[dict[str, object]]:
    report = classification_report(
        y_true,
        y_pred,
        labels=LABEL_ORDER,
        target_names=TARGET_NAMES,
        output_dict=True,
        zero_division=0,
    )
    rows: list[dict[str, object]] = []
    for label in TARGET_NAMES + ["macro avg", "weighted avg"]:
        values = report[label]
        rows.append(
            {
                "config": config.name,
                "display_name": config.display_name,
                "label": label,
                "precision": values["precision"],
                "recall": values["recall"],
                "f1_score": values["f1-score"],
                "support": values["support"],
            }
        )
    rows.append(
        {
            "config": config.name,
            "display_name": config.display_name,
            "label": "accuracy",
            "precision": report["accuracy"],
            "recall": report["accuracy"],
            "f1_score": report["accuracy"],
            "support": len(y_true),
        }
    )
    return rows


def confusion_matrix_rows(
    config: AblationConfig,
    cm: np.ndarray,
) -> list[dict[str, object]]:
    rows = []
    for true_idx, true_label in enumerate(LABEL_ORDER):
        for pred_idx, pred_label in enumerate(LABEL_ORDER):
            rows.append(
                {
                    "config": config.name,
                    "display_name": config.display_name,
                    "true_label": true_label,
                    "true_name": LABEL_NAMES[true_label],
                    "pred_label": pred_label,
                    "pred_name": LABEL_NAMES[pred_label],
                    "count": int(cm[true_idx, pred_idx]),
                }
            )
    return rows


def feature_importance_frame(
    config: AblationConfig,
    feature_columns: list[str],
    importances_by_fold: list[np.ndarray],
) -> pd.DataFrame:
    importance_matrix = np.vstack(importances_by_fold)
    importance_df = pd.DataFrame(
        {
            "config": config.name,
            "display_name": config.display_name,
            "feature": feature_columns,
            "importance_mean": importance_matrix.mean(axis=0),
            "importance_std": importance_matrix.std(axis=0, ddof=1),
        }
    )
    importance_df = importance_df.sort_values("importance_mean", ascending=False)
    importance_df["rank"] = np.arange(1, len(importance_df) + 1)
    return importance_df[
        ["config", "display_name", "rank", "feature", "importance_mean", "importance_std"]
    ]


def plot_confusion_matrix(cm: np.ndarray, config: AblationConfig) -> None:
    fig, ax = plt.subplots(figsize=(7, 6))
    image = ax.imshow(cm, cmap="Blues")
    fig.colorbar(image, ax=ax, fraction=0.046, pad=0.04)
    ax.set_title(config.display_name)
    ax.set_xlabel("Predicted")
    ax.set_ylabel("True")
    ax.set_xticks(range(len(TARGET_NAMES)), TARGET_NAMES)
    ax.set_yticks(range(len(TARGET_NAMES)), TARGET_NAMES)
    max_value = cm.max() if cm.size else 0
    threshold = max_value / 2 if max_value else 0
    for i in range(cm.shape[0]):
        for j in range(cm.shape[1]):
            color = "white" if cm[i, j] > threshold else "black"
            ax.text(j, i, str(cm[i, j]), ha="center", va="center", color=color)
    fig.tight_layout()
    fig.savefig(EXPERIMENT_DIR / f"confusion_matrix_{config.name}.png", dpi=200)
    if config.name == PRIMARY_RESULT_CONFIG:
        fig.savefig(EXPERIMENT_DIR / "confusion_matrix_group_cv.png", dpi=200)
    plt.close(fig)


def plot_feature_importance(importance_df: pd.DataFrame, config: AblationConfig) -> None:
    top = importance_df.head(20).iloc[::-1]
    fig, ax = plt.subplots(figsize=(9, 7))
    ax.barh(top["feature"], top["importance_mean"], color="#4c78a8")
    ax.set_xlabel("Mean impurity importance across folds")
    ax.set_title(f"Top feature importance - {config.display_name}")
    fig.tight_layout()
    fig.savefig(EXPERIMENT_DIR / f"feature_importance_{config.name}.png", dpi=200)
    plt.close(fig)


def plot_metric_summary(summary_df: pd.DataFrame) -> None:
    plot_df = summary_df.sort_values("config")
    labels = plot_df["display_name"].tolist()
    x = np.arange(len(labels))

    fig, ax = plt.subplots(figsize=(11, 6))
    ax.bar(
        x,
        plot_df["f1_macro_mean"],
        yerr=plot_df["f1_macro_std"],
        color="#4c78a8",
        capsize=4,
        label="F1-macro mean",
    )
    ax.plot(
        x,
        plot_df["accuracy_mean"],
        color="#f58518",
        marker="o",
        label="Accuracy mean",
    )
    ax.set_ylim(0, 1.05)
    ax.set_ylabel("Group-level CV score")
    ax.set_title("Signal normalization ablation")
    ax.set_xticks(x, labels, rotation=25, ha="right")
    ax.grid(axis="y", alpha=0.25)
    ax.legend()
    fig.tight_layout()
    fig.savefig(EXPERIMENT_DIR / "metrics_comparison.png", dpi=200)
    plt.close(fig)


def git_metadata() -> dict[str, object]:
    def run_git(args: list[str]) -> str:
        try:
            result = subprocess.run(
                ["git", *args],
                cwd=PROJECT_ROOT,
                check=False,
                capture_output=True,
                text=True,
                encoding="utf-8",
            )
        except OSError:
            return ""
        return result.stdout.strip()

    return {
        "commit": run_git(["rev-parse", "HEAD"]),
        "status_short": run_git(["status", "--short"]).splitlines(),
    }


def write_json(path: Path, payload: dict[str, object]) -> None:
    path.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )


def write_feature_schema(
    all_feature_columns: list[str],
    selected_by_config: dict[str, list[str]],
    dropped_by_config: dict[str, list[str]],
) -> None:
    write_json(
        EXPERIMENT_DIR / "feature_schema.json",
        {
            "metadata_columns": METADATA_COLUMNS,
            "metadata_excluded_from_X": METADATA_EXCLUDED_FROM_X,
            "base_feature_count": len(all_feature_columns),
            "base_feature_columns": all_feature_columns,
            "scale_dependent_drop_rule": {
                "raw_features": sorted(RAW_SCALE_DEPENDENT_FEATURES),
                "suffixes": list(SCALE_DEPENDENT_SUFFIXES),
                "keeps_energy_ratio": True,
            },
            "configs": {
                config.name: {
                    "display_name": config.display_name,
                    "description": config.description,
                    "selected_feature_count": len(selected_by_config[config.name]),
                    "selected_features": selected_by_config[config.name],
                    "dropped_feature_count": len(dropped_by_config[config.name]),
                    "dropped_features": dropped_by_config[config.name],
                }
                for config in CONFIGS
            },
        },
    )


def write_notes(
    summary_df: pd.DataFrame,
    group_key_description: str,
    start_time: datetime,
    elapsed_seconds: float,
) -> None:
    ordered = summary_df.sort_values("config").copy()
    original = ordered.loc[ordered["config"] == "01_original_full"].iloc[0]
    best = ordered.sort_values("f1_macro_mean", ascending=False).iloc[0]
    drop_cfg = ordered.loc[ordered["config"] == "05_drop_scale_dependent_features"].iloc[0]
    drop_delta = drop_cfg["f1_macro_mean"] - original["f1_macro_mean"]

    if drop_delta < -0.05:
        interpretation = (
            "Khi bỏ các feature phụ thuộc thang đo, F1-macro giảm hơn 5 điểm phần trăm "
            "so với feature gốc. Đây là tín hiệu cần thận trọng: mô hình có thể đang "
            "dựa đáng kể vào biên độ/năng lượng tuyệt đối."
        )
    elif drop_delta > 0.02:
        interpretation = (
            "Bỏ các feature phụ thuộc thang đo không làm giảm kết quả, thậm chí nhỉnh hơn "
            "feature gốc trong lần chạy này. Điều này làm giảm lo ngại rằng mô hình chỉ "
            "học âm lượng/lực gõ, nhưng vẫn cần test độc lập theo trái/phiên thu."
        )
    else:
        interpretation = (
            "Bỏ các feature phụ thuộc thang đo cho kết quả gần feature gốc. Chưa có bằng "
            "chứng mạnh rằng mô hình chỉ dựa vào năng lượng tuyệt đối, nhưng rủi ro vẫn "
            "chưa thể loại bỏ hoàn toàn do chưa có test set độc lập."
        )

    lines = [
        "# Notes - v4 signal normalization ablation",
        "",
        f"- Run date: {start_time.isoformat(timespec='seconds')}",
        f"- Main split: group-level 5-fold CV by `{group_key_description}`.",
        "- Main model: RandomForestClassifier with balanced class weights.",
        "- Metadata columns, including `clip_count` and `clip_ratio`, were not used as features.",
        "- Canonical group-CV confusion matrix: `confusion_matrix_group_cv.png` (from the primary original-full configuration).",
        "- Raw data files were read only; no raw CSV or v3 result was overwritten.",
        f"- Runtime: {elapsed_seconds:.1f} seconds.",
        "",
        "## Metric summary",
        "",
        "| Config | Features | F1-macro mean | Accuracy mean | Balanced accuracy mean | Delta F1 vs original |",
        "|---|---:|---:|---:|---:|---:|",
    ]

    for _, row in ordered.iterrows():
        delta = row["f1_macro_mean"] - original["f1_macro_mean"]
        lines.append(
            "| "
            f"{row['display_name']} | "
            f"{int(row['n_features'])} | "
            f"{row['f1_macro_mean']:.4f} +/- {row['f1_macro_std']:.4f} | "
            f"{row['accuracy_mean']:.4f} | "
            f"{row['balanced_accuracy_mean']:.4f} | "
            f"{delta:+.4f} |"
        )

    lines.extend(
        [
            "",
            "## Quick interpretation",
            "",
            f"- Best group-level CV F1-macro: `{best['display_name']}` at `{best['f1_macro_mean']:.4f}`.",
            f"- Drop scale-dependent features delta vs original: `{drop_delta:+.4f}` F1-macro.",
            f"- {interpretation}",
            "- Confusion matrices and feature-importance tables were generated per configuration.",
            "",
            "## Caveats",
            "",
            "- This is still cross-validation over current signals, not an independent fruit/session test set.",
            "- `RMS normalization` and `peak normalization` normalize each window independently, so they test gain/force sensitivity at window level.",
            "- The drop-feature config is intentionally stricter than dropping only `*_Energy` and `*_RMS`; it also removes other scale-dependent amplitude statistics.",
        ]
    )

    (EXPERIMENT_DIR / "notes.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def write_snapshot_and_metadata(
    base_df: pd.DataFrame,
    summary_df: pd.DataFrame,
    fold_metrics_df: pd.DataFrame,
    selected_by_config: dict[str, list[str]],
    dropped_by_config: dict[str, list[str]],
    start_time: datetime,
    elapsed_seconds: float,
) -> None:
    label_distribution = base_df["label"].value_counts().sort_index().astype(int).to_dict()
    best_row = summary_df.sort_values("f1_macro_mean", ascending=False).iloc[0]
    primary_row = summary_df.loc[summary_df["config"] == PRIMARY_RESULT_CONFIG].iloc[0]
    model_params = make_model().get_params()
    git_info = git_metadata()
    group_key_description = describe_group_key(base_df)
    feature_counts_by_config = {
        config_name: int(len(features))
        for config_name, features in selected_by_config.items()
    }
    reproducibility = {
        "feature_file": relative_path(BASE_FEATURE_PATH),
        "n_samples": int(primary_row["n_samples"]),
        "n_features": int(primary_row["n_features"]),
        "feature_counts_by_config": feature_counts_by_config,
        "label_distribution": {str(k): int(v) for k, v in label_distribution.items()},
        "metadata_excluded_from_X": METADATA_EXCLUDED_FROM_X,
        "split": {
            "strategy": "StratifiedGroupKFold",
            "n_splits": N_SPLITS,
            "group_key": group_key_description,
            "group_column": "group_id",
            "fold_assignment_file": "fold_assignments.csv",
            "no_group_overlap_checked": True,
        },
        "model_name": "RandomForestClassifier",
        "model_params": model_params,
        "primary_metric": "f1_macro_mean",
        "secondary_metrics": SECONDARY_METRICS,
        "run_date": start_time.date().isoformat(),
        "run_started_at": start_time.isoformat(timespec="seconds"),
        "created_by_script": relative_path(Path(__file__)),
        "canonical_confusion_matrix": "confusion_matrix_group_cv.png",
        "canonical_confusion_matrix_source": f"confusion_matrix_{PRIMARY_RESULT_CONFIG}.png",
    }

    snapshot = {
        "version": "v4",
        "name": "signal_normalization_ablation",
        "date": start_time.date().isoformat(),
        "created_by_script": relative_path(Path(__file__)),
        "reproducibility": reproducibility,
        "description": (
            "Ablation to test whether group-level CV performance depends on signal "
            "amplitude, gain, knocking force, DC offset, or absolute energy features."
        ),
        "dataset": {
            "raw_dir": relative_path(RAW_DIR),
            "base_feature_file": relative_path(BASE_FEATURE_PATH),
            "n_samples": int(summary_df["n_samples"].iloc[0]),
            "n_groups": int(summary_df["n_groups"].iloc[0]),
            "label_distribution": {str(k): int(v) for k, v in label_distribution.items()},
            "metadata_excluded_from_X": METADATA_EXCLUDED_FROM_X,
            "group_key": group_key_description,
        },
        "cv": {
            "strategy": "StratifiedGroupKFold",
            "n_splits": N_SPLITS,
            "group_column": "group_id",
            "primary_metric": "f1_macro_mean",
            "no_group_overlap_checked": True,
        },
        "model": {
            "name": "RandomForestClassifier",
            "params": model_params,
        },
        "configs": [
            {
                "name": config.name,
                "display_name": config.display_name,
                "source": config.source,
                "transform": config.transform or "none",
                "drop_scale_dependent": config.drop_scale_dependent,
                "selected_feature_count": len(selected_by_config[config.name]),
                "dropped_feature_count": len(dropped_by_config[config.name]),
                "description": config.description,
            }
            for config in CONFIGS
        ],
        "results": {
            "best_config": str(best_row["config"]),
            "best_display_name": str(best_row["display_name"]),
            "best_f1_macro_mean": float(best_row["f1_macro_mean"]),
            "summary_csv": "metrics_summary.csv",
        },
        "artifacts": [
            "metrics_summary.csv",
            "fold_metrics.csv",
            "classification_report.csv",
            "confusion_matrices.csv",
            "confusion_matrix_group_cv.png",
            "feature_importance.csv",
            "fold_assignments.csv",
            "feature_schema.json",
            "training_metadata.json",
            "notes.md",
            "metrics_comparison.png",
        ],
        "git": git_info,
    }

    metadata = {
        "run_started_at": start_time.isoformat(timespec="seconds"),
        "run_elapsed_seconds": elapsed_seconds,
        "python": sys.version,
        "experiment_dir": relative_path(EXPERIMENT_DIR),
        "created_by_script": relative_path(Path(__file__)),
        "reproducibility": reproducibility,
        "base_feature_path": relative_path(BASE_FEATURE_PATH),
        "feature_file": relative_path(BASE_FEATURE_PATH),
        "n_samples": int(primary_row["n_samples"]),
        "n_features": int(primary_row["n_features"]),
        "feature_counts_by_config": feature_counts_by_config,
        "label_distribution": {str(k): int(v) for k, v in label_distribution.items()},
        "metadata_excluded_from_X": METADATA_EXCLUDED_FROM_X,
        "split": reproducibility["split"],
        "n_configs": len(CONFIGS),
        "n_folds": N_SPLITS,
        "primary_metric": "f1_macro_mean",
        "secondary_metrics": SECONDARY_METRICS,
        "canonical_confusion_matrix": "confusion_matrix_group_cv.png",
        "canonical_confusion_matrix_source": f"confusion_matrix_{PRIMARY_RESULT_CONFIG}.png",
        "model_params": model_params,
        "metrics_summary": summary_df.to_dict(orient="records"),
        "fold_metric_columns": fold_metrics_df.columns.tolist(),
        "git": git_info,
    }

    write_json(EXPERIMENT_DIR / "snapshot.json", snapshot)
    write_json(EXPERIMENT_DIR / "training_metadata.json", metadata)


def main() -> None:
    start_time = datetime.now()
    overall_start = perf_counter()
    EXPERIMENT_DIR.mkdir(parents=True, exist_ok=True)

    print("=" * 80)
    print("V4 signal normalization ablation")
    print("=" * 80)
    print(f"Experiment dir: {EXPERIMENT_DIR}")
    print(f"Base features : {BASE_FEATURE_PATH}")

    base_df, all_feature_columns = load_base_feature_frame()
    expected_metadata = base_df[metadata_columns_present(base_df)].copy()
    splits = make_group_splits(expected_metadata)
    save_fold_assignments(expected_metadata, splits)

    summary_rows = []
    fold_metrics_frames = []
    report_rows = []
    cm_rows = []
    importance_frames = []
    selected_by_config: dict[str, list[str]] = {}
    dropped_by_config: dict[str, list[str]] = {}

    transformed_cache: dict[str, pd.DataFrame] = {}

    for config in CONFIGS:
        selected_features = selected_feature_columns(all_feature_columns, config)
        dropped_features = [
            name for name in all_feature_columns if name not in set(selected_features)
        ]
        selected_by_config[config.name] = selected_features
        dropped_by_config[config.name] = dropped_features

        if config.source == "cached_v3_features":
            feature_df = base_df
        else:
            if config.transform not in transformed_cache:
                transformed_cache[config.transform or "none"] = build_transformed_feature_frame(
                    config.transform or "none",
                    expected_metadata,
                    all_feature_columns,
                )
            feature_df = transformed_cache[config.transform or "none"]

        result = evaluate_config(config, feature_df, selected_features, splits)
        summary_rows.append(result["summary"])
        fold_metrics_frames.append(result["fold_metrics"])
        report_rows.extend(result["classification_report"])
        cm_rows.extend(result["confusion_matrix"])
        importance_frames.append(result["feature_importance"])

        if config.source != "cached_v3_features":
            del transformed_cache[config.transform or "none"]
            gc.collect()

    summary_df = pd.DataFrame(summary_rows).sort_values("config")
    fold_metrics_df = pd.concat(fold_metrics_frames, ignore_index=True)
    classification_report_df = pd.DataFrame(report_rows)
    confusion_matrices_df = pd.DataFrame(cm_rows)
    feature_importance_df = pd.concat(importance_frames, ignore_index=True)

    summary_df.to_csv(EXPERIMENT_DIR / "metrics_summary.csv", index=False)
    fold_metrics_df.to_csv(EXPERIMENT_DIR / "fold_metrics.csv", index=False)
    classification_report_df.to_csv(EXPERIMENT_DIR / "classification_report.csv", index=False)
    confusion_matrices_df.to_csv(EXPERIMENT_DIR / "confusion_matrices.csv", index=False)
    feature_importance_df.to_csv(EXPERIMENT_DIR / "feature_importance.csv", index=False)
    plot_metric_summary(summary_df)
    write_feature_schema(all_feature_columns, selected_by_config, dropped_by_config)

    elapsed_seconds = perf_counter() - overall_start
    write_snapshot_and_metadata(
        base_df,
        summary_df,
        fold_metrics_df,
        selected_by_config,
        dropped_by_config,
        start_time,
        elapsed_seconds,
    )
    write_notes(summary_df, describe_group_key(base_df), start_time, elapsed_seconds)

    print("\n" + "=" * 80)
    print("Metric summary")
    print("=" * 80)
    print(
        summary_df[
            [
                "config",
                "n_features",
                "f1_macro_mean",
                "f1_macro_std",
                "accuracy_mean",
                "balanced_accuracy_mean",
            ]
        ].to_string(index=False)
    )
    print("=" * 80)
    print(f"Done in {elapsed_seconds:.1f}s")


if __name__ == "__main__":
    main()
