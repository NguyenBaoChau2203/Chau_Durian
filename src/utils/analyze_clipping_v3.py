"""
Analyze v3 clipping risk and run group-level clipping ablations.

This script does not read or modify raw CSV files. It uses the v3 feature file
that already contains clip_count and clip_ratio per 2048-sample window.
"""

from __future__ import annotations

import argparse
import gc
import json
import subprocess
import sys
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from time import perf_counter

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

from src.features.extract_features_advanced import extract_window_features  # noqa: E402

BASE_FEATURE_PATH = PROJECT_ROOT / "data" / "processed" / "durian_features_v3_all_columns.csv"
DEFAULT_EXPERIMENT_DIR = PROJECT_ROOT / "experiments" / "v4_signal_quality_ablation"

WINDOW_SIZE = 2048
WAVELET = "db2"
MAX_LEVEL = 3
CLIP_THRESHOLD = 0.05
LOW_CLIP_THRESHOLD = 0.01
RANDOM_STATE = 42
N_SPLITS = 5

LABEL_ORDER = [0, 1, 2]
LABEL_NAMES = {0: "Xanh", 1: "Chin", 2: "Vua"}
TARGET_NAMES = [LABEL_NAMES[label] for label in LABEL_ORDER]
PRIMARY_RESULT_CONFIG = "01_all_windows"
SECONDARY_METRICS = [
    "accuracy_mean",
    "balanced_accuracy_mean",
    "precision_macro_mean",
    "recall_macro_mean",
    "f1_macro_std",
    "confusion_matrix",
]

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
DERIVED_METADATA_COLUMNS = [
    "label_name",
    "window_sample_count",
    "clip_severity",
    "has_any_clip",
    "high_clip_gt_5pct",
]
METADATA_EXCLUDED_FROM_X = list(
    dict.fromkeys(
        [
            *METADATA_COLUMNS,
            *OPTIONAL_SOURCE_METADATA_COLUMNS,
            *DERIVED_METADATA_COLUMNS,
        ]
    )
)

WINDOW_REPORT_COLUMNS = [
    "label",
    "label_name",
    "raw_label",
    "source_file",
    "source_column",
    "group_id",
    "window_id",
    "start_sample",
    "end_sample",
    "window_sample_count",
    "clip_count",
    "clip_ratio",
    "clip_severity",
    "has_any_clip",
    "high_clip_gt_5pct",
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


@dataclass(frozen=True)
class ClippingConfig:
    name: str
    display_name: str
    drop_high_clip_windows: bool
    include_high_clip_feature: bool
    description: str


CONFIGS = [
    ClippingConfig(
        name="01_all_windows",
        display_name="All windows",
        drop_high_clip_windows=False,
        include_high_clip_feature=False,
        description="Use all v3 windows and exclude clipping metadata from X.",
    ),
    ClippingConfig(
        name="02_drop_clip_ratio_gt_5pct",
        display_name="Drop clip_ratio > 5%",
        drop_high_clip_windows=True,
        include_high_clip_feature=False,
        description="Remove windows whose clip_ratio is greater than 5% before CV.",
    ),
    ClippingConfig(
        name="03_keep_high_clip_flag",
        display_name="Keep + high-clip flag",
        drop_high_clip_windows=False,
        include_high_clip_feature=True,
        description=(
            "Keep all windows and add a diagnostic binary feature indicating "
            "clip_ratio greater than 5%."
        ),
    ),
]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Analyze clipping and run v3 clipping ablations.",
    )
    parser.add_argument(
        "--feature-path",
        type=Path,
        default=BASE_FEATURE_PATH,
        help="Path to durian_features_v3_all_columns.csv.",
    )
    parser.add_argument(
        "--experiment-dir",
        type=Path,
        default=DEFAULT_EXPERIMENT_DIR,
        help="Directory for clipping reports and ablation artifacts.",
    )
    parser.add_argument(
        "--clip-threshold",
        type=float,
        default=CLIP_THRESHOLD,
        help="High clipping threshold. Default: 0.05.",
    )
    return parser.parse_args()


def relative_path(path: Path) -> str:
    try:
        return path.resolve().relative_to(PROJECT_ROOT).as_posix()
    except ValueError:
        return path.resolve().as_posix()


def json_default(value: object) -> object:
    if isinstance(value, (np.integer,)):
        return int(value)
    if isinstance(value, (np.floating,)):
        return float(value)
    if isinstance(value, (np.ndarray,)):
        return value.tolist()
    if isinstance(value, Path):
        return relative_path(value)
    raise TypeError(f"Object of type {type(value).__name__} is not JSON serializable")


def write_json(path: Path, payload: dict[str, object]) -> None:
    path.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2, default=json_default),
        encoding="utf-8",
    )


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


def load_feature_frame(feature_path: Path, clip_threshold: float) -> tuple[pd.DataFrame, list[str]]:
    if not feature_path.exists():
        raise FileNotFoundError(
            f"Missing v3 feature file: {feature_path}. "
            "Run src/features/extract_features_v3_all_columns.py first."
        )

    df = pd.read_csv(feature_path)
    missing_metadata = [col for col in METADATA_COLUMNS if col not in df.columns]
    if missing_metadata:
        raise RuntimeError(f"Missing metadata columns: {missing_metadata}")

    df, feature_columns = validate_and_select_feature_columns(df)

    if df["group_id"].isna().any():
        raise RuntimeError("group_id has missing values.")
    if df.groupby("group_id")["label"].nunique().max() != 1:
        raise RuntimeError("At least one group_id has multiple labels.")

    df = df.copy()
    df["label"] = df["label"].astype(int)
    df["source_column"] = df["source_column"].astype(int)
    df["window_id"] = df["window_id"].astype(int)
    df["clip_count"] = df["clip_count"].astype(int)
    df["clip_ratio"] = df["clip_ratio"].astype(float)
    df["label_name"] = df["label"].map(LABEL_NAMES).fillna(df["label"].astype(str))
    df["window_sample_count"] = WINDOW_SIZE
    df["has_any_clip"] = (df["clip_count"] > 0).astype(int)
    df["high_clip_gt_5pct"] = (df["clip_ratio"] > clip_threshold).astype(int)
    df["clip_severity"] = np.select(
        [
            df["clip_ratio"].eq(0),
            df["clip_ratio"].le(LOW_CLIP_THRESHOLD),
            df["clip_ratio"].le(clip_threshold),
        ],
        ["none", "low_0_to_1pct", "moderate_1_to_5pct"],
        default="high_gt_5pct",
    )
    return df, feature_columns


def make_clipping_summary(
    df: pd.DataFrame,
    group_columns: list[str],
    clip_threshold: float,
) -> pd.DataFrame:
    rows = []
    for key, group in df.groupby(group_columns, dropna=False, sort=True):
        if not isinstance(key, tuple):
            key = (key,)
        row = dict(zip(group_columns, key))
        n_windows = int(len(group))
        total_samples = int(n_windows * WINDOW_SIZE)
        clip_count = int(group["clip_count"].sum())
        high_clip_mask = group["clip_ratio"] > clip_threshold
        any_clip_mask = group["clip_count"] > 0
        row.update(
            {
                "label_name": (
                    group["label_name"].iloc[0] if "label_name" not in group_columns else row.get("label_name")
                ),
                "n_windows": n_windows,
                "n_groups": int(group["group_id"].nunique()),
                "window_sample_count": WINDOW_SIZE,
                "total_samples": total_samples,
                "clip_count": clip_count,
                "clip_ratio": clip_count / total_samples if total_samples else 0.0,
                "mean_window_clip_ratio": float(group["clip_ratio"].mean()),
                "median_window_clip_ratio": float(group["clip_ratio"].median()),
                "p95_window_clip_ratio": float(group["clip_ratio"].quantile(0.95)),
                "max_window_clip_ratio": float(group["clip_ratio"].max()),
                "windows_with_any_clip": int(any_clip_mask.sum()),
                "any_clip_window_ratio": float(any_clip_mask.mean()),
                "high_clip_windows_gt_5pct": int(high_clip_mask.sum()),
                "high_clip_window_ratio": float(high_clip_mask.mean()),
                "clip_threshold": clip_threshold,
            }
        )
        rows.append(row)

    return pd.DataFrame(rows)


def write_clipping_reports(
    df: pd.DataFrame,
    experiment_dir: Path,
    clip_threshold: float,
) -> dict[str, pd.DataFrame]:
    label_summary = make_clipping_summary(
        df,
        ["label", "raw_label", "label_name"],
        clip_threshold,
    ).sort_values(["label"])

    source_summary = make_clipping_summary(
        df,
        ["source_file", "source_column", "group_id", "label", "raw_label", "label_name"],
        clip_threshold,
    ).sort_values(["clip_ratio", "high_clip_windows_gt_5pct"], ascending=[False, False])

    window_report = (
        df[WINDOW_REPORT_COLUMNS]
        .sort_values(["label", "source_file", "source_column", "window_id"])
        .reset_index(drop=True)
    )

    label_summary.to_csv(experiment_dir / "clipping_by_label.csv", index=False)
    source_summary.to_csv(experiment_dir / "clipping_by_source.csv", index=False)
    window_report.to_csv(experiment_dir / "clipping_by_window.csv", index=False)

    return {
        "label": label_summary,
        "source": source_summary,
        "window": window_report,
    }


def make_group_fold_map(metadata_df: pd.DataFrame) -> tuple[dict[str, int], str]:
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

    group_to_fold: dict[str, int] = {}
    for fold_idx, (train_idx, test_idx) in enumerate(raw_splits, start=1):
        train_groups = set(groups[train_idx])
        test_groups = set(groups[test_idx])
        overlap = train_groups.intersection(test_groups)
        if overlap:
            raise RuntimeError(f"Fold {fold_idx} has leaked groups: {sorted(overlap)[:5]}")
        for group_id in test_groups:
            group_to_fold[str(group_id)] = fold_idx

    n_groups = metadata_df["group_id"].nunique()
    if len(group_to_fold) != n_groups:
        raise RuntimeError(f"Expected {n_groups} groups in fold map, got {len(group_to_fold)}")

    print(f"[cv] Using {splitter_name} with {N_SPLITS} folds and no group overlap.")
    return group_to_fold, splitter_name


def save_fold_assignments(
    base_df: pd.DataFrame,
    config_frames: dict[str, pd.DataFrame],
    group_to_fold: dict[str, int],
    experiment_dir: Path,
    clip_threshold: float,
) -> pd.DataFrame:
    base_groups = (
        base_df[["group_id", "label", "label_name", "source_file", "source_column"]]
        .drop_duplicates("group_id")
        .copy()
    )
    base_groups["fold"] = base_groups["group_id"].map(group_to_fold)

    frames = []
    for config_name, config_df in config_frames.items():
        group_stats = (
            config_df.groupby("group_id")
            .agg(
                n_windows_after_filter=("window_id", "size"),
                clip_count=("clip_count", "sum"),
                high_clip_windows_gt_5pct=("high_clip_gt_5pct", "sum"),
                max_clip_ratio=("clip_ratio", "max"),
            )
            .reset_index()
        )
        assignment = base_groups.merge(group_stats, on="group_id", how="left")
        assignment["config"] = config_name
        assignment["clip_threshold"] = clip_threshold
        assignment["n_windows_after_filter"] = (
            assignment["n_windows_after_filter"].fillna(0).astype(int)
        )
        assignment["clip_count"] = assignment["clip_count"].fillna(0).astype(int)
        assignment["high_clip_windows_gt_5pct"] = (
            assignment["high_clip_windows_gt_5pct"].fillna(0).astype(int)
        )
        assignment["max_clip_ratio"] = assignment["max_clip_ratio"].fillna(0.0)
        frames.append(assignment)

    assignments = pd.concat(frames, ignore_index=True)
    assignments = assignments[
        [
            "config",
            "fold",
            "group_id",
            "label",
            "label_name",
            "source_file",
            "source_column",
            "n_windows_after_filter",
            "clip_count",
            "high_clip_windows_gt_5pct",
            "max_clip_ratio",
            "clip_threshold",
        ]
    ].sort_values(["config", "fold", "label", "source_file", "source_column"])
    assignments.to_csv(experiment_dir / "fold_assignments.csv", index=False)
    return assignments


def make_model() -> RandomForestClassifier:
    return RandomForestClassifier(
        n_estimators=100,
        class_weight="balanced",
        max_features="sqrt",
        min_samples_leaf=1,
        random_state=RANDOM_STATE,
        n_jobs=1,
    )


def frame_for_config(
    base_df: pd.DataFrame,
    feature_columns: list[str],
    config: ClippingConfig,
    clip_threshold: float,
) -> tuple[pd.DataFrame, list[str]]:
    if config.drop_high_clip_windows:
        config_df = base_df[base_df["clip_ratio"] <= clip_threshold].copy()
    else:
        config_df = base_df.copy()

    selected_features = list(feature_columns)
    if config.include_high_clip_feature:
        selected_features.append("high_clip_gt_5pct")

    return config_df.reset_index(drop=True), selected_features


def split_indices_from_group_map(
    df: pd.DataFrame,
    group_to_fold: dict[str, int],
) -> list[tuple[int, np.ndarray, np.ndarray]]:
    fold_ids = df["group_id"].map(group_to_fold)
    if fold_ids.isna().any():
        missing = sorted(df.loc[fold_ids.isna(), "group_id"].unique())[:5]
        raise RuntimeError(f"Missing groups in fold map: {missing}")

    folds = []
    all_indices = np.arange(len(df))
    for fold_idx in range(1, N_SPLITS + 1):
        test_mask = fold_ids.to_numpy(dtype=int) == fold_idx
        test_idx = all_indices[test_mask]
        train_idx = all_indices[~test_mask]
        if len(test_idx) == 0 or len(train_idx) == 0:
            raise RuntimeError(f"Fold {fold_idx} has empty train or test split.")
        train_groups = set(df.iloc[train_idx]["group_id"])
        test_groups = set(df.iloc[test_idx]["group_id"])
        overlap = train_groups.intersection(test_groups)
        if overlap:
            raise RuntimeError(f"Fold {fold_idx} has leaked groups: {sorted(overlap)[:5]}")
        folds.append((fold_idx, train_idx, test_idx))
    return folds


def evaluate_config(
    config: ClippingConfig,
    config_df: pd.DataFrame,
    feature_columns: list[str],
    group_to_fold: dict[str, int],
    experiment_dir: Path,
    base_n_samples: int,
) -> dict[str, object]:
    print(f"\n[eval] {config.name}: {config.display_name}")
    x = config_df[feature_columns].to_numpy(dtype=np.float64)
    y = config_df["label"].to_numpy(dtype=int)
    splits = split_indices_from_group_map(config_df, group_to_fold)

    model_template = make_model()
    y_pred = np.empty_like(y)
    tested = np.zeros(len(y), dtype=bool)
    fold_metric_rows = []
    importance_rows = []

    for fold_idx, train_idx, test_idx in splits:
        model = clone(model_template)
        model.set_params(random_state=RANDOM_STATE + fold_idx)
        model.fit(x[train_idx], y[train_idx])
        pred = model.predict(x[test_idx])
        y_pred[test_idx] = pred
        tested[test_idx] = True

        fold_metric_rows.append(
            {
                "config": config.name,
                "display_name": config.display_name,
                "fold": fold_idx,
                "n_train": int(len(train_idx)),
                "n_test": int(len(test_idx)),
                "n_train_groups": int(config_df.iloc[train_idx]["group_id"].nunique()),
                "n_test_groups": int(config_df.iloc[test_idx]["group_id"].nunique()),
                "n_test_high_clip_windows": int(
                    config_df.iloc[test_idx]["high_clip_gt_5pct"].sum()
                ),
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
            f"acc={fold_metric_rows[-1]['accuracy']:.4f}, "
            f"test_high_clip={fold_metric_rows[-1]['n_test_high_clip_windows']}"
        )

    if not tested.all():
        raise RuntimeError("Some rows were not evaluated by any test fold.")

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
        "drop_high_clip_windows": config.drop_high_clip_windows,
        "include_high_clip_feature": config.include_high_clip_feature,
        "n_samples": int(len(y)),
        "n_removed_windows": int(base_n_samples - len(y)),
        "n_features": int(len(feature_columns)),
        "n_groups": int(config_df["group_id"].nunique()),
        "n_high_clip_windows_gt_5pct": int(config_df["high_clip_gt_5pct"].sum()),
        "high_clip_window_ratio": float(config_df["high_clip_gt_5pct"].mean()),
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

    plot_confusion_matrix(cm, config, experiment_dir)
    plot_feature_importance(importance_df, config, experiment_dir)

    return {
        "summary": summary,
        "fold_metrics": fold_metrics,
        "classification_report": report_rows,
        "confusion_matrix": cm_rows,
        "feature_importance": importance_df,
    }


def classification_report_rows(
    config: ClippingConfig,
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
    config: ClippingConfig,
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
    config: ClippingConfig,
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


def build_class_metric_delta(classification_report_df: pd.DataFrame) -> pd.DataFrame:
    class_rows = classification_report_df[
        classification_report_df["label"].isin(TARGET_NAMES)
    ].copy()
    baseline = class_rows[class_rows["config"] == "01_all_windows"][
        ["label", "precision", "recall", "f1_score"]
    ].rename(
        columns={
            "precision": "baseline_precision",
            "recall": "baseline_recall",
            "f1_score": "baseline_f1_score",
        }
    )
    merged = class_rows.merge(baseline, on="label", how="left")
    merged["delta_precision_vs_all_windows"] = (
        merged["precision"] - merged["baseline_precision"]
    )
    merged["delta_recall_vs_all_windows"] = merged["recall"] - merged["baseline_recall"]
    merged["delta_f1_vs_all_windows"] = merged["f1_score"] - merged["baseline_f1_score"]
    return merged[
        [
            "config",
            "display_name",
            "label",
            "support",
            "precision",
            "recall",
            "f1_score",
            "delta_precision_vs_all_windows",
            "delta_recall_vs_all_windows",
            "delta_f1_vs_all_windows",
        ]
    ]


def plot_confusion_matrix(cm: np.ndarray, config: ClippingConfig, experiment_dir: Path) -> None:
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
    fig.savefig(experiment_dir / f"confusion_matrix_{config.name}.png", dpi=200)
    if config.name == PRIMARY_RESULT_CONFIG:
        fig.savefig(experiment_dir / "confusion_matrix_group_cv.png", dpi=200)
    plt.close(fig)


def plot_feature_importance(
    importance_df: pd.DataFrame,
    config: ClippingConfig,
    experiment_dir: Path,
) -> None:
    top = importance_df.head(20).iloc[::-1]
    fig, ax = plt.subplots(figsize=(9, 7))
    ax.barh(top["feature"], top["importance_mean"], color="#4c78a8")
    ax.set_xlabel("Mean impurity importance across folds")
    ax.set_title(f"Top feature importance - {config.display_name}")
    fig.tight_layout()
    fig.savefig(experiment_dir / f"feature_importance_{config.name}.png", dpi=200)
    plt.close(fig)


def plot_clipping_by_label(label_df: pd.DataFrame, experiment_dir: Path) -> None:
    labels = label_df["label_name"].tolist()
    x = np.arange(len(labels))
    width = 0.36

    fig, ax = plt.subplots(figsize=(8, 5))
    ax.bar(
        x - width / 2,
        label_df["clip_ratio"] * 100,
        width,
        color="#4c78a8",
        label="Sample clip ratio",
    )
    ax.bar(
        x + width / 2,
        label_df["high_clip_window_ratio"] * 100,
        width,
        color="#f58518",
        label="Windows > 5%",
    )
    ax.set_xticks(x, labels)
    ax.set_ylabel("Percent")
    ax.set_title("Clipping by label")
    ax.grid(axis="y", alpha=0.25)
    ax.legend()
    fig.tight_layout()
    fig.savefig(experiment_dir / "clipping_by_label.png", dpi=200)
    plt.close(fig)


def plot_top_clipping_sources(source_df: pd.DataFrame, experiment_dir: Path) -> None:
    top = source_df.head(20).copy()
    top["source"] = top.apply(
        lambda row: f"{Path(row['source_file']).name}:c{int(row['source_column'])}",
        axis=1,
    )
    top = top.iloc[::-1]

    fig, ax = plt.subplots(figsize=(10, 8))
    colors = top["label_name"].map({"Xanh": "#4c78a8", "Chin": "#f58518", "Vua": "#54a24b"})
    ax.barh(top["source"], top["clip_ratio"] * 100, color=colors.fillna("#777777"))
    ax.set_xlabel("Sample clip ratio (%)")
    ax.set_title("Top clipping sources")
    ax.grid(axis="x", alpha=0.25)
    fig.tight_layout()
    fig.savefig(experiment_dir / "top_clipping_sources.png", dpi=200)
    plt.close(fig)


def plot_clip_ratio_distribution(df: pd.DataFrame, experiment_dir: Path) -> None:
    data = [df.loc[df["label"] == label, "clip_ratio"] * 100 for label in LABEL_ORDER]
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.boxplot(data, tick_labels=TARGET_NAMES, showfliers=False)
    ax.set_ylabel("Window clip ratio (%)")
    ax.set_title("Window clipping distribution by label")
    ax.grid(axis="y", alpha=0.25)
    fig.tight_layout()
    fig.savefig(experiment_dir / "clip_ratio_distribution_by_label.png", dpi=200)
    plt.close(fig)


def plot_metric_summary(summary_df: pd.DataFrame, experiment_dir: Path) -> None:
    plot_df = summary_df.sort_values("config")
    labels = plot_df["display_name"].tolist()
    x = np.arange(len(labels))

    fig, ax = plt.subplots(figsize=(10, 6))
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
    ax.set_title("Clipping ablation")
    ax.set_xticks(x, labels, rotation=20, ha="right")
    ax.grid(axis="y", alpha=0.25)
    ax.legend()
    fig.tight_layout()
    fig.savefig(experiment_dir / "metrics_comparison.png", dpi=200)
    plt.close(fig)


def write_feature_schema(
    experiment_dir: Path,
    base_feature_columns: list[str],
    selected_by_config: dict[str, list[str]],
    clip_threshold: float,
) -> None:
    write_json(
        experiment_dir / "feature_schema.json",
        {
            "metadata_columns": METADATA_COLUMNS,
            "metadata_excluded_from_X": METADATA_EXCLUDED_FROM_X,
            "base_feature_count": len(base_feature_columns),
            "base_feature_columns": base_feature_columns,
            "clip_threshold": clip_threshold,
            "diagnostic_feature": {
                "name": "high_clip_gt_5pct",
                "definition": "1 when clip_ratio is greater than clip_threshold, else 0",
                "used_only_in_config": "03_keep_high_clip_flag",
            },
            "configs": {
                config.name: {
                    "display_name": config.display_name,
                    "description": config.description,
                    "drop_high_clip_windows": config.drop_high_clip_windows,
                    "include_high_clip_feature": config.include_high_clip_feature,
                    "selected_feature_count": len(selected_by_config[config.name]),
                    "selected_features": selected_by_config[config.name],
                }
                for config in CONFIGS
            },
        },
    )


def write_snapshot_and_metadata(
    experiment_dir: Path,
    feature_path: Path,
    base_df: pd.DataFrame,
    label_summary: pd.DataFrame,
    source_summary: pd.DataFrame,
    summary_df: pd.DataFrame,
    fold_metrics_df: pd.DataFrame,
    splitter_name: str,
    selected_by_config: dict[str, list[str]],
    clip_threshold: float,
    start_time: datetime,
    elapsed_seconds: float,
) -> None:
    label_distribution = (
        base_df["label"].value_counts().sort_index().astype(int).to_dict()
    )
    best_row = summary_df.sort_values("f1_macro_mean", ascending=False).iloc[0]
    primary_row = summary_df.loc[summary_df["config"] == PRIMARY_RESULT_CONFIG].iloc[0]
    model_params = make_model().get_params()
    git_info = git_metadata()
    feature_counts_by_config = {
        config_name: int(len(features))
        for config_name, features in selected_by_config.items()
    }
    reproducibility = {
        "feature_file": relative_path(feature_path),
        "n_samples": int(primary_row["n_samples"]),
        "n_features": int(primary_row["n_features"]),
        "feature_counts_by_config": feature_counts_by_config,
        "label_distribution": {str(k): int(v) for k, v in label_distribution.items()},
        "metadata_excluded_from_X": METADATA_EXCLUDED_FROM_X,
        "split": {
            "strategy": splitter_name,
            "n_splits": N_SPLITS,
            "group_key": describe_group_key(base_df),
            "group_column": "group_id",
            "fold_assignment_file": "fold_assignments.csv",
            "no_group_overlap_checked": True,
            "same_group_fold_map_used_for_all_configs": True,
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
        "name": "signal_quality_clipping_ablation",
        "date": start_time.date().isoformat(),
        "created_by_script": relative_path(Path(__file__)),
        "reproducibility": reproducibility,
        "description": (
            "Analyze clipping at -32768 and 32767 using v3 window metadata, "
            "then compare all windows, dropping high clipping windows, and "
            "keeping high clipping windows with a diagnostic flag."
        ),
        "dataset": {
            "base_feature_file": relative_path(feature_path),
            "n_samples": int(len(base_df)),
            "n_groups": int(base_df["group_id"].nunique()),
            "label_distribution": {str(k): int(v) for k, v in label_distribution.items()},
            "metadata_excluded_from_X": METADATA_EXCLUDED_FROM_X,
            "group_key": describe_group_key(base_df),
            "clip_threshold": clip_threshold,
            "total_clip_count": int(base_df["clip_count"].sum()),
            "overall_clip_ratio": float(base_df["clip_count"].sum() / (len(base_df) * WINDOW_SIZE)),
            "high_clip_windows_gt_5pct": int(base_df["high_clip_gt_5pct"].sum()),
            "high_clip_window_ratio": float(base_df["high_clip_gt_5pct"].mean()),
        },
        "cv": {
            "strategy": splitter_name,
            "n_splits": N_SPLITS,
            "group_column": "group_id",
            "primary_metric": "f1_macro_mean",
            "no_group_overlap_checked": True,
            "same_group_fold_map_used_for_all_configs": True,
        },
        "model": {
            "name": "RandomForestClassifier",
            "params": model_params,
        },
        "configs": [
            {
                "name": config.name,
                "display_name": config.display_name,
                "drop_high_clip_windows": config.drop_high_clip_windows,
                "include_high_clip_feature": config.include_high_clip_feature,
                "selected_feature_count": len(selected_by_config[config.name]),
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
        "clipping_by_label": label_summary.to_dict(orient="records"),
        "top_clipping_sources": source_summary.head(10).to_dict(orient="records"),
        "artifacts": [
            "clipping_by_label.csv",
            "clipping_by_source.csv",
            "clipping_by_window.csv",
            "metrics_summary.csv",
            "fold_metrics.csv",
            "classification_report.csv",
            "class_metric_delta.csv",
            "confusion_matrices.csv",
            "confusion_matrix_group_cv.png",
            "feature_importance.csv",
            "fold_assignments.csv",
            "feature_schema.json",
            "training_metadata.json",
            "notes.md",
            "clipping_by_label.png",
            "clip_ratio_distribution_by_label.png",
            "top_clipping_sources.png",
            "metrics_comparison.png",
        ],
        "git": git_info,
    }

    metadata = {
        "run_started_at": start_time.isoformat(timespec="seconds"),
        "run_elapsed_seconds": elapsed_seconds,
        "python": sys.version,
        "experiment_dir": relative_path(experiment_dir),
        "created_by_script": relative_path(Path(__file__)),
        "reproducibility": reproducibility,
        "base_feature_path": relative_path(feature_path),
        "feature_file": relative_path(feature_path),
        "n_samples": int(primary_row["n_samples"]),
        "n_features": int(primary_row["n_features"]),
        "feature_counts_by_config": feature_counts_by_config,
        "label_distribution": {str(k): int(v) for k, v in label_distribution.items()},
        "metadata_excluded_from_X": METADATA_EXCLUDED_FROM_X,
        "split": reproducibility["split"],
        "clip_threshold": clip_threshold,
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

    write_json(experiment_dir / "snapshot.json", snapshot)
    write_json(experiment_dir / "training_metadata.json", metadata)


def write_notes(
    experiment_dir: Path,
    label_summary: pd.DataFrame,
    summary_df: pd.DataFrame,
    class_delta_df: pd.DataFrame,
    clip_threshold: float,
    group_key_description: str,
    start_time: datetime,
    elapsed_seconds: float,
) -> None:
    ordered = summary_df.sort_values("config").copy()
    baseline = ordered.loc[ordered["config"] == "01_all_windows"].iloc[0]
    drop_cfg = ordered.loc[ordered["config"] == "02_drop_clip_ratio_gt_5pct"].iloc[0]
    flag_cfg = ordered.loc[ordered["config"] == "03_keep_high_clip_flag"].iloc[0]
    drop_delta = drop_cfg["f1_macro_mean"] - baseline["f1_macro_mean"]
    flag_delta = flag_cfg["f1_macro_mean"] - baseline["f1_macro_mean"]

    highest_clip_label = label_summary.sort_values("clip_ratio", ascending=False).iloc[0]
    lowest_clip_label = label_summary.sort_values("clip_ratio", ascending=True).iloc[0]
    high_window_label = label_summary.sort_values(
        "high_clip_window_ratio",
        ascending=False,
    ).iloc[0]

    class_lines = []
    for _, row in label_summary.sort_values("label").iterrows():
        class_lines.append(
            "- "
            f"{row['label_name']}: clip_ratio={row['clip_ratio']:.4%}, "
            f"windows >5%={int(row['high_clip_windows_gt_5pct'])}/"
            f"{int(row['n_windows'])} ({row['high_clip_window_ratio']:.2%}), "
            f"p95_window_clip_ratio={row['p95_window_clip_ratio']:.4%}."
        )

    metric_lines = []
    for _, row in ordered.iterrows():
        delta = row["f1_macro_mean"] - baseline["f1_macro_mean"]
        metric_lines.append(
            "| "
            f"{row['display_name']} | "
            f"{int(row['n_samples'])} | "
            f"{int(row['n_features'])} | "
            f"{row['f1_macro_mean']:.4f} +/- {row['f1_macro_std']:.4f} | "
            f"{row['accuracy_mean']:.4f} | "
            f"{row['balanced_accuracy_mean']:.4f} | "
            f"{delta:+.4f} |"
        )

    class_delta_lines = []
    for _, row in class_delta_df[
        class_delta_df["config"].isin(["02_drop_clip_ratio_gt_5pct", "03_keep_high_clip_flag"])
    ].iterrows():
        class_delta_lines.append(
            "- "
            f"{row['display_name']} / {row['label']}: "
            f"F1={row['f1_score']:.4f} "
            f"(delta {row['delta_f1_vs_all_windows']:+.4f}), "
            f"recall_delta={row['delta_recall_vs_all_windows']:+.4f}."
        )

    if drop_delta > 0.01:
        drop_interpretation = (
            "Dropping high-clipping windows improves the main metric, so clipping "
            "is likely adding harmful distortion in the current training set."
        )
    elif drop_delta < -0.01:
        drop_interpretation = (
            "Dropping high-clipping windows reduces the main metric. This does not "
            "prove clipping is useful signal; it may mean high-clipping windows are "
            "class-correlated or that removing them changes the train/test support."
        )
    else:
        drop_interpretation = (
            "Dropping high-clipping windows changes the main metric only slightly."
        )

    flag_interpretation = (
        "The high-clip flag is diagnostic only. If it improves performance, the model "
        "may be exploiting clipping as a class-correlated artifact."
        if flag_delta > 0.005
        else "The high-clip flag does not materially improve the main metric in this run."
    )

    lines = [
        "# Notes - v4 signal quality clipping ablation",
        "",
        f"- Run date: {start_time.isoformat(timespec='seconds')}",
        f"- Main split: group-level 5-fold CV by `{group_key_description}`.",
        "- Main model: RandomForestClassifier with balanced class weights.",
        "- Raw CSV files were not read or modified by this script.",
        "- Base feature file was read from `data/processed/durian_features_v3_all_columns.csv`.",
        "- `clip_count`, `clip_ratio`, source metadata, and group metadata were excluded from X except for the diagnostic binary flag in config 03.",
        "- Canonical group-CV confusion matrix: `confusion_matrix_group_cv.png` (from the all-windows primary configuration).",
        f"- High clipping threshold: clip_ratio > {clip_threshold:.0%}.",
        f"- Runtime: {elapsed_seconds:.1f} seconds.",
        "",
        "## Clipping by class",
        "",
        *class_lines,
        "",
        "Quick read:",
        "",
        f"- Highest sample clip ratio: {highest_clip_label['label_name']} at {highest_clip_label['clip_ratio']:.4%}.",
        f"- Lowest sample clip ratio: {lowest_clip_label['label_name']} at {lowest_clip_label['clip_ratio']:.4%}.",
        f"- Most high-clipping windows: {high_window_label['label_name']} at {high_window_label['high_clip_window_ratio']:.2%}.",
        "",
        "## Metric summary",
        "",
        "| Config | Windows | Features | F1-macro mean | Accuracy mean | Balanced accuracy mean | Delta F1 vs all |",
        "|---|---:|---:|---:|---:|---:|---:|",
        *metric_lines,
        "",
        "## Class metric deltas",
        "",
        *class_delta_lines,
        "",
        "## Interpretation",
        "",
        f"- Drop high clipping delta vs all windows: {drop_delta:+.4f} F1-macro. {drop_interpretation}",
        f"- Keep + high-clip flag delta vs all windows: {flag_delta:+.4f} F1-macro. {flag_interpretation}",
        "- Because clipping is uneven by class, it remains a data-quality risk even if filtering does not improve CV.",
        "- Treat results as group-level CV on the current signals, not as an independent fruit/session test.",
    ]

    (experiment_dir / "notes.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    args = parse_args()
    start_time = datetime.now()
    overall_start = perf_counter()
    feature_path = args.feature_path.resolve()
    experiment_dir = args.experiment_dir.resolve()
    clip_threshold = float(args.clip_threshold)
    experiment_dir.mkdir(parents=True, exist_ok=True)

    print("=" * 80)
    print("V4 signal quality clipping ablation")
    print("=" * 80)
    print(f"Experiment dir : {experiment_dir}")
    print(f"Base features  : {feature_path}")
    print(f"Clip threshold : {clip_threshold:.2%}")

    base_df, base_feature_columns = load_feature_frame(feature_path, clip_threshold)
    clipping_reports = write_clipping_reports(base_df, experiment_dir, clip_threshold)
    plot_clipping_by_label(clipping_reports["label"], experiment_dir)
    plot_top_clipping_sources(clipping_reports["source"], experiment_dir)
    plot_clip_ratio_distribution(base_df, experiment_dir)

    group_to_fold, splitter_name = make_group_fold_map(base_df[METADATA_COLUMNS].copy())

    summary_rows = []
    fold_metrics_frames = []
    report_rows = []
    cm_rows = []
    importance_frames = []
    selected_by_config: dict[str, list[str]] = {}
    config_frames: dict[str, pd.DataFrame] = {}

    for config in CONFIGS:
        config_df, selected_features = frame_for_config(
            base_df,
            base_feature_columns,
            config,
            clip_threshold,
        )
        selected_by_config[config.name] = selected_features
        config_frames[config.name] = config_df[
            ["group_id", "window_id", "clip_count", "clip_ratio", "high_clip_gt_5pct"]
        ].copy()

        result = evaluate_config(
            config,
            config_df,
            selected_features,
            group_to_fold,
            experiment_dir,
            len(base_df),
        )
        summary_rows.append(result["summary"])
        fold_metrics_frames.append(result["fold_metrics"])
        report_rows.extend(result["classification_report"])
        cm_rows.extend(result["confusion_matrix"])
        importance_frames.append(result["feature_importance"])
        del config_df
        gc.collect()

    fold_assignments = save_fold_assignments(
        base_df,
        config_frames,
        group_to_fold,
        experiment_dir,
        clip_threshold,
    )
    del fold_assignments

    summary_df = pd.DataFrame(summary_rows).sort_values("config")
    fold_metrics_df = pd.concat(fold_metrics_frames, ignore_index=True)
    classification_report_df = pd.DataFrame(report_rows)
    class_delta_df = build_class_metric_delta(classification_report_df)
    confusion_matrices_df = pd.DataFrame(cm_rows)
    feature_importance_df = pd.concat(importance_frames, ignore_index=True)

    summary_df.to_csv(experiment_dir / "metrics_summary.csv", index=False)
    fold_metrics_df.to_csv(experiment_dir / "fold_metrics.csv", index=False)
    classification_report_df.to_csv(experiment_dir / "classification_report.csv", index=False)
    class_delta_df.to_csv(experiment_dir / "class_metric_delta.csv", index=False)
    confusion_matrices_df.to_csv(experiment_dir / "confusion_matrices.csv", index=False)
    feature_importance_df.to_csv(experiment_dir / "feature_importance.csv", index=False)
    plot_metric_summary(summary_df, experiment_dir)
    write_feature_schema(
        experiment_dir,
        base_feature_columns,
        selected_by_config,
        clip_threshold,
    )

    elapsed_seconds = perf_counter() - overall_start
    write_snapshot_and_metadata(
        experiment_dir=experiment_dir,
        feature_path=feature_path,
        base_df=base_df,
        label_summary=clipping_reports["label"],
        source_summary=clipping_reports["source"],
        summary_df=summary_df,
        fold_metrics_df=fold_metrics_df,
        splitter_name=splitter_name,
        selected_by_config=selected_by_config,
        clip_threshold=clip_threshold,
        start_time=start_time,
        elapsed_seconds=elapsed_seconds,
    )
    write_notes(
        experiment_dir=experiment_dir,
        label_summary=clipping_reports["label"],
        summary_df=summary_df,
        class_delta_df=class_delta_df,
        clip_threshold=clip_threshold,
        group_key_description=describe_group_key(base_df),
        start_time=start_time,
        elapsed_seconds=elapsed_seconds,
    )

    print("\n" + "=" * 80)
    print("Clipping by label")
    print("=" * 80)
    print(
        clipping_reports["label"][
            [
                "label_name",
                "n_windows",
                "clip_count",
                "clip_ratio",
                "high_clip_windows_gt_5pct",
                "high_clip_window_ratio",
            ]
        ].to_string(index=False)
    )
    print("\n" + "=" * 80)
    print("Metric summary")
    print("=" * 80)
    print(
        summary_df[
            [
                "config",
                "n_samples",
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
