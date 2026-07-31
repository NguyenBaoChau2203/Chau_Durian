"""Lightweight CLI helpers for training-profile arguments."""

from __future__ import annotations

import argparse
import sys
from typing import Iterable

from src.utils.train_profiles import (
    KNOWN_TRAIN_PROFILES,
    PROFILE_TO_CONFIG,
    ResolvedProfile,
    infer_train_profile_from_legacy,
)

DEFAULT_SELECTED_MODELS: tuple[str, ...] = ("rf", "svm", "xgb")


def add_train_profile_arguments(parser: argparse.ArgumentParser) -> None:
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


def _profile_argparse_error(message: str, parser=None) -> None:
    if parser is not None:
        parser.error(message)
    print(f"error: {message}", file=sys.stderr)
    raise SystemExit(2)


def _default_model_keys(args) -> set[str]:
    default_models: Iterable[str] = getattr(args, "_default_models", DEFAULT_SELECTED_MODELS)
    return {str(model).strip().lower() for model in default_models}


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
        selected_models = set(getattr(args, "selected_models", ()))
        run_mode = run_mode or ("full" if selected_models == _default_model_keys(args) else "quick")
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
