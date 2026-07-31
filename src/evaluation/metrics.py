"""Metric utilities for Durian ripeness classification experiments."""

from __future__ import annotations

from typing import Any

import pandas as pd
from sklearn.metrics import accuracy_score, classification_report, f1_score


def compute_metrics(y_true: Any, y_pred: Any) -> dict[str, float]:
    """Return core scalar metrics used by the research pipeline."""
    return {
        "accuracy": float(accuracy_score(y_true, y_pred)),
        "macro_f1": float(f1_score(y_true, y_pred, average="macro", zero_division=0)),
    }


def compute_classification_report(y_true: Any, y_pred: Any) -> pd.DataFrame:
    """Return a per-class precision/recall/F1 report as a DataFrame."""
    report = classification_report(y_true, y_pred, output_dict=True, zero_division=0)
    return pd.DataFrame(report).transpose()
