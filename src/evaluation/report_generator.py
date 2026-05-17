"""Simple report writers for reproducible Durian experiments."""

from __future__ import annotations

from pathlib import Path
from typing import Mapping

import pandas as pd
from sklearn.metrics import ConfusionMatrixDisplay, confusion_matrix


def ensure_output_dir(output_dir: str | Path) -> Path:
    """Create and return an output directory path."""
    path = Path(output_dir)
    path.mkdir(parents=True, exist_ok=True)
    return path


def save_results_csv(results: Mapping[str, object] | pd.DataFrame, output_path: str | Path) -> Path:
    """Save scalar or tabular experiment results to CSV."""
    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    frame = results if isinstance(results, pd.DataFrame) else pd.DataFrame([results])
    frame.to_csv(path, index=False)
    return path


def save_classification_report_csv(report: pd.DataFrame, output_path: str | Path) -> Path:
    """Save a classification report DataFrame to CSV."""
    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    report.to_csv(path, index=True)
    return path


def save_confusion_matrix_png(
    y_true,
    y_pred,
    output_path: str | Path,
    labels: list[str] | None = None,
) -> Path:
    """Save a confusion matrix plot when matplotlib is available."""
    import matplotlib.pyplot as plt

    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    matrix = confusion_matrix(y_true, y_pred, labels=labels)
    display = ConfusionMatrixDisplay(confusion_matrix=matrix, display_labels=labels)
    display.plot(cmap="Blues", values_format="d")
    plt.tight_layout()
    plt.savefig(path, dpi=200)
    plt.close()
    return path
