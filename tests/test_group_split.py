import pandas as pd

from src.evaluation.group_cv import create_group_kfold_splits


def test_group_kfold_does_not_split_same_group_between_train_and_test():
    frame = pd.DataFrame(
        {
            "feature": range(8),
            "label": ["a", "a", "b", "b", "a", "a", "b", "b"],
            "group_id": ["g1", "g1", "g2", "g2", "g3", "g3", "g4", "g4"],
        }
    )

    splits = list(create_group_kfold_splits(frame, group_column="group_id", n_splits=2))

    assert len(splits) == 2
    for train_idx, test_idx in splits:
        train_groups = set(frame.iloc[train_idx]["group_id"])
        test_groups = set(frame.iloc[test_idx]["group_id"])
        assert train_groups.isdisjoint(test_groups)


def test_missing_group_column_raises_clear_error():
    frame = pd.DataFrame({"feature": [1, 2, 3], "label": ["a", "b", "a"]})

    try:
        list(create_group_kfold_splits(frame, group_column="group_id", n_splits=2))
    except ValueError as exc:
        assert "Missing required group column" in str(exc)
    else:
        raise AssertionError("Expected ValueError for missing group column")
