# Experiment Run History

## Purpose

Run history records each model run in a consistent format so the project can compare results, explain methodology, and reuse trustworthy numbers in the final report.

The first implementation intentionally uses simple files:

```text
experiments/run_history/
  index.csv
  quick/
  full/
  summaries/
```

This is easier to inspect than a database and can be upgraded to SQLite or DuckDB later if the number of runs grows.

## Modes

`quick` runs are for development checks:

- Faster model subset or smaller workflow
- Useful for debugging and sanity checks
- Not automatically report-grade

`full` runs are for serious evaluation:

- Full intended evaluation protocol
- Dataset checksum should be available
- Candidate source for report tables and figures

## Run Folder

Each run folder should contain:

```text
run.json
metrics_summary.csv
classification_report_holdout.csv
classification_report_cv.csv
confusion_matrix_holdout.csv
confusion_matrix_cv.csv
notes.md
```

It may also contain copied figures or links to existing output artifacts.

## Run Metadata

Each `run.json` should record:

- Run ID and timestamp
- Mode: quick or full
- Git commit
- Command and config
- Dataset artifact IDs and checksums
- Model parameters and selected models
- Evaluation protocol and split strategy
- Core metrics: accuracy, macro F1, precision, recall
- Per-class classification report
- Confusion matrices
- Runtime and environment
- Warnings or missing metadata
- Output artifact paths
- AI/comparison summary path when available

## Index

`experiments/run_history/index.csv` is the lightweight dashboard. It stores one row per run with the most important searchable fields:

- run ID
- mode
- timestamp
- Git commit
- dataset signature
- model name
- primary metric
- holdout metrics
- report-grade status
- summary path

## AI Summary

AI summaries are generated from metrics and metadata only. Raw CSV rows and raw signal samples are excluded from the comparison context.

Each summary should answer:

- Did the new run improve or regress?
- Which class changed the most?
- Is the comparison fair, or did dataset/split/features change?
- Is the run suitable for report/thesis usage?
- What should be tested next?

The summary can be produced locally as a structured draft and then reviewed/enriched by Codex, GPT, Claude, Gemini, or another AI assistant.
