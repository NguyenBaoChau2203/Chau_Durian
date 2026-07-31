"""Checks for accidental metadata leakage into model features."""

from __future__ import annotations

from collections.abc import Iterable

import pandas as pd

DEFAULT_FORBIDDEN_COLUMNS = (
    "label",
    "source_file",
    "source_column",
    "group_id",
    "fruit_id",
    "recording_id",
    # Current v3/v4 metadata columns that should also stay out of X.
    "raw_label",
    "window_id",
    "start_sample",
    "end_sample",
    "clip_count",
    "clip_ratio",
)


def check_metadata_leakage(
    columns_or_frame: Iterable[str] | pd.DataFrame,
    forbidden_columns: Iterable[str] = DEFAULT_FORBIDDEN_COLUMNS,
) -> list[str]:
    """Return forbidden metadata columns present in a feature matrix.

    Pass either a DataFrame or a list-like collection of feature column names.
    The defaults include the required leakage columns plus current v3/v4
    bookkeeping columns. The check is case-sensitive to avoid surprising column
    rewrites.
    """
    columns = columns_or_frame.columns if isinstance(columns_or_frame, pd.DataFrame) else columns_or_frame
    column_set = set(columns)
    return [column for column in forbidden_columns if column in column_set]
