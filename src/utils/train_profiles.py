"""Canonical training-profile mapping shared by the trainer and run history.

This module is the single source of truth for the four named training
profiles (``quick_cpu``, ``quick_gpu``, ``full_cpu``, ``full_gpu``) and
their derived ``run_mode`` / ``xgb_device`` / ``speed_mode`` /
``device_mode`` values. It is imported by both
``src/models/train_model_advanced.py`` and ``src/utils/run_history.py``
so CLI-side inference and read-side hydration of legacy runs can never
drift apart (see Architecture / "no circular imports" section of the
design document).

Pure stdlib; this module MUST NOT import from ``src.models.*`` or
``src.utils.run_history`` to keep the dependency graph acyclic
(R12.1, Architecture section of the design).
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable


KNOWN_TRAIN_PROFILES: frozenset[str] = frozenset(
    {"quick_cpu", "quick_gpu", "full_cpu", "full_gpu"}
)
"""The four allowed values of ``--train-profile`` (R1.1, R2.1-R2.4)."""


PROFILE_TO_CONFIG: dict[str, dict[str, str]] = {
    "quick_cpu": {"run_mode": "quick", "xgb_device": "cpu",  "speed_mode": "quick", "device_mode": "cpu"},
    "quick_gpu": {"run_mode": "quick", "xgb_device": "cuda", "speed_mode": "quick", "device_mode": "gpu"},
    "full_cpu":  {"run_mode": "full",  "xgb_device": "cpu",  "speed_mode": "full",  "device_mode": "cpu"},
    "full_gpu":  {"run_mode": "full",  "xgb_device": "cuda", "speed_mode": "full",  "device_mode": "gpu"},
}
"""Canonical profile -> derived config table (R2.1-R2.4)."""


UNKNOWN_PROFILE: dict[str, str] = {
    "train_profile": "unknown",
    "speed_mode": "unknown",
    "device_mode": "unknown",
}
"""Sentinel triple for runs whose profile cannot be determined (R5.4, R6.4)."""


@dataclass(frozen=True)
class ResolvedProfile:
    """The fully reconciled profile + legacy-flag values for one run.

    Produced by ``resolve_train_profile`` in the trainer and consumed by
    ``create_run_context`` / ``finalize_run_context`` in the run history.
    Frozen so it is safe to share across modules.
    """

    train_profile: str   # one of quick_cpu, quick_gpu, full_cpu, full_gpu, unknown
    run_mode: str        # quick | full | smoke
    xgb_device: str      # cpu | cuda
    speed_mode: str      # quick | full | unknown
    device_mode: str     # cpu | gpu | unknown


def infer_train_profile_from_legacy(
    run_mode: str, xgb_device: str
) -> tuple[str, str, str]:
    """Inverse of :data:`PROFILE_TO_CONFIG`.

    Returns ``(train_profile, speed_mode, device_mode)``. Used by the
    trainer (when ``--train-profile`` is omitted, R3.1, R13.1-R13.4) and
    by ``run_history.hydrate_legacy_run`` (when an old ``run.json`` or
    ``index.csv`` row lacks the new fields, R5.2, R5.4). Centralizing
    this helper guarantees CLI-side inference and read-side inference
    cannot drift.

    Unrecognized combinations (including ``run_mode='smoke'`` per R13.6)
    map to the ``("unknown", "unknown", "unknown")`` triple.
    """
    rm = (run_mode or "").strip().lower()
    dev = (xgb_device or "").strip().lower()
    table = {
        ("quick", "cpu"):  ("quick_cpu", "quick", "cpu"),
        ("quick", "cuda"): ("quick_gpu", "quick", "gpu"),
        ("full",  "cpu"):  ("full_cpu",  "full",  "cpu"),
        ("full",  "cuda"): ("full_gpu",  "full",  "gpu"),
    }
    return table.get((rm, dev), ("unknown", "unknown", "unknown"))


def serialize_selected_models(
    models: Iterable[str] | str,
) -> str:
    """Return a CSV-safe stable representation of selected model keys.

    Output is lowercased, deduplicated, alphabetically sorted, and
    comma-joined so two runs with the same set of models always
    produce the same string regardless of CLI ordering (R4.3).

    Accepts either an iterable of strings (e.g. ``["RF", "svm", "rf"]``)
    or an already-serialized comma-joined string. Empty / whitespace-only
    entries are dropped.
    """
    if isinstance(models, str):
        parts = [m.strip() for m in models.split(",") if m.strip()]
    else:
        parts = [str(m).strip() for m in models if str(m).strip()]
    return ",".join(sorted({p.lower() for p in parts}))
