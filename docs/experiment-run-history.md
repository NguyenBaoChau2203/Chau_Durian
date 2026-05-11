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

The project distinguishes three practical tiers, even though the current repository primarily writes `quick` and `full` run folders:

- `smoke`: plumbing validation only; useful to confirm scripts, dependencies, and run-history writing.
- `quick`: exploration / demo / sanity check; **not** the final conclusion and **not** report-grade.
- `full`: intended evaluation protocol; this is the candidate source for report tables and figures.

### Report-grade policy

A run is only safe to present as `report-grade` when all of the following are true:

- The run used the intended `full` protocol.
- The dataset artifact checksum/signature was recorded.
- The split was group-aware, and train/test groups do not overlap.
- Preprocessing and SMOTE stayed inside the training pipeline, not before the split.
- The run produced the expected evaluation artifacts and no unresolved warnings remained.
- The run history records the git commit, command, environment, metrics, and artifact paths.
- The run is explicitly marked in history/index/summary as `report-grade`, not only inferred from `full`.

`quick` runs are still useful, but they must be described as exploration/demo runs only and never as the final conclusion. `smoke` runs should be described as plumbing checks and never as evidence for the final result.

### Leakage risk checklist

The current training pipeline is documented and audited against the most common leakage paths:

- **Data leakage**: feature columns are whitelisted before training, and non-acoustic metadata columns are rejected.
- **Group leakage**: `group_id` is preferred, with `source_file` as fallback, and the holdout split checks that train/test groups do not overlap.
- **Preprocessing leakage**: scaling happens inside the model pipeline rather than on the full dataset before split.
- **SMOTE leakage**: SMOTE is wrapped inside the pipeline, so oversampling happens only inside each training fold.
- **Feature leakage from metadata/source/group/window**: metadata columns such as `source_file`, `source_column`, `group_id`, and `window_id` are kept as metadata and excluded from `X`.

If the pipeline is retrained on a dataset version that changes the feature set or metadata layout, the run should be treated as non-report-grade until the audit trail is rechecked against the new artifact set.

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

- Run ID, timestamp, and run tier (`smoke` / `quick` / `full`)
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
- A `report_grade` flag with a clear explanation in the summary

## Index

`experiments/run_history/index.csv` is the lightweight dashboard. It stores one row per run with the most important searchable fields:

- run ID
- mode
- run tier
- timestamp
- Git commit
- dataset signature
- model name
- primary metric
- holdout metrics
- report-grade status
- warnings
- summary path

The index is meant to make the answer to “kết quả này đến từ run nào?” trivial to audit.

## AI Summary

AI summaries are generated from metrics and metadata only. Raw CSV rows and raw signal samples are excluded from the comparison context.

Each summary should answer:

- Did the new run improve or regress?
- Which class changed the most?
- Is the comparison fair, or did dataset/split/features change?
- Is the run suitable for report/thesis usage?
- What should be tested next?

The summary can be produced locally as a structured draft and then reviewed/enriched by Codex, GPT, Claude, Gemini, or another AI assistant.

## Lightweight report export

For P2 polish, run history can be exported to a small Markdown report for slides or meeting notes:

```powershell
python tools/export_run_history_report.py --output reports/run_history_report.md
```

The export includes recent runs, the latest completed run, a latest-pair comparison, report-grade status, dataset signature, runtime, and a non-report-grade warning when needed. It is intentionally metadata-only and avoids raw CSV dumps or raw signal samples.

This export is convenience tooling. It does not replace the report-grade policy: quick runs remain exploration/demo evidence unless repeated as full report-grade runs with complete audit metadata.
