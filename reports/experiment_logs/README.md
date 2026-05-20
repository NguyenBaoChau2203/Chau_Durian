# Experiment Logs

Store one Markdown log per experiment in this folder. Copy `YYYY-MM-DD_experiment_template.md`, rename it with the real date and short experiment name, then fill in the dataset version, feature file, model, cross-validation strategy, metrics, and observations.

Recommended naming:

```text
YYYY-MM-DD_short_experiment_name.md
```

Keep logs concise but complete enough for an academic report or later reproduction.

## Train Profile Run History

Training runs now record a `train_profile` so experiment notes can distinguish
CPU/GPU and quick/full runs without relying only on the legacy `run_mode`.
New non-smoke run-history folders use:

```text
experiments/run_history/<train_profile>/<run_id>/
```

where `<train_profile>` is one of `quick_cpu`, `quick_gpu`, `full_cpu`, or
`full_gpu`. Legacy folders remain untouched and may still exist at:

```text
experiments/run_history/quick/
experiments/run_history/full/
experiments/run_history/smoke/
```

Smoke runs are separate from train profiles and continue to use the smoke
folder layout.

## Train Profile Comparison and Daily Report

Generate the Phase 2 daily comparison report with:

```bash
python src/evaluation/compare_train_profiles.py
```

Useful CLI examples:

```bash
python src/evaluation/compare_train_profiles.py --latest-only
python src/evaluation/compare_train_profiles.py --profile quick_gpu --profile full_gpu
python src/evaluation/compare_train_profiles.py --include-unknown
python src/evaluation/compare_train_profiles.py --output reports/experiment_logs/manual_train_profile_comparison.md
```

The script is a read-only adapter over Phase 1 run history. It reads hydrated
records through `load_run_history`, compares runs with the existing Phase 1
comparison helpers, and writes only a Markdown report.

Strict comparisons mean the compared runs share the same dataset signature,
split protocol, train profile, best model, and known evaluation protocol. These
are the only comparisons suitable for confirmed like-for-like claims.

Contextual comparisons are descriptive cross-profile checks, such as CPU vs GPU
or quick vs full. They can support discussion, but they are not confirmed
improvements because the profile context differs.

Incomparable comparisons have incompatible dataset signatures or split
protocols, or are marked incomparable by the Phase 1 comparison classifier. They
must not be used as evidence of improvement.

Anomaly warning meanings:

- `metric_drop`: latest strict-comparable macro-F1 dropped by more than 0.02.
- `accuracy_up_f1_down`: accuracy increased while macro-F1 decreased.
- `runtime_change`: runtime changed by more than 50%.
- `missing_dataset_signature`: a run lacks dataset identity.
- `missing_split_protocol`: a run lacks split protocol identity.
- `missing_best_model`: a run lacks best model metadata.
- `unknown_train_profile`: an included run has an unknown train profile.
- `report_grade_missing_f1`: a report-grade run lacks macro-F1.
- `gpu_slower_than_cpu`: latest GPU runtime is slower than matching CPU speed.
- `quick_beats_full_f1`: latest quick macro-F1 exceeds matching full macro-F1 by more than 0.03.

By default the output path is:

```text
reports/experiment_logs/YYYY-MM-DD_train_profile_comparison.md
```

Existing reports are never overwritten. If the target exists, the script writes
the smallest available suffix such as `_2.md`, `_3.md`, and so on.

For academic reporting, this report centralizes latest, best, fastest,
report-grade, strict comparison, contextual comparison, and anomaly notes so the
final write-up can cite stable experiment evidence without manually inspecting
run-history folders.

Fastest-run selection excludes smoke or legacy runs with incomplete audit
metadata. Eligible fastest candidates must have a finite positive runtime, one
of the four known train profiles, and populated dataset signature, split
protocol, selected models, and best model fields. This does not require
`report_grade=True`, because quick CPU/GPU runs are intentionally non-report
grade.
