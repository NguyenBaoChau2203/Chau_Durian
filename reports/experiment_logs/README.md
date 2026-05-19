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
