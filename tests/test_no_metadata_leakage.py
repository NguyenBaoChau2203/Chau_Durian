import pandas as pd

from src.evaluation.leakage_checks import check_metadata_leakage


def test_metadata_leakage_is_detected():
    frame = pd.DataFrame(
        {
            "Raw_mean": [0.1, 0.2],
            "source_file": ["a.csv", "b.csv"],
            "group_id": ["fruit_1", "fruit_2"],
            "raw_label": ["R", "U"],
            "label": [1, 0],
        }
    )

    leaked = check_metadata_leakage(frame)

    assert leaked == ["label", "source_file", "group_id", "raw_label"]


def test_clean_feature_columns_have_no_leakage():
    columns = ["Raw_mean", "L1_energy", "L2_std", "L3_entropy"]

    assert check_metadata_leakage(columns) == []
