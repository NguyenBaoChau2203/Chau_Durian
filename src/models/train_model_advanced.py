"""
train_model_advanced.py
========================
Hu n luy n n ng cao   So s nh RF vs SVM vs XGBoost v i Cross-Validation.

N ng c p so v i train_model.py (b n g c):
  - StandardScaler   chu n h a features (quan tr ng cho SVM)
  - Stratified K-Fold Cross-Validation (k=5)
  - X  l  Data Imbalance b ng SMOTE + class_weight='balanced'
  - So s nh 3 thu t to n: Random Forest, SVM, XGBoost
  - B o c o  y  : Accuracy, F1 (macro), Precision, Recall
  - Feature Importance chart
  - Confusion Matrix cho model t t nh t

T c gi : Auto-generated   Nghi n c u ph n lo i s u ri ng b ng  m thanh g .
"""

import warnings
warnings.filterwarnings('ignore')

import argparse
import sys
from time import perf_counter
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')  # Non-interactive backend, tr nh l i tr n server/terminal
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path
import joblib
import json
from datetime import datetime

from sklearn.model_selection import GroupKFold, StratifiedShuffleSplit, cross_validate, cross_val_predict
from sklearn.preprocessing import StandardScaler
from sklearn.ensemble import RandomForestClassifier
from sklearn.svm import SVC
from sklearn.metrics import (
    accuracy_score, classification_report, confusion_matrix,
    f1_score, precision_score, recall_score, make_scorer
)
from sklearn.pipeline import Pipeline

# Th  import XGBoost v  SMOTE   n u ch a c i th  b o l i r 
try:
    from xgboost import XGBClassifier
    HAS_XGBOOST = True
except ImportError:
    HAS_XGBOOST = False
    print("[!] XGBoost ch a  c c i. Ch y: pip install xgboost")

try:
    from imblearn.over_sampling import SMOTE
    from imblearn.pipeline import Pipeline as ImbPipeline
    HAS_SMOTE = True
except ImportError:
    HAS_SMOTE = False
    print("[!] imbalanced-learn ch a  c c i. Ch y: pip install imbalanced-learn")


# ==============================================================================
# C u h nh
# ==============================================================================
BASE_DIR = Path(__file__).resolve().parents[2]
DATA_PATH = BASE_DIR / "data" / "processed" / "durian_features_v3_all_columns.csv"
MODELS_DIR = BASE_DIR / "models"
PLOTS_DIR = BASE_DIR / "reports" / "figures"
N_FOLDS = 5
RANDOM_STATE = 42
TEST_SIZE = 0.2
MIN_TEST_GROUP_RATIO = 0.15
CV_N_JOBS = 1
LABEL_NAMES = {0: "Xanh", 1: "Chin", 2: "Vua"}
EXPECTED_METADATA_COLUMNS = [
    'source_file', 'source_column', 'raw_label', 'label', 'window_id',
    'start_sample', 'end_sample', 'group_id', 'clip_count', 'clip_ratio'
]
TARGET_COLUMN = 'label'
DEFAULT_MODELS = ("rf", "svm", "xgb")

if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from src.utils.run_history import (
    EvaluationProtocol,
    artifact_reference,
    canonical_evaluation_protocol,
    create_run_context,
    finalize_run_context,
    repo_relative,
    write_json,
    write_matrix_csv,
)
from src.utils.train_profiles import (
    KNOWN_TRAIN_PROFILES,
    PROFILE_TO_CONFIG,
    ResolvedProfile,
    infer_train_profile_from_legacy,
)

def _profile_argparse_error(message: str, parser=None) -> None:
    if parser is not None:
        parser.error(message)
    print(f"error: {message}", file=sys.stderr)
    raise SystemExit(2)

def resolve_train_profile(args, parser=None) -> ResolvedProfile:
    profile = getattr(args, "train_profile", None)
    run_mode = getattr(args, "run_mode", None)
    xgb_device = getattr(args, "xgb_device", None) or "cpu"

    if profile:
        cfg = PROFILE_TO_CONFIG[profile]
        if run_mode == "smoke":
            _profile_argparse_error("--run-mode=smoke is not a valid mode for any --train-profile (smoke runs must omit --train-profile)", parser)
        if run_mode is not None and run_mode != cfg["run_mode"]:
            _profile_argparse_error(f"--train-profile={profile} requires --run-mode={cfg['run_mode']}, got --run-mode={run_mode}", parser)
        if getattr(args, "_xgb_device_explicit", False) and xgb_device != cfg["xgb_device"]:
            _profile_argparse_error(f"--train-profile={profile} requires --xgb-device={cfg['xgb_device']}, got --xgb-device={xgb_device}", parser)
        resolved = ResolvedProfile(
            train_profile=profile,
            run_mode=cfg["run_mode"],
            xgb_device=cfg["xgb_device"],
            speed_mode=cfg["speed_mode"],
            device_mode=cfg["device_mode"],
        )
    else:
        run_mode = run_mode or ("full" if set(args.selected_models) == set(DEFAULT_MODELS) else "quick")
        train_profile, speed_mode, device_mode = infer_train_profile_from_legacy(run_mode, xgb_device)
        resolved = ResolvedProfile(
            train_profile=train_profile,
            run_mode=run_mode,
            xgb_device=xgb_device,
            speed_mode=speed_mode,
            device_mode=device_mode,
        )

    args.run_mode = resolved.run_mode
    args.xgb_device = resolved.xgb_device
    args.resolved_profile = resolved
    return resolved


def parse_args(argv=None):
    parser = argparse.ArgumentParser(
        description="Train leakage-aware durian ripeness models.",
    )
    parser.add_argument(
        "--models",
        default=",".join(DEFAULT_MODELS),
        help=(
            "Comma-separated model keys to run. Available: rf, svm, xgb. "
            "Use rf,xgb for a faster demo run; rf,svm,xgb for full comparison."
        ),
    )
    parser.add_argument(
        "--xgb-device",
        choices=("cpu", "cuda"),
        default=None,
        help=(
            "Device for XGBoost only. CPU is the reproducible default; cuda uses "
            "the NVIDIA GPU when the installed XGBoost build supports it."
        ),
    )
    parser.add_argument(
        "--train-profile",
        choices=tuple(sorted(KNOWN_TRAIN_PROFILES)),
        default=None,
        help="Training profile: quick_cpu, quick_gpu, full_cpu, or full_gpu.",
    )
    parser.add_argument(
        "--run-mode",
        choices=("smoke", "quick", "full"),
        default=None,
        help=(
            "Run-history mode. smoke is for plumbing checks, quick is for exploration, "
            "and full is the candidate for report-grade if metadata is complete."
        ),
    )
    parser.add_argument(
        "--experiment-slug",
        default="advanced-training",
        help="Short slug added to the run-history folder name.",
    )
    parser.add_argument(
        "--run-note",
        default="",
        help="Optional note saved into the run-history record.",
    )
    parser.add_argument(
        "--no-run-history",
        action="store_true",
        help="Disable writing experiments/run_history outputs for this run.",
    )
    parser.add_argument(
        "--smoke-test",
        action="store_true",
        help=(
            "Run on a small group-aware sample and write outputs inside the run folder. "
            "Use this to validate quick/full run-history plumbing without replacing the main model artifacts."
        ),
    )
    parser.add_argument(
        "--smoke-groups-per-label",
        type=int,
        default=6,
        help="Number of source groups per label to keep when --smoke-test is enabled.",
    )
    argv_for_detection = sys.argv[1:] if argv is None else list(argv)
    args = parser.parse_args(argv_for_detection)
    args._xgb_device_explicit = any(
        item == "--xgb-device" or item.startswith("--xgb-device=")
        for item in argv_for_detection
    )
    selected = tuple(
        item.strip().lower()
        for item in args.models.split(",")
        if item.strip()
    )
    valid = set(DEFAULT_MODELS)
    invalid = [item for item in selected if item not in valid]
    if invalid:
        raise ValueError(f"Invalid --models entries: {invalid}. Valid: {sorted(valid)}")
    if not selected:
        raise ValueError("--models must include at least one model key.")
    args.selected_models = selected
    resolve_train_profile(args, parser)
    return args


# ==============================================================================
# H m t o c c models c n so s nh
# ==============================================================================
def get_expected_feature_columns(df):
    """Whitelists only acoustic features and rejects unexpected columns."""
    missing_metadata = [col for col in EXPECTED_METADATA_COLUMNS if col not in df.columns]
    if missing_metadata:
        raise RuntimeError(f"Missing required metadata columns: {missing_metadata}")

    unexpected = [
        col for col in df.columns
        if col not in EXPECTED_METADATA_COLUMNS + [TARGET_COLUMN]
        and not col.startswith(('Raw_', 'L1_', 'L2_', 'L3_'))
    ]
    if unexpected:
        raise RuntimeError(
            "Unexpected non-acoustic columns found in feature file: "
            f"{unexpected[:10]}" + ("..." if len(unexpected) > 10 else "")
        )

    feature_cols = [
        col for col in df.columns
        if col not in EXPECTED_METADATA_COLUMNS + [TARGET_COLUMN]
        and col.startswith(('Raw_', 'L1_', 'L2_', 'L3_'))
    ]
    if not feature_cols:
        raise RuntimeError("No acoustic feature columns were found after whitelisting.")
    return feature_cols


def validate_feature_matrix(df, feature_cols):
    """Fail fast on NaN, Inf, or non-numeric feature values."""
    features = df[feature_cols].copy()
    for col in feature_cols:
        features[col] = pd.to_numeric(features[col], errors='coerce')

    non_numeric_cols = [
        col for col in feature_cols
        if df[col].notna().any() and features[col].isna().any()
    ]
    if non_numeric_cols:
        raise RuntimeError(
            f"Non-numeric values detected in feature columns: {non_numeric_cols[:10]}"
        )

    values = features.to_numpy(dtype=np.float64)
    if not np.isfinite(values).all():
        bad_mask = ~np.isfinite(values)
        row_idx, col_idx = np.argwhere(bad_mask)[0]
        raise RuntimeError(
            f"Non-finite value detected at row={int(row_idx)}, "
            f"feature={feature_cols[int(col_idx)]!r}, value={features.iat[int(row_idx), int(col_idx)]!r}"
        )

    return features


def build_models(selected_models=None, xgb_device="cpu"):
    """
    T o dictionary ch a c c model c n so s nh.
    M i model  c wrap trong Pipeline c  StandardScaler.
    N u c  SMOTE, d ng ImbPipeline   oversample trong m i fold.
    """
    selected_models = set(selected_models or DEFAULT_MODELS)
    models = {}
    
    # --- Random Forest ---
    if "rf" in selected_models:
        rf = RandomForestClassifier(
            n_estimators=500,
            class_weight='balanced',   # X  l  m t c n b ng d  li u
            random_state=RANDOM_STATE,
            n_jobs=-1
        )
        if HAS_SMOTE:
            models["Random Forest + SMOTE"] = ImbPipeline([
                ('scaler', StandardScaler()),
                ('smote', SMOTE(random_state=RANDOM_STATE)),
                ('clf', rf)
            ])
        else:
            models["Random Forest (balanced)"] = Pipeline([
                ('scaler', StandardScaler()),
                ('clf', rf)
            ])
    
    # --- SVM ---
    if "svm" in selected_models:
        svm = SVC(
            kernel='rbf',
            class_weight='balanced',
            probability=True,          # C n cho predict_proba()
            random_state=RANDOM_STATE
        )
        if HAS_SMOTE:
            models["SVM (RBF) + SMOTE"] = ImbPipeline([
                ('scaler', StandardScaler()),
                ('smote', SMOTE(random_state=RANDOM_STATE)),
                ('clf', svm)
            ])
        else:
            models["SVM (RBF, balanced)"] = Pipeline([
                ('scaler', StandardScaler()),
                ('clf', svm)
            ])
    
    # --- XGBoost ---
    if "xgb" in selected_models and HAS_XGBOOST:
        xgb_params = {
            "n_estimators": 500,
            "max_depth": 6,
            "learning_rate": 0.1,
            "use_label_encoder": False,
            "eval_metric": "mlogloss",
            "random_state": RANDOM_STATE,
            "n_jobs": -1,
            "verbosity": 0,
            "tree_method": "hist",
            "device": xgb_device,
        }
        xgb = XGBClassifier(
            **xgb_params,
        )
        if HAS_SMOTE:
            models["XGBoost + SMOTE"] = ImbPipeline([
                ('scaler', StandardScaler()),
                ('smote', SMOTE(random_state=RANDOM_STATE)),
                ('clf', xgb)
            ])
        else:
            models["XGBoost"] = Pipeline([
                ('scaler', StandardScaler()),
                ('clf', xgb)
            ])
    
    return models


# ==============================================================================
# H m cross-validation chi ti t
# ==============================================================================
def get_group_column(df):
    """Ch n c t c t nh m nh group   tr nh leakage gi a c c window c ng ngu n."""
    if 'group_id' in df.columns:
        return df['group_id']
    if 'source_file' in df.columns:
        return df['source_file']
    raise KeyError("Dataset must contain either 'group_id' or 'source_file' for group-aware CV.")


def build_group_cv(y, groups):
    """T o splitter aware theo nh m; ưu ti n stratified n u phi n b n sklearn h  tr ."""
    try:
        from sklearn.model_selection import StratifiedGroupKFold
        return StratifiedGroupKFold(n_splits=N_FOLDS, shuffle=True, random_state=RANDOM_STATE)
    except ImportError:
        return GroupKFold(n_splits=N_FOLDS)


def build_holdout_split(groups, y):
    """Create a group-aware holdout split that is closer to stratified class balance."""
    groups_array = groups.to_numpy() if hasattr(groups, 'to_numpy') else np.asarray(groups)
    y_array = np.asarray(y)
    unique_groups, group_inverse = np.unique(groups_array, return_inverse=True)
    group_labels = []
    group_sizes = []
    for group_idx, group_id in enumerate(unique_groups):
        mask = group_inverse == group_idx
        labels, counts = np.unique(y_array[mask], return_counts=True)
        dominant_label = int(labels[np.argmax(counts)])
        group_labels.append(dominant_label)
        group_sizes.append(int(mask.sum()))

    group_labels = np.asarray(group_labels)
    group_sizes = np.asarray(group_sizes)
    n_classes = len(np.unique(y_array))
    n_test_groups = max(n_classes, int(round(len(unique_groups) * TEST_SIZE)))
    n_test_groups = min(n_test_groups, max(1, len(unique_groups) - 1))

    target_test_counts = np.array([
        max(1, int(round(np.sum(y_array == label) * TEST_SIZE)))
        for label in sorted(LABEL_NAMES)
    ], dtype=float)

    best_test_groups = None
    best_score = None

    splitter = StratifiedShuffleSplit(
        n_splits=200,
        test_size=n_test_groups,
        random_state=RANDOM_STATE,
    )
    x_dummy = np.zeros(len(unique_groups), dtype=np.int8)
    for _, candidate_idx in splitter.split(x_dummy, group_labels):
        candidate_group_mask = np.zeros(len(unique_groups), dtype=bool)
        candidate_group_mask[candidate_idx] = True
        selected_mask = candidate_group_mask[group_inverse]
        test_y = y_array[selected_mask]

        test_counts = np.array([
            np.sum(test_y == label) for label in sorted(LABEL_NAMES)
        ], dtype=float)
        label_error = np.abs(test_counts - target_test_counts).sum()
        size_error = abs(len(test_y) - int(round(len(y_array) * TEST_SIZE)))
        group_error = abs((len(candidate_idx) / len(unique_groups)) - TEST_SIZE)
        score = label_error * 10.0 + size_error * 2.0 + group_error * 100.0

        if best_score is None or score < best_score:
            best_score = score
            best_test_groups = set(unique_groups[candidate_idx].tolist())

    if not best_test_groups:
        splitter = GroupKFold(n_splits=5)
        train_idx, test_idx = next(splitter.split(np.zeros(len(y_array)), y_array, groups=groups_array))
        train_groups = set(groups_array[train_idx])
        test_groups = set(groups_array[test_idx])
        if train_groups.intersection(test_groups):
            raise RuntimeError("Group leakage detected between train and holdout test split.")
        return train_idx, test_idx

    test_mask = np.isin(groups_array, list(best_test_groups))
    test_idx = np.flatnonzero(test_mask)
    train_idx = np.flatnonzero(~test_mask)

    train_groups = set(groups_array[train_idx])
    test_groups = set(groups_array[test_idx])
    if train_groups.intersection(test_groups):
        raise RuntimeError("Group leakage detected between train and holdout test split.")
    if len(test_idx) == 0 or len(train_idx) == 0:
        raise RuntimeError("Failed to build a non-empty holdout split.")

    return train_idx, test_idx


def build_smoke_sample(df, groups, y, groups_per_label):
    """Return a small but group-safe subset for fast plumbing validation."""
    if groups_per_label < 2:
        raise ValueError("--smoke-groups-per-label must be at least 2.")

    smoke_group_ids = []
    groups_series = groups.reset_index(drop=True)
    y_array = np.asarray(y)
    rng = np.random.default_rng(RANDOM_STATE)

    for label in sorted(LABEL_NAMES):
        label_groups = (
            pd.Series(groups_series[y_array == label])
            .drop_duplicates()
            .astype(str)
            .tolist()
        )
        if not label_groups:
            raise RuntimeError(f"No smoke-test groups found for label {label}.")
        label_groups = np.array(label_groups)
        selected_count = min(groups_per_label, len(label_groups))
        selected = rng.choice(label_groups, size=selected_count, replace=False)
        smoke_group_ids.extend(selected.tolist())

    smoke_mask = groups_series.astype(str).isin(smoke_group_ids)
    sampled = df.loc[smoke_mask.to_numpy()].reset_index(drop=True)
    if sampled.empty:
        raise RuntimeError("Smoke-test sampling produced an empty dataset.")
    return sampled


def evaluate_models(X, y, groups, models):
    """
     nh gi  c c models b ng group-aware Cross-Validation.
    
    Returns
    -------
    results : dict
        {model_name: {metric: [scores_per_fold]}}
    """
    cv = build_group_cv(y, groups)
    
    scoring = {
        'accuracy':  'accuracy',
        'f1_macro':  make_scorer(f1_score, average='macro', zero_division=0),
        'precision': make_scorer(precision_score, average='macro', zero_division=0),
        'recall':    make_scorer(recall_score, average='macro', zero_division=0),
    }
    
    results = {}
    
    for name, model in models.items():
        print(f"\n  Training: {name}...")
        print(f"  {'-' * 50}")
        
        cv_results = cross_validate(
            model, X, y,
            groups=groups,
            cv=cv,
            scoring=scoring,
            return_train_score=False,
            n_jobs=CV_N_JOBS,
        )
        
        acc_mean = cv_results['test_accuracy'].mean() * 100
        acc_std  = cv_results['test_accuracy'].std() * 100
        f1_mean  = cv_results['test_f1_macro'].mean() * 100
        f1_std   = cv_results['test_f1_macro'].std() * 100
        prec_mean = cv_results['test_precision'].mean() * 100
        rec_mean  = cv_results['test_recall'].mean() * 100
        
        print(f"  Accuracy  : {acc_mean:.2f}% (+/- {acc_std:.2f}%)")
        print(f"  F1 (macro): {f1_mean:.2f}% (+/- {f1_std:.2f}%)")
        print(f"  Precision : {prec_mean:.2f}%")
        print(f"  Recall    : {rec_mean:.2f}%")
        
        results[name] = {
            'accuracy_scores': cv_results['test_accuracy'].tolist(),
            'f1_scores': cv_results['test_f1_macro'].tolist(),
            'precision_scores': cv_results['test_precision'].tolist(),
            'recall_scores': cv_results['test_recall'].tolist(),
            'accuracy_mean': acc_mean,
            'accuracy_std': acc_std,
            'f1_mean': f1_mean,
            'f1_std': f1_std,
            'precision_mean': prec_mean,
            'recall_mean': rec_mean,
        }
    
    return results


# ==============================================================================
# H m v  bi u   so s nh c c models
# ==============================================================================
def plot_model_comparison(results, save_path):
    """V  bar chart so s nh Accuracy v  F1-Score c a c c models."""
    model_names = list(results.keys())
    accuracies  = [results[m]['accuracy_mean'] for m in model_names]
    acc_stds    = [results[m]['accuracy_std'] for m in model_names]
    f1_scores   = [results[m]['f1_mean'] for m in model_names]
    f1_stds     = [results[m]['f1_std'] for m in model_names]
    
    x = np.arange(len(model_names))
    width = 0.35
    
    fig, ax = plt.subplots(figsize=(12, 6))
    
    bars1 = ax.bar(x - width/2, accuracies, width, label='Accuracy (%)',
                   yerr=acc_stds, capsize=5, color='#2196F3', alpha=0.85)
    bars2 = ax.bar(x + width/2, f1_scores, width, label='F1-Score Macro (%)',
                   yerr=f1_stds, capsize=5, color='#FF9800', alpha=0.85)
    
    ax.set_ylabel('Score (%)', fontsize=12)
    ax.set_title('Model Comparison   Stratified 5-Fold Cross-Validation', fontsize=14, fontweight='bold')
    ax.set_xticks(x)
    ax.set_xticklabels(model_names, fontsize=10)
    ax.legend(fontsize=11)
    ax.set_ylim(0, 110)
    ax.grid(axis='y', alpha=0.3)
    
    # Ghi gi  tr  l n bar
    for bar in bars1:
        height = bar.get_height()
        ax.annotate(f'{height:.1f}%', xy=(bar.get_x() + bar.get_width()/2, height),
                    xytext=(0, 4), textcoords="offset points", ha='center', fontsize=9)
    for bar in bars2:
        height = bar.get_height()
        ax.annotate(f'{height:.1f}%', xy=(bar.get_x() + bar.get_width()/2, height),
                    xytext=(0, 4), textcoords="offset points", ha='center', fontsize=9)
    
    plt.tight_layout()
    plt.savefig(save_path, dpi=300)
    print(f"\n  [+] Saved comparison chart: {save_path}")


# ==============================================================================
# H m v  Confusion Matrix
# ==============================================================================
def plot_confusion_matrix(y_true, y_pred, model_name, save_path):
    """V  confusion matrix cho model t t nh t."""
    cm = confusion_matrix(y_true, y_pred, labels=[0, 1, 2])
    
    fig, ax = plt.subplots(figsize=(8, 6))
    sns.heatmap(cm, annot=True, fmt='d', cmap='Blues',
                xticklabels=['Xanh', 'Chin', 'Vua'],
                yticklabels=['Xanh', 'Chin', 'Vua'], ax=ax)
    
    ax.set_title(f'Confusion Matrix   {model_name}', fontsize=14, fontweight='bold')
    ax.set_xlabel('Predicted Label', fontsize=12)
    ax.set_ylabel('True Label', fontsize=12)
    
    plt.tight_layout()
    plt.savefig(save_path, dpi=300)
    print(f"  [+] Saved confusion matrix: {save_path}")


# ==============================================================================
# H m v  Feature Importance (ch  cho tree-based models)
# ==============================================================================
def plot_feature_importance(model, feature_names, model_name, save_path, top_n=20):
    """V  top N features quan tr ng nh t."""
    # L y classifier t  pipeline
    clf = model.named_steps.get('clf') or model[-1]
    
    if not hasattr(clf, 'feature_importances_'):
        print(f"  [!] {model_name} does not support feature_importances_. Skipping plot.")
        return
    
    importances = clf.feature_importances_
    indices = np.argsort(importances)[::-1][:top_n]
    
    fig, ax = plt.subplots(figsize=(12, 8))
    
    top_features = [feature_names[i] for i in indices]
    top_importances = importances[indices]
    
    colors = plt.cm.viridis(np.linspace(0.3, 0.9, top_n))
    bars = ax.barh(range(top_n), top_importances[::-1], color=colors)
    ax.set_yticks(range(top_n))
    ax.set_yticklabels(top_features[::-1], fontsize=9)
    ax.set_xlabel('Importance', fontsize=12)
    ax.set_title(f'Top {top_n} Feature Importance   {model_name}', fontsize=14, fontweight='bold')
    ax.grid(axis='x', alpha=0.3)
    
    plt.tight_layout()
    plt.savefig(save_path, dpi=300)
    print(f"  [+] Saved feature importance: {save_path}")


# ==============================================================================
# MAIN
# ==============================================================================
def main():
    global N_FOLDS

    args = parse_args()
    if args.smoke_test:
        N_FOLDS = 2
    resolved_profile = args.resolved_profile
    evaluation_protocol = EvaluationProtocol(
        cv_strategy="GroupKFold",
        n_folds=N_FOLDS,
        holdout_strategy="GroupShuffleSplit",
        holdout_test_size=TEST_SIZE,
        random_state=RANDOM_STATE,
        group_column="group_id",
    )
    canonical_eval_protocol = canonical_evaluation_protocol(evaluation_protocol)
    run_started = perf_counter()
    MODELS_DIR.mkdir(parents=True, exist_ok=True)
    PLOTS_DIR.mkdir(parents=True, exist_ok=True)

    run_context = None
    if not args.no_run_history:
        run_context = create_run_context(
            project_root=BASE_DIR,
            mode=args.run_mode,
            experiment_slug=args.experiment_slug,
            config={
                'selected_models': list(args.selected_models),
                'xgb_device': args.xgb_device,
                'n_folds': N_FOLDS,
                'random_state': RANDOM_STATE,
                'test_size': TEST_SIZE,
                'split_protocol': 'group-aware-holdout-and-group-kfold-cv',
                'evaluation_protocol': canonical_eval_protocol,
                'smoke_test': args.smoke_test,
                'smoke_groups_per_label': args.smoke_groups_per_label,
            },
            train_profile=resolved_profile.train_profile,
            speed_mode=resolved_profile.speed_mode,
            device_mode=resolved_profile.device_mode,
            selected_models=args.selected_models,
            xgb_device=args.xgb_device,
            evaluation_protocol=canonical_eval_protocol,
            dataset_artifacts=[
                artifact_reference(
                    BASE_DIR,
                    DATA_PATH,
                    artifact_id='processed-durian-features-v3-all-columns',
                )
            ],
            notes=args.run_note,
        )
        print(f" Run history     : {repo_relative(BASE_DIR, run_context.run_dir)}")

    output_models_dir = MODELS_DIR
    output_plots_dir = PLOTS_DIR
    if args.smoke_test and run_context is not None:
        output_models_dir = run_context.run_dir / 'artifacts' / 'models'
        output_plots_dir = run_context.run_dir / 'artifacts' / 'figures'
        output_models_dir.mkdir(parents=True, exist_ok=True)
        output_plots_dir.mkdir(parents=True, exist_ok=True)
    
    print("=" * 65)
    print(" ADVANCED MODEL TRAINING - SO SANH RF vs SVM vs XGBoost")
    print("=" * 65)
    print(f" Selected models: {', '.join(args.selected_models)}")
    print(f" XGBoost device : {args.xgb_device}")
    print(f" Run mode       : {args.run_mode}")
    print(f" Train profile  : {resolved_profile.train_profile}")
    if args.smoke_test:
        print(f" Smoke test     : {args.smoke_groups_per_label} groups/label, {N_FOLDS} CV folds")
    
    # ---- 1. Load Data ----
    if not DATA_PATH.exists():
        print(f"[!] Data file not found: {DATA_PATH}")
        print("    Please run extract_features_advanced.py first.")
        return
    
    print(f"\n[1/5] Loading dataset: {DATA_PATH}")
    df = pd.read_csv(DATA_PATH)
    print(f"  Dataset shape: {df.shape}")

    initial_groups = get_group_column(df)
    if args.smoke_test:
        df = build_smoke_sample(df, initial_groups, df[TARGET_COLUMN].values, args.smoke_groups_per_label)
        print(f"  Smoke-test sampled shape: {df.shape}")

    feature_names = get_expected_feature_columns(df)
    X = validate_feature_matrix(df, feature_names)
    if TARGET_COLUMN not in df.columns:
        raise RuntimeError(f"Missing target column: {TARGET_COLUMN}")
    y = df[TARGET_COLUMN].values
    groups = get_group_column(df)

    print(f"  Features: {X.shape[1]}")
    print(f"  Samples : {X.shape[0]}")
    print(f"  Groups  : {groups.nunique()} unique")
    print(f"\n  Label distribution:")
    for label, name in LABEL_NAMES.items():
        count = (y == label).sum()
        print(f"    {name}: {count} ({count/len(y)*100:.1f}%)")

    print("\n  Building group-aware holdout split...")
    train_idx, test_idx = build_holdout_split(groups, y)
    X_train, X_test = X.iloc[train_idx], X.iloc[test_idx]
    y_train, y_test = y[train_idx], y[test_idx]
    groups_train = groups.iloc[train_idx]
    groups_test = groups.iloc[test_idx]

    print(f"\n  Holdout split: {len(train_idx)} train / {len(test_idx)} test")
    print(f"  Holdout groups: {groups_train.nunique()} train / {groups_test.nunique()} test")

    # ---- 2. Build Models ----
    print(f"\n[2/5] Building models...")
    models = build_models(args.selected_models, args.xgb_device)
    print(f"  Models to compare: {list(models.keys())}")

    # ---- 3. Cross-Validation ----
    cv_name = "StratifiedGroupKFold" if 'group_id' in df.columns else "GroupKFold"
    print(f"\n[3/5] Running {cv_name} {N_FOLDS}-Fold Cross-Validation on train partition...")
    print("=" * 65)
    results = evaluate_models(X_train.values, y_train, groups_train, models)
    
    # ---- 4. X c  nh model t t nh t ----
    print("\n" + "=" * 65)
    print(" SUMMARY TABLE   KET QUA SO SANH")
    print("=" * 65)
    
    summary_rows = []
    for name, res in results.items():
        summary_rows.append({
            'Model': name,
            'Accuracy (%)': f"{res['accuracy_mean']:.2f} +/- {res['accuracy_std']:.2f}",
            'F1-Macro (%)': f"{res['f1_mean']:.2f} +/- {res['f1_std']:.2f}",
            'Precision (%)': f"{res['precision_mean']:.2f}",
            'Recall (%)': f"{res['recall_mean']:.2f}",
        })
    
    summary_df = pd.DataFrame(summary_rows)
    print(summary_df.to_string(index=False))
    
    # Ch n model c  F1-Score cao nh t (F1 c ng b ng h n Accuracy khi data m t c n b ng)
    best_model_name = max(results, key=lambda m: results[m]['f1_mean'])
    best_f1 = results[best_model_name]['f1_mean']
    best_acc = results[best_model_name]['accuracy_mean']
    
    print(f"\n  >>> BEST MODEL: {best_model_name}")
    print(f"      F1-Macro = {best_f1:.2f}%, Accuracy = {best_acc:.2f}%")
    
    # ---- 5. Cross-Validated Predictions (cho Confusion Matrix ch nh x c) ----
    print(f"\n[4/6] Generating Cross-Validated predictions for Confusion Matrix...")
    
    cv_cm = build_group_cv(y_train, groups_train)
    best_pipeline_for_cv = build_models(args.selected_models, args.xgb_device)[best_model_name]  # Fresh copy   tr nh data leak
    y_pred_cv = cross_val_predict(best_pipeline_for_cv, X_train.values, y_train, groups=groups_train, cv=cv_cm, n_jobs=CV_N_JOBS)

    cv_acc = accuracy_score(y_train, y_pred_cv) * 100
    cv_f1  = f1_score(y_train, y_pred_cv, average='macro', zero_division=0) * 100
    print(f"  CV Accuracy (from cross_val_predict): {cv_acc:.2f}%")
    print(f"  CV F1-Macro (from cross_val_predict): {cv_f1:.2f}%")

    cv_report = classification_report(
        y_train,
        y_pred_cv,
        target_names=['Xanh', 'Chin', 'Vua'],
        zero_division=0,
    )
    cv_report_dict = classification_report(
        y_train,
        y_pred_cv,
        target_names=['Xanh', 'Chin', 'Vua'],
        zero_division=0,
        output_dict=True,
    )
    cv_confusion = confusion_matrix(y_train, y_pred_cv, labels=[0, 1, 2])
    print(f"\n  Classification Report (Cross-Validated):")
    print(cv_report)

    # ---- 6. Train final model tr n train partition v  l u ----
    print(f"\n[5/6] Training final model ({best_model_name}) on TRAIN partition only...")

    best_pipeline = models[best_model_name]
    best_pipeline.fit(X_train.values, y_train)
    
    # ---- 7. L u outputs ----
    print(f"\n[6/6] Saving outputs...")
    
    # L u model
    model_path = output_models_dir / "best_durian_model_advanced.pkl"
    joblib.dump(best_pipeline, model_path)
    print(f"  [+] Saved model: {model_path}")
    
    # L u scaler info + metadata
    test_pred = best_pipeline.predict(X_test.values)
    test_acc = accuracy_score(y_test, test_pred) * 100
    test_f1 = f1_score(y_test, test_pred, average='macro', zero_division=0) * 100
    test_report = classification_report(y_test, test_pred, target_names=['Xanh', 'Chin', 'Vua'], zero_division=0)
    test_report_dict = classification_report(
        y_test,
        test_pred,
        target_names=['Xanh', 'Chin', 'Vua'],
        zero_division=0,
        output_dict=True,
    )
    test_confusion = confusion_matrix(y_test, test_pred, labels=[0, 1, 2])
    print(f"\n  Holdout Test Accuracy: {test_acc:.2f}%")
    print(f"  Holdout Test F1-Macro: {test_f1:.2f}%")
    print(f"\n  Classification Report (Holdout Test):")
    print(test_report)

    metadata = {
        'best_model': best_model_name,
        'accuracy_mean': round(best_acc, 2),
        'f1_macro_mean': round(best_f1, 2),
        'holdout_test_accuracy': round(test_acc, 2),
        'holdout_test_f1_macro': round(test_f1, 2),
        'n_features': len(feature_names),
        'feature_names': feature_names,
        'n_folds': N_FOLDS,
        'n_samples_total': len(y),
        'n_samples_train': len(y_train),
        'n_samples_test': len(y_test),
        'n_groups_total': int(groups.nunique()),
        'n_groups_train': int(groups_train.nunique()),
        'n_groups_test': int(groups_test.nunique()),
        'group_column': 'group_id' if 'group_id' in df.columns else 'source_file',
        'label_distribution': {LABEL_NAMES[k]: int(v) for k, v in zip(*np.unique(y, return_counts=True))},
        'train_label_distribution': {LABEL_NAMES[k]: int(v) for k, v in zip(*np.unique(y_train, return_counts=True))},
        'test_label_distribution': {LABEL_NAMES[k]: int(v) for k, v in zip(*np.unique(y_test, return_counts=True))},
        'all_results': {name: {
            'accuracy_mean': round(res['accuracy_mean'], 2),
            'accuracy_std': round(res['accuracy_std'], 2),
            'f1_mean': round(res['f1_mean'], 2),
            'f1_std': round(res['f1_std'], 2),
        } for name, res in results.items()},
        'timestamp': datetime.now().isoformat(),
        'has_smote': HAS_SMOTE,
        'has_xgboost': HAS_XGBOOST,
        'selected_models': list(args.selected_models),
        'xgb_device': args.xgb_device,
        'run_mode': args.run_mode,
        'train_profile': resolved_profile.train_profile,
        'speed_mode': resolved_profile.speed_mode,
        'device_mode': resolved_profile.device_mode,
        'evaluation_protocol': canonical_eval_protocol,
        'cv_strategy': cv_name,
        'holdout_strategy': 'GroupShuffleSplit',
        'holdout_test_size': TEST_SIZE,
        'smoke_test': args.smoke_test,
        'smoke_groups_per_label': args.smoke_groups_per_label if args.smoke_test else None,
        'feature_whitelist_prefixes': ['Raw_', 'L1_', 'L2_', 'L3_'],
    }
    
    metadata_path = output_models_dir / "training_metadata.json"
    with open(metadata_path, 'w', encoding='utf-8') as f:
        json.dump(metadata, f, ensure_ascii=False, indent=2)
    print(f"  [+] Saved metadata: {metadata_path}")
    
    # V  bi u  
    plot_model_comparison(results, output_plots_dir / "model_comparison.png")
    plot_confusion_matrix(y_train, y_pred_cv, best_model_name + " (Cross-Validated Train)",
                          output_plots_dir / "confusion_matrix_cv_advanced.png")
    plot_confusion_matrix(y_test, test_pred, best_model_name + " (Holdout Test)",
                          output_plots_dir / "confusion_matrix_holdout_test.png")
    plot_feature_importance(best_pipeline, feature_names, best_model_name,
                            output_plots_dir / "feature_importance.png")

    if run_context is not None:
        run_dir = run_context.run_dir
        labels = [LABEL_NAMES[label] for label in sorted(LABEL_NAMES)]
        runtime_seconds = round(perf_counter() - run_started, 2)
        run_metrics = {
            'best_model': best_model_name,
            'primary_metric': 'holdout_test_f1_macro',
            'cv_accuracy_mean': round(best_acc, 2),
            'cv_f1_macro_mean': round(best_f1, 2),
            'cv_predict_accuracy': round(cv_acc, 2),
            'cv_predict_f1_macro': round(cv_f1, 2),
            'holdout_test_accuracy': round(test_acc, 2),
            'holdout_test_f1_macro': round(test_f1, 2),
            'runtime_seconds': runtime_seconds,
            'evaluation_protocol': canonical_eval_protocol,
            'n_samples_total': len(y),
            'n_samples_train': len(y_train),
            'n_samples_test': len(y_test),
            'n_groups_total': int(groups.nunique()),
            'n_groups_train': int(groups_train.nunique()),
            'n_groups_test': int(groups_test.nunique()),
        }
        write_json(run_dir / 'classification_report_cv.json', {'report': cv_report_dict})
        write_json(run_dir / 'classification_report_holdout.json', {'report': test_report_dict})
        pd.DataFrame(cv_report_dict).transpose().to_csv(run_dir / 'classification_report_cv.csv')
        pd.DataFrame(test_report_dict).transpose().to_csv(run_dir / 'classification_report_holdout.csv')
        write_matrix_csv(run_dir / 'confusion_matrix_cv.csv', cv_confusion.tolist(), labels)
        write_matrix_csv(run_dir / 'confusion_matrix_holdout.csv', test_confusion.tolist(), labels)
        summary_df.to_csv(run_dir / 'model_comparison.csv', index=False)
        write_json(run_dir / 'training_metadata.json', metadata)

        run_artifacts = {
            'model_path': repo_relative(BASE_DIR, model_path),
            'metadata_path': repo_relative(BASE_DIR, metadata_path),
            'model_comparison_plot': repo_relative(BASE_DIR, output_plots_dir / 'model_comparison.png'),
            'confusion_matrix_cv_plot': repo_relative(BASE_DIR, output_plots_dir / 'confusion_matrix_cv_advanced.png'),
            'confusion_matrix_holdout_plot': repo_relative(BASE_DIR, output_plots_dir / 'confusion_matrix_holdout_test.png'),
            'feature_importance_plot': repo_relative(BASE_DIR, output_plots_dir / 'feature_importance.png'),
            'run_metrics': repo_relative(BASE_DIR, run_dir / 'metrics_summary.csv'),
            'run_json': repo_relative(BASE_DIR, run_dir / 'run.json'),
        }
        finalized_record = finalize_run_context(
            run_context,
            metrics=run_metrics,
            artifacts=run_artifacts,
            warnings=[],
            report_grade=args.run_mode == 'full' and not args.smoke_test,
        )
        print(f"  [+] Saved run history: {repo_relative(BASE_DIR, run_dir)}")
        print(f"  [+] Saved run summary: {finalized_record.get('summary_path')}")
    
    # ---- K t lu n ----
    print("\n" + "=" * 65)
    print(" DONE! KET THUC HUAN LUYEN")
    print("=" * 65)
    print(f"  Best Model          : {best_model_name}")
    print(f"  Accuracy (CV train) : {best_acc:.2f}%")
    print(f"  F1-Macro (CV train) : {best_f1:.2f}%")
    print(f"  Holdout Accuracy    : {test_acc:.2f}%")
    print(f"  Holdout F1-Macro    : {test_f1:.2f}%")
    print(f"  Model saved         : {model_path}")
    print(f"  Metadata            : {metadata_path}")
    print("=" * 65)


if __name__ == "__main__":
    main()
