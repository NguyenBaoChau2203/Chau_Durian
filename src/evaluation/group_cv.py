"""Group-level cross-validation helpers.

Use these utilities when feature rows are windows extracted from the same fruit,
recording, source file, or source column. The same group must never appear in
both train and test within a fold.
"""

from __future__ import annotations

from typing import Iterator

import pandas as pd
from sklearn.model_selection import GroupKFold


def create_group_kfold_splits(
    data: pd.DataFrame,
    group_column: str = "group_id",
    n_splits: int = 5,
) -> Iterator[tuple[list[int], list[int]]]:
    """Yield leakage-safe train/test indices for GroupKFold.

    Parameters
    ----------
    data:
        DataFrame containing one row per sample/window.
    group_column:
        Column that identifies fruit, recording, source file, or another
        leakage group.
    n_splits:
        Number of folds. Must not exceed the number of unique non-missing
        groups.
    """
    if group_column not in data.columns:
        raise ValueError(f"Missing required group column: {group_column}")

    groups = data[group_column]
    if groups.isna().any():
        missing_count = int(groups.isna().sum())
        raise ValueError(f"Group column {group_column!r} contains {missing_count} missing values")

    unique_groups = groups.nunique()
    if unique_groups < n_splits:
        raise ValueError(
            f"n_splits={n_splits} requires at least {n_splits} unique groups; "
            f"found {unique_groups}."
        )

    splitter = GroupKFold(n_splits=n_splits)
    for train_idx, test_idx in splitter.split(data, groups=groups):
        train_groups = set(groups.iloc[train_idx])
        test_groups = set(groups.iloc[test_idx])
        overlap = train_groups.intersection(test_groups)
        if overlap:
            raise RuntimeError(f"Group leakage detected in fold: {sorted(overlap)}")
        yield train_idx.tolist(), test_idx.tolist()
