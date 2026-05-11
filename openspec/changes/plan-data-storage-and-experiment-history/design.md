## Context

The repository now contains many CSV files between roughly 45 MB and 93 MB. GitHub accepted them, but warned about files above 50 MB and will reject any future single file above 100 MB. The previous push also failed because archive files exceeded GitHub's hard limit. This makes normal Git unsuitable as the long-term storage layer for raw recordings, large processed datasets, and compressed archives.

The ML workflow also needs stronger experiment traceability. Existing experiment folders contain useful artifacts, but the run history is not normalized enough to answer report questions such as which run used which dataset version, whether a metric improvement is meaningful, or which run should be cited in the thesis.

Stakeholders are the project author, two teammates who need to clone and inspect the repo, future AI agents that need durable project context, and reviewers who need credible metrics in the final report.

## Goals / Non-Goals

**Goals:**
- Keep GitHub focused on source code, documentation, OpenSpec changes, lightweight reports, and metadata manifests.
- Choose a practical storage strategy for large datasets and archives so teammates can restore data without cloning a huge repository.
- Add a consistent experiment-history design with quick runs, full runs, and AI-assisted summaries.
- Make every future model run reproducible enough for report tables and method explanations.
- Make metric comparison explicit so future AI analysis can identify improvements, regressions, and invalid comparisons.

**Non-Goals:**
- Replace the ML model family or redesign feature extraction as part of this change.
- Upload private/raw data to an AI service.
- Build a full MLOps platform such as MLflow unless the lightweight design proves insufficient.
- Rewrite all historical artifacts immediately; backfill only the most important prior runs first.

## Decisions

1. **Use Git for code and manifests, not large binary/data archives**
   - Decision: large raw datasets, processed feature tables, compressed archives, and model bundles should be moved out of normal Git history over time. Git will retain checksummed manifests, documentation, scripts, and small report artifacts.
   - Rationale: GitHub's 100 MB hard limit and 50 MB warning threshold make large CSV growth risky. A lightweight Git repo is easier for teammates and AI agents to clone.
   - Alternatives considered: keep all CSVs in Git, but that will keep making the repo heavier and can fail again as files grow.

2. **Prefer artifact storage plus a metadata catalog instead of storing raw files inside a database**
   - Decision: raw CSV/audio-derived artifacts should live in artifact storage; a small metadata catalog should track file identity, checksum, version, source path, storage URI, and intended use.
   - Rationale: databases are good for metadata and queryable run records, but raw CSV files and archives are better stored as files in object storage, DVC remotes, or shared dataset hosting.
   - Alternatives considered: storing blobs in SQLite/Postgres, but that complicates backup, cloning, and teammate access without solving GitHub file-size pressure.

3. **Shortlist storage backends before implementation**
   - Decision: evaluate DVC + remote storage, Git LFS, shared Google Drive/OneDrive, Hugging Face Datasets, and S3-compatible object storage such as Cloudflare R2.
   - Rationale: the best backend depends on privacy, budget, teammate setup burden, and whether the dataset can be public.
   - Current recommendation: start with DVC plus a shared-drive or cloud remote if the data must stay private; use Hugging Face Datasets only if the dataset can be public or access-controlled; avoid Git LFS as the main plan unless the team accepts bandwidth/quota management.

4. **Create a normalized run-history folder**
   - Decision: use `experiments/run_history/` with three main areas: `quick/`, `full/`, and `summaries/`. Each run gets a timestamped folder containing structured metadata and artifacts.
   - Rationale: this matches the user's mental model and separates fast development checks from report-grade full evaluations.
   - Proposed structure:
     - `experiments/run_history/quick/<run-id>/`
     - `experiments/run_history/full/<run-id>/`
     - `experiments/run_history/summaries/<run-id>-summary.md`
     - `experiments/run_history/index.csv` or `index.sqlite`
   - Run IDs should include timestamp, mode, git short SHA, and optional experiment slug.

5. **Use machine-readable run records as the source of truth**
   - Decision: each run should write `run.json` and metrics files first, then generate human-readable notes and plots from those records.
   - Rationale: AI summaries and report tables become more reliable when they consume structured metrics rather than scattered prose.
   - Required artifacts include dataset manifest, command/config, environment, model parameters, train/validation protocol, core metrics, per-class metrics, confusion matrix, feature importance, runtime, warnings, and output file paths.

6. **AI summaries compare metrics, not raw data**
   - Decision: AI comparison should receive structured metrics, metadata, and prior summary records, not raw CSV rows.
   - Rationale: this reduces privacy risk, avoids unnecessary token cost, and keeps the analysis focused on report-relevant evidence.
   - The summary should identify metric deltas, per-class changes, protocol differences, and whether the comparison is fair.

## Risks / Trade-offs

- [DVC or external storage adds setup burden] -> provide a short teammate restore guide and a fallback direct-download manifest.
- [External links can break] -> store checksums, artifact IDs, and mirror information in the manifest.
- [Historical runs may be incomplete] -> backfill only the strongest prior runs and mark missing metadata explicitly.
- [AI summaries can overstate conclusions] -> require the summary to flag comparability limits and cite the exact metrics used.
- [GitHub still contains already-pushed large CSVs] -> treat full migration out of Git as a follow-up cleanup after storage selection, potentially requiring history rewrite or a new clean repo policy.

## Migration Plan

1. Inventory all tracked files above 25 MB and classify them as raw data, processed data, model artifact, report artifact, or archive.
2. Choose the storage backend based on privacy, setup burden, quota, and teammate access.
3. Create a data artifact manifest with file path, size, checksum, storage URI, dataset role, and restore instructions.
4. Update `.gitignore` and team docs to prevent future large archives or raw exports from being added accidentally.
5. Add the `experiments/run_history/` structure and run-record schema.
6. Integrate run logging into the main training script and the quick/full experiment entry points.
7. Backfill the most important prior experiment outputs into normalized run records.
8. Add AI summary generation that compares the latest run against indexed prior runs.
9. Validate with one quick run and one full run, then document the workflow for teammates.

Rollback strategy:
- If the selected storage backend is too hard for teammates, keep the manifest format and switch only the storage URI provider.
- If the run-history schema is too heavy, keep mandatory `run.json`, metrics, and summary while making extra artifacts optional.

## Open Questions

- Can the dataset be public, or must it remain private to the team?
- Which storage account should own the dataset: the project author, the group, university storage, or a public dataset host?
- Are teammates comfortable installing DVC, or should the first version use plain download links plus checksums?
- Which metric should be the primary report metric: accuracy, macro F1, weighted F1, or class-specific recall for ripe/mid-ripe/unripe?
- Should model binaries stay in Git for now, move to artifact storage, or be regenerated from logged runs?
