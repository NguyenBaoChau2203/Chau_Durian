# DurianSoundAI — Project, model, rules, and skills audit

Date: 2026-07-31

Scope: source code, data layout, model/evaluation artifacts, inference/demo paths, project rules, local skills, installed Codex plugins, and selected GitHub skill repositories.

The manuscript was inspected but not modified. No training run or new scientific result was produced.

## Executive summary

The current advanced pipeline has useful safeguards: acoustic-feature whitelisting, group-aware splitting, and fold-local scaling/SMOTE. Its defensible result is limited to unseen signal groups under the current `source_file + source_column` definition. It does not establish unseen-fruit, cross-file, cross-device, cross-session, or field generalization.

The most serious issue is no longer ordinary window leakage inside a signal group. It is evaluation reuse: the same holdout has been inspected across several seeds, and the comparison utility ranks runs using holdout macro-F1. The next model upgrade should therefore start by repairing evaluation and artifact provenance, not by replacing XGBoost with a larger network.

## Current pipeline snapshot

| Item | Current state |
|---|---|
| Raw data | 11 CSV files, 545 source signals/columns |
| Windowing | 96 non-overlapping windows per signal, 2048 samples each |
| Feature data | 52,320 windows, 69 DWT `db2` level-3 features |
| Group definition | `source_file + source_column` when verified `fruit_id` is absent |
| Evaluation | Group-aware 80/20 split; five-fold group CV on training data |
| Fold-local steps | `StandardScaler` and SMOTE are inside the model pipeline |
| Promoted artifact | XGBoost + SMOTE, seed 999 |
| Recorded result | CV macro-F1 87.29%; holdout window macro-F1 88.64% |

## Must fix

### 1. Keep claims at signal-group level

`src/features/extract_features_v3_all_columns.py:226` falls back to `source_file + source_column`. The metadata tables do not contain verified fruit/session/device identities. Reconstructing the promoted seed-999 split shows that train and holdout both contain all 11 source files; each recorded v4 fold also contains all 11 files.

Consequences:

- Valid: unseen groups/signals under the current definition.
- Invalid: unseen fruits, unseen files, independent sessions, devices, operators, locations, or physical fruit-level generalization.
- `README.md:21`, `README.md:26`, `README.md:46`, and `README.md:234` currently exceed the evidence and must be corrected before being used as project-facing scientific documentation.

### 2. Stop selecting runs with the repeatedly viewed holdout

`src/evaluation/compare_train_profiles.py:164-169` selects the best run using `holdout_f1_macro`. `experiments/run_history/index.csv:23-26` records repeated seeds on the same dataset, with holdout macro-F1 ranging from 86.71% to 89.39%.

Required policy:

- Select model family, hyperparameters, preprocessing, SMOTE strategy, and seed policy using training-only group-aware CV.
- Freeze and version split assignments.
- Treat the existing multi-seed values as repeated grouped evaluations, not multiple pristine final holdouts.
- Do not promote the seed with the best holdout score.

### 3. Make every promoted model an immutable run bundle

The current source uses seed 42 at `src/models/train_model_advanced.py:70`, while `models/training_metadata.json:135` records seed 999. The trainer does not expose seed/config as a proper CLI input and overwrites shared model paths around `src/models/train_model_advanced.py:788`. Historical `run.json` files point to those mutable shared paths, and `models/model_registry.csv` has only a header.

A report-grade bundle should contain:

- model file and SHA-256;
- dataset SHA-256;
- train/holdout and fold assignments;
- resolved configuration and random seed;
- feature schema and order;
- Python/package versions and hardware/device mode;
- window-level predictions and group-aggregated predictions;
- metrics and promotion record.

### 4. Align evaluation with the inference decision unit

Training reports metrics per window near `src/models/train_model_advanced.py:794`. Inference combines 96 windows by majority vote at `src/inference/predict_live_advanced.py:293`.

Add deterministic out-of-fold aggregation by `group_id` and report both window-level and signal-group-level macro-F1/confusion matrices. Define aggregation before using it for model selection. Do not infer signal-level performance from window-level metrics.

### 5. Replace the current `report_grade` flag with real gates

The trainer currently passes an empty warning list and marks full runs report-grade near `src/models/train_model_advanced.py:909`. A report-grade run must instead verify the immutable bundle, group basis, dependency capture, split integrity, feature schema, and absence of silent dependency/model fallbacks.

### 6. Correct project-facing documentation before reuse

Besides the unseen-fruit claims, `README.md:56` says windows overlap, while the current extractor uses a stride equal to 2048. README also describes production/environmental robustness beyond the available evidence and states an MIT license although no root `LICENSE` file is present.

## Should fix

### Data and model risks

- Amplitude/clipping is a likely shortcut. RMS normalization and removal of scale-dependent features materially reduce scores in the existing ablations, while clipping rates differ by class. Keep this as a confounding warning; do not interpret feature importance or SHAP as physical ripeness mechanisms.
- Fit and predict with a named DataFrame or package the schema with the estimator. The current model is fit from NumPy while inference relies on JSON column order (`src/models/train_model_advanced.py:722`, `src/inference/predict_live_advanced.py:268`).
- Make YAML config authoritative. `configs/train_xgboost.yaml` and hard-coded XGBoost parameters at `src/models/train_model_advanced.py:271` disagree.
- Fix `data/Processed` versus `data/processed` in executable code before Linux/CI use. Git tracks the capital-`P` directory.
- Pin compatible Python, scikit-learn, imbalanced-learn, XGBoost, pandas, NumPy, SciPy, PyWavelets, matplotlib, and joblib versions.
- Replace `tests/test_feature_extraction_sanity.py:1` (`assert True`) with a real extractor/schema test. Add tests for the actual holdout builder, actual grouped CV path, saved-model feature parity, bundle hashes, and group aggregation.
- Mark `src/models/train_model.py` and `src/features/extract_features_advanced.py` as legacy/non-report entrypoints; they retain old path/split/column assumptions.

### Demo and service risks

- `src/inference/predict_live_advanced.py:207` samples repository raw data, much of which participated in training. Label this as a functional demo, not validation, and remove the “hoạt động hoàn hảo” message near line 333.
- Treat vote fractions and raw class probabilities as uncalibrated until evaluated with grouped out-of-fold calibration.
- Never load an untrusted `.pkl`; `joblib`/pickle can execute code. Verify an allowlisted artifact hash before loading.
- If `tools/local_demo_app.py` is ever bound beyond loopback, add authentication/CSRF protection and restrict downloadable artifacts. Its current project-root artifact route can expose raw/project files to any reachable client.

### Repository hygiene

- Large raw/features/model artifacts should have a documented storage policy (for example Git LFS or DVC-managed data), but do not clone those tool source repositories into this project.
- Resolve completed-but-active OpenSpec changes after explicit user review; do not automatically archive them.
- The generated OpenSpec profile remains custom and does not include `openspec-sync-specs`. Project rules now prohibit invoking the missing workflow until sync/archive behavior is verified.

## Proposed model-upgrade sequence

These are future implementation proposals, not completed experiments or manuscript results.

### Phase 0 — Evaluation integrity

1. Add CLI/resolved config support for seed, feature file, split manifest, model parameters, sampler, and device.
2. Freeze grouped split manifests and select only from training-only group CV.
3. Save immutable run bundles and promote by manifest rather than overwriting shared files.
4. Produce out-of-fold window predictions plus predeclared signal-group aggregation.
5. Capture dependency versions, warnings, fallback status, and hashes as hard gates.

### Phase 1 — Stronger classical baseline

1. Keep current XGBoost + SMOTE as the benchmark.
2. Compare SMOTE with class weighting/no-SMOTE inside the same grouped nested-CV protocol; the current table cannot isolate the effect of SMOTE.
3. Tune XGBoost conservatively using training-only grouped nested CV or grouped randomized search. Do not tune on the existing holdout.
4. Calibrate probabilities using only grouped out-of-fold training predictions, then evaluate abstention/low-confidence handling.
5. Add signal-quality gates for clipping, silence, invalid length, and out-of-distribution feature ranges.

### Phase 2 — Acoustic representation improvements

1. Compare the current DWT features with a compact, documented fusion of scale-robust spectral features such as log-mel/MFCC and spectral-shape statistics.
2. Keep raw-amplitude and normalized branches explicit so performance dependent on recording gain remains visible.
3. Use group-level permutation/ablation analysis for diagnosis, not causal interpretation.

### Phase 3 — Deep audio models only after protocol maturity

Do not jump directly to CNN, Transformer, YAMNet, or large pretrained audio embeddings on the current evaluation setup. Larger models can learn amplitude/device/session shortcuts more efficiently. Consider them only after evaluation units, immutable splits, and genuinely independent acquisition groups are available.

## Rules and skills remediation completed

- Installed native Codex plugin `agent-skills@agent-skills` 1.0.0 from `addyosmani/agent-skills`.
- Installed native Codex plugin `ponytail@ponytail` 4.8.4. Its default mode is set to `off`; enable review/audit explicitly only after reviewing/trusting hooks.
- Installed project-local, commit-pinned skills:
  - `exploratory-data-analysis`;
  - `scientific-visualization`;
  - `skill-scanner`.
- Installed `@fission-ai/openspec` 1.6.0 and regenerated Antigravity, Claude, Codex, and Gemini adapters.
- Moved interrupted OpenSpec 1.3.1 duplicates to `.agents/quarantine/openspec-1.3.1/`; nothing was deleted.
- Moved the economics/social-science review prompts to `.claude/commands/quarantine/economics-review/`; nothing was deleted.
- Added read-only DurianSoundAI review commands and normalized `AGENTS.md`, `CLAUDE.md`, `.ai-context/EXPERIMENT_RULES.md`, `.ai-context/CONVENTIONS.md`, and `.ai-context/PROJECT_BRIEF.md`.
- Recorded sources, versions, revisions, licenses, and install scope in `configs/agent_tooling.lock.json`.

Known cautions:

- Addy's full lifecycle pack overlaps with installed Superpowers in planning, TDD, debugging, review, and Git workflows. It has no Codex lifecycle hooks; invoke its namespaced skills intentionally rather than mixing two complete process stacks in one task.
- Ponytail has lifecycle hooks and defaults upstream to `full`; this installation is explicitly configured `off` to avoid weakening scientific/TDD rigor.
- A global `openspec-sdd` skill from an unrelated WinForms project was not deleted because doing so could affect other repositories. Project rules explicitly prohibit using it here.

## Skill security scan

- Active project OpenSpec and selected scientific skills: no automated finding.
- `skill-scanner` flags its own threat-pattern documentation; these are expected defensive false positives, not executing instructions.
- Addy's browser-testing skill produced one defensive false positive because it shows “ignore previous instructions” as browser content that must be treated as untrusted data.
- No confirmed secret, exfiltration, reverse shell, dynamic execution, symlink escape, frontmatter hook, or npm lifecycle-install payload was found in the installed skill directories.
- Ponytail's hook code writes local mode/config state and injects its rules; no network exfiltration was identified. Hook trust remains a manual Codex decision.

## Can ignore

- `StandardScaler` is unnecessary for tree models but is not a leakage defect because it is fold-local.
- Current feature whitelisting excludes metadata from `X`.
- Cached-feature and live-feature calculations match to numerical precision in the inspected sample.
- Tool-specific OpenSpec copies under `.agent`, `.claude`, `.codex`, and `.gemini` are intentional adapters; the stale duplicate Codex-discovery copy was quarantined.
- Quarantine directories can remain untracked until the user decides whether to keep or remove them.

## Do not follow

- Do not claim unseen fruits, true physical generalization, field/device/session robustness, production readiness, or zero leakage.
- Do not select seed 2203 merely because its observed holdout macro-F1 is 89.39%.
- Do not restore plain window-level splitting for report-grade runs.
- Do not treat the demo's random in-repository prediction as an independent test.
- Do not interpret impurity importance/SHAP as causal acoustic evidence.
- Do not install all 158 K-Dense skills, or clone Hugging Face/NVIDIA/MLOps repositories, without a concrete project requirement.
- Do not follow WinForms/BLL/DAL/.NET instructions from the unrelated global `openspec-sdd` skill.

## Verification performed

- Project Python 3.14.4: `74 passed`.
- `compileall` over `src`, `experiments`, and `tools`: passed.
- OpenSpec 1.6.0 strict validation: 3/3 changes passed.
- `configs/agent_tooling.lock.json`: valid JSON.
- `AGENTS.md` and `CLAUDE.md`: identical SHA-256.
- Active reviewer prompts contain no economics/econometrics persona or old severity taxonomy.
- Protected manuscript and model source files were not modified.
