import argparse
import sys
from argparse import Namespace

import pytest

from src.utils.train_profile_cli import add_train_profile_arguments, resolve_train_profile
from src.utils.train_profiles import (
    PROFILE_TO_CONFIG,
    UNKNOWN_PROFILE,
    infer_train_profile_from_legacy,
    serialize_selected_models,
)


DEFAULT_MODELS = ("rf", "svm", "xgb")


def parse_lightweight_args(argv):
    parser = argparse.ArgumentParser()
    parser.add_argument("--models", default=",".join(DEFAULT_MODELS))
    add_train_profile_arguments(parser)
    args = parser.parse_args(argv)
    args._xgb_device_explicit = any(
        item == "--xgb-device" or item.startswith("--xgb-device=")
        for item in argv
    )
    args.selected_models = tuple(
        item.strip().lower()
        for item in args.models.split(",")
        if item.strip()
    )
    args._default_models = DEFAULT_MODELS
    resolve_train_profile(args, parser)
    return args


def test_lightweight_cli_module_does_not_import_trainer():
    assert "src.models.train_model_advanced" not in sys.modules


@pytest.mark.parametrize("profile,expected", PROFILE_TO_CONFIG.items())
def test_valid_profile_parsing(profile, expected):
    args = parse_lightweight_args(["--train-profile", profile])

    assert args.run_mode == expected["run_mode"]
    assert args.xgb_device == expected["xgb_device"]
    assert args.resolved_profile.train_profile == profile
    assert args.resolved_profile.speed_mode == expected["speed_mode"]
    assert args.resolved_profile.device_mode == expected["device_mode"]


def test_invalid_profile_rejection():
    with pytest.raises(SystemExit) as exc:
        parse_lightweight_args(["--train-profile", "fast_gpu"])

    assert exc.value.code == 2


def test_legacy_flags_still_work():
    args = parse_lightweight_args(["--run-mode", "quick", "--xgb-device", "cuda"])

    assert args.run_mode == "quick"
    assert args.xgb_device == "cuda"
    assert args.resolved_profile.train_profile == "quick_gpu"


def test_run_mode_conflict():
    with pytest.raises(SystemExit):
        parse_lightweight_args(["--train-profile", "quick_cpu", "--run-mode", "full"])


def test_resolve_train_profile_parser_none_conflict_exits_2(capsys):
    args = Namespace(
        train_profile="quick_cpu",
        run_mode="full",
        xgb_device="cpu",
        _xgb_device_explicit=False,
        selected_models=DEFAULT_MODELS,
        _default_models=DEFAULT_MODELS,
    )

    with pytest.raises(SystemExit) as exc:
        resolve_train_profile(args, parser=None)

    assert exc.value.code == 2
    assert (
        "error: --train-profile=quick_cpu requires --run-mode=quick, got --run-mode=full"
        in capsys.readouterr().err
    )


def test_xgb_device_conflict():
    with pytest.raises(SystemExit):
        parse_lightweight_args(["--train-profile", "quick_cpu", "--xgb-device", "cuda"])


def test_profile_plus_smoke_rejected():
    with pytest.raises(SystemExit):
        parse_lightweight_args(["--train-profile", "quick_cpu", "--run-mode", "smoke"])


def test_profile_with_agreeing_flags_accepted():
    args = parse_lightweight_args(["--train-profile", "full_gpu", "--run-mode", "full", "--xgb-device", "cuda"])

    assert args.run_mode == "full"
    assert args.xgb_device == "cuda"
    assert args.resolved_profile.train_profile == "full_gpu"


def test_smoke_without_profile_unknown():
    args = parse_lightweight_args(["--run-mode", "smoke"])

    assert args.resolved_profile.train_profile == "unknown"
    assert args.resolved_profile.speed_mode == "unknown"
    assert args.resolved_profile.device_mode == "unknown"


def test_shared_profile_helpers_are_stable():
    assert infer_train_profile_from_legacy("full", "cpu") == ("full_cpu", "full", "cpu")
    assert infer_train_profile_from_legacy("smoke", "cpu") == ("unknown", "unknown", "unknown")
    assert serialize_selected_models(["XGB", "rf", "xgb"]) == "rf,xgb"
    assert UNKNOWN_PROFILE["train_profile"] == "unknown"
