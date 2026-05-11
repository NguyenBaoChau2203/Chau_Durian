## 1. Data Inventory And Git Policy

- [ ] 1.1 Inventory all tracked and local data/model/archive files above 25 MB and classify each as raw data, processed data, model artifact, report artifact, or archive
- [ ] 1.2 Identify files currently above GitHub's 50 MB warning threshold and any local files above the 100 MB hard limit
- [ ] 1.3 Define the repository size policy, including file categories that must stay out of normal Git history
- [ ] 1.4 Update `.gitignore` and documentation so future archives, restored data bundles, and generated large artifacts are not accidentally committed

## 2. Storage Backend Research And Recommendation

- [ ] 2.1 Compare DVC with remote storage, Git LFS, shared Google Drive/OneDrive, Hugging Face Datasets, and S3-compatible object storage for this project
- [ ] 2.2 Recommend a primary storage backend and one fallback based on privacy, cost, teammate setup burden, quota, and future report needs
- [ ] 2.3 Document the selected backend and alternatives in a data storage decision note
- [ ] 2.4 Define the data artifact catalog fields: artifact ID, local path, storage URI, size, checksum, version, role, privacy level, and restore instructions
- [ ] 2.5 Create an initial catalog for the current important datasets, processed feature tables, model artifacts, and large archives
- [ ] 2.6 Write a teammate restore guide for a fresh clone

## 3. Run History Structure

- [ ] 3.1 Create the `experiments/run_history/quick/`, `experiments/run_history/full/`, and `experiments/run_history/summaries/` structure
- [ ] 3.2 Define the `run.json` schema for run ID, timestamp, mode, Git commit, command, config, dataset artifact IDs, checksums, model parameters, metrics, runtime, environment, warnings, and output paths
- [ ] 3.3 Define the run index format using `index.csv` or `index.sqlite`
- [ ] 3.4 Add documentation explaining the difference between quick runs, full runs, and report-grade runs

## 4. Training Script Integration

- [ ] 4.1 Add a reusable run-history helper for creating run IDs, folders, metadata files, and artifact paths
- [ ] 4.2 Update the main training workflow to write run metadata and metrics for quick runs
- [ ] 4.3 Update the main training workflow to write run metadata and metrics for full runs
- [ ] 4.4 Capture standard artifacts for each run: metrics, classification report, confusion matrix, feature importance, training metadata, runtime, and notes
- [ ] 4.5 Validate one quick run and one full run produce complete run folders and index entries

## 5. AI Comparison Summary

- [ ] 5.1 Build a comparison input generator that reads the latest run and relevant prior runs from the run-history index
- [ ] 5.2 Ensure the comparison context includes metrics and metadata but excludes raw CSV rows and raw signal samples
- [ ] 5.3 Generate an AI-assisted summary with metric deltas, per-class changes, reliability concerns, report-ready findings, and next-step recommendations
- [ ] 5.4 Save each generated summary under `experiments/run_history/summaries/` and link it from the run record
- [ ] 5.5 Add a comparability warning when dataset version, split protocol, feature set, or evaluation mode differs between runs

## 6. Backfill And Verification

- [ ] 6.1 Backfill the most important existing v2/v4 experiment outputs into the normalized run-history format
- [ ] 6.2 Mark unknown historical metadata fields explicitly instead of guessing values
- [ ] 6.3 Generate an initial summary comparing the strongest historical runs available today
- [ ] 6.4 Run `openspec validate plan-data-storage-and-experiment-history` and fix any spec formatting issues
- [ ] 6.5 Commit the completed proposal artifacts before starting implementation
