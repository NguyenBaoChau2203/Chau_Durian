# Final Code-to-Paper Consistency Audit

Manuscript: `paper_aicon2026/latex/main.tex` and `paper_aicon2026/latex/main.pdf`  
Repository: `D:\NguyenBaoChau_DurianSoundAI`  
Audit date: 2026-05-28

## 1. Verdict: minor issues

No serious code-to-paper mismatch was found. The dataset counts, feature-engineering description, evaluation protocol, model comparison, and numeric results in Tables 1-10 are consistent with the active scripts and result artifacts.

There is one minor paper wording issue:

- Table 10 values match `high_clip_window_ratio` from `experiments/v4_signal_quality_ablation/clipping_by_label.csv`, meaning the percentage of windows whose `clip_ratio` is greater than 5%. The current table caption/header says only "clipping rate", which is underspecified because the repository also contains sample-level clipping ratios.

There is also one repository-config note, not a manuscript mismatch:

- `configs/eval_group_cv.yaml` and `configs/train_xgboost.yaml` are templates and do not match the active reported run configuration in every detail. The reported runs use the hardcoded active training script settings in `src/models/train_model_advanced.py`; the manuscript matches those active settings.

## 2. Files inspected

Manuscript and PDF:

- `paper_aicon2026/latex/main.tex`
- `paper_aicon2026/latex/main.pdf` extracted with `pdftotext`
- `paper_aicon2026/latex/main.log`
- `paper_aicon2026/latex/sections/01_introduction.tex`
- `paper_aicon2026/latex/sections/02_related_work.tex`
- `paper_aicon2026/latex/sections/03_methodology.tex`
- `paper_aicon2026/latex/sections/04_experiments.tex`
- `paper_aicon2026/latex/sections/05_results.tex`
- `paper_aicon2026/latex/sections/06_limitations.tex`
- `paper_aicon2026/latex/sections/07_conclusion.tex`

Code and configs:

- `src/features/extract_features_v3_all_columns.py`
- `src/features/extract_features_advanced.py`
- `src/models/train_model_advanced.py`
- `src/utils/train_profiles.py`
- `src/utils/train_profile_cli.py`
- `src/utils/analyze_clipping_v3.py`
- `src/evaluation/leakage_checks.py`
- `src/evaluation/group_cv.py`
- `configs/feature_v3.yaml`
- `configs/eval_group_cv.yaml`
- `configs/train_xgboost.yaml`

Data, metadata, and result artifacts:

- `data/Processed/durian_features_v3_all_columns.csv`
- `data/Processed/raw_inventory_v3.csv`
- `data/Processed/source_metadata_template.csv`
- `data/metadata/dataset_version.md`
- `data/metadata/fruits.csv`
- `data/metadata/recordings.csv`
- `experiments/run_history/index.csv`
- `experiments/run_history/full_gpu/20260520T234658_full_2903bab_web-full_gpu/*`
- `experiments/run_history/full_gpu/20260527T020124_full_d11c898_web-full_gpu/*`
- `experiments/run_history/full_gpu/20260527T023358_full_9035dbc_web-full_gpu/*`
- `experiments/run_history/full_gpu/20260527T030516_full_8a115b7_web-full_gpu/*`
- `experiments/run_history/full_gpu/20260527T033429_full_37ea070_web-full_gpu/*`
- `experiments/v4_signal_normalization_ablation/metrics_summary.csv`
- `experiments/v4_signal_normalization_ablation/training_metadata.json`
- `experiments/v4_signal_quality_ablation/clipping_by_label.csv`
- `experiments/v4_signal_quality_ablation/notes.md`
- `paper_aicon2026/results_summary.md`
- `paper_aicon2026/TODO_AFTER_MULTI_SEED_RUNS.md`

## 3. Dataset consistency result

Pass.

The processed feature file contains 52,320 rows, 79 columns total, and 69 feature columns after metadata exclusion. It contains 545 unique `group_id` values and 545 unique `source_file + source_column` combinations; these are one-to-one in the current artifact. Each group has 96 windows.

The raw inventory confirms 545 signal columns, 198,000 samples per signal column, 96 complete 2048-sample windows per signal, and 1,392 leftover samples per signal. All 11 raw CSV inventory entries have `structure_ok=yes`.

Dataset summary:

| Item | Paper | Artifact check | Result |
|---|---:|---:|---|
| Total windows | 52,320 | 52,320 | Match |
| Total groups/signals | 545 | 545 | Match |
| Training windows | 41,856 | 41,856 | Match |
| Training groups | 436 | 436 | Match |
| Holdout windows | 10,464 | 10,464 | Match |
| Holdout groups | 109 | 109 | Match |

Class distribution:

| Class | Paper total | Paper train | Paper holdout | Artifact check | Result |
|---|---:|---:|---:|---|---|
| Xanh | 17,280 | 13,824 | 3,456 | label 0: 17,280 / 13,824 / 3,456 | Match |
| Chin | 17,280 | 13,824 | 3,456 | label 1: 17,280 / 13,824 / 3,456 | Match |
| Vua chin | 17,760 | 14,208 | 3,552 | label 2: 17,760 / 14,208 / 3,552 | Match |

Note: result artifacts often display label 2 as `Vua`, while the paper uses `Vua chin`. This is a display-name difference only; the class counts and raw label mapping match.

## 4. Feature-engineering consistency result

Pass.

The manuscript's 69-feature description matches the active feature extractor and processed feature file:

| Feature group | Paper | Code/artifact check | Result |
|---|---:|---:|---|
| Raw-domain features | 5 | `Raw_Energy`, `Raw_RMS`, `Raw_ZCR`, `Raw_Skewness`, `Raw_Kurtosis` | Match |
| DWT-domain statistics | 60 | 4 bands x 15 statistics | Match |
| Energy-ratio features | 4 | `L3_cA_EnergyRatio`, `L3_cD_EnergyRatio`, `L2_cD_EnergyRatio`, `L1_cD_EnergyRatio` | Match |
| Total | 69 | 69 feature columns in CSV | Match |

DWT description:

| Paper claim | Code/artifact check | Result |
|---|---|---|
| 2048-sample windows | `WINDOW_SIZE = 2048`; raw inventory confirms 96 windows per 198,000-sample signal | Match |
| 3-level DWT | `MAX_LEVEL = 3` | Match |
| `db2` wavelet | `WAVELET = "db2"` | Match |
| Bands `cA3`, `cD3`, `cD2`, `cD1` | `pywt.wavedec(..., level=3)` produces `L3_cA`, `L3_cD`, `L2_cD`, `L1_cD` | Match |
| 15 stats per band | Entropy, Mean, Variance, StdDev, Max, Min, Median, Energy, RMS, PeakToPeak, ZCR, Skewness, Kurtosis, MAD, IQR | Match |

The feature whitelist claim also matches the active training script: `get_expected_feature_columns()` accepts only acoustic feature prefixes `Raw_`, `L1_`, `L2_`, and `L3_`, while excluding labels, source identifiers, `group_id`, clipping metadata, and other non-acoustic fields.

## 5. Evaluation-protocol consistency result

Pass.

The active training pipeline implements the manuscript's evaluation protocol:

- `group_id` operationally corresponds to one signal/source column in the current feature artifact. `fallback_group_id()` constructs `source_file::col_NNN`, and the processed CSV has a one-to-one mapping between `group_id` and `source_file + source_column`.
- The holdout split is group-aware and checks that train and holdout groups do not overlap.
- Cross-validation is run only on the training partition.
- `build_group_cv()` uses `StratifiedGroupKFold(n_splits=5, shuffle=True, random_state=RANDOM_STATE)` when available.
- `StandardScaler` is inside the model pipeline, so it is fit only during each fold's training fit.
- `SMOTE` is inside the imbalanced-learn pipeline, so it is applied during training-fold fit only, not before splitting and not to validation or holdout data.
- The best model is selected by cross-validation macro-F1 on the training partition. The holdout set is used after model selection for final evaluation.

Implementation nuance: the run metadata names the holdout strategy as `GroupShuffleSplit`, but the active code implements a custom group-aware holdout search using `StratifiedShuffleSplit` over unique groups and then verifies no group overlap. The paper says "group-aware holdout split" rather than naming `GroupShuffleSplit`, so this is not a paper mismatch.

## 6. Model/result consistency result

Pass for all numeric results.

### Table 3: hyperparameters

The paper matches the active training script:

| Component | Paper | Active code check | Result |
|---|---|---|---|
| Random Forest + SMOTE | `n_estimators=500`, `class_weight=balanced`, `random_state=42`, `n_jobs=-1` | Same in `build_models()` | Match |
| SVM-RBF + SMOTE | `kernel=rbf`, `class_weight=balanced`, `probability=True`, `random_state=42`, `C=1.0`, `gamma=scale` | Same, with `C` and `gamma` as sklearn defaults | Match |
| XGBoost + SMOTE | `n_estimators=500`, `max_depth=6`, `learning_rate=0.1`, `eval_metric=mlogloss`, `tree_method=hist`, `n_jobs=-1`, `random_state=42` | Same in active script | Match |
| SMOTE | `random_state=42`, default `sampling_strategy=auto`, default `k_neighbors=5` | `SMOTE(random_state=RANDOM_STATE)` | Match |
| StandardScaler | defaults | `StandardScaler()` | Match |
| StratifiedGroupKFold | `n_splits=5`, `shuffle=True`, `random_state=42` | Same | Match |

The full GPU report-grade runs pass `xgb_device=cuda` through the training profile, and the active script also sets XGBoost implementation flags `use_label_encoder=False`, `verbosity=0`, and `device=xgb_device`. The manuscript already states that hardware acceleration is an implementation detail, so this is not a factual mismatch. If strict reproducibility detail is desired, Table 3 could mention `device=cuda` for the full GPU reference runs.

Inactive config note: `configs/train_xgboost.yaml` lists template values (`n_estimators=300`, `max_depth=4`, `learning_rate=0.05`) and `configs/eval_group_cv.yaml` says `cv_strategy: group_kfold`. These files are explicitly templates and were not used by the report-grade runs. The manuscript matches the active script and run artifacts.

### Tables 4-6: reference seed 42

Reference run: `experiments/run_history/full_gpu/20260520T234658_full_2903bab_web-full_gpu`.

| Result | Paper | Artifact | Match |
|---|---:|---:|---|
| Best model | XGBoost + SMOTE | XGBoost + SMOTE | Match |
| Holdout accuracy | 87.61 | 87.61 | Match |
| Holdout macro-F1 | 87.67 | 87.67 | Match |
| CV macro-F1 | 87.57 | 87.57 | Match |

Confusion matrix:

| True class | Paper row | Artifact row | Match |
|---|---|---|---|
| Xanh | 3,052 / 355 / 49 | 3052 / 355 / 49 | Match |
| Chin | 407 / 2,986 / 63 | 407 / 2986 / 63 | Match |
| Vua chin | 150 / 272 / 3,130 | 150 / 272 / 3130 | Match |

Model comparison:

| Model | Paper CV accuracy | Paper CV macro-F1 | Artifact | Match |
|---|---:|---:|---|---|
| Random Forest + SMOTE | 83.64 +/- 1.84 | 83.57 +/- 1.84 | Same | Match |
| SVM-RBF + SMOTE | 79.00 +/- 1.88 | 79.15 +/- 1.87 | Same | Match |
| XGBoost + SMOTE | 87.59 +/- 1.07 | 87.57 +/- 1.06 | Same | Match |

### Tables 7-8: multi-seed results

All five report-grade full GPU runs match the paper:

| Seed | Paper holdout accuracy | Paper holdout macro-F1 | Paper CV macro-F1 | Artifact match |
|---:|---:|---:|---:|---|
| 42 | 87.61 | 87.67 | 87.57 | Match |
| 2026 | 86.70 | 86.71 | 87.39 | Match |
| 2203 | 89.43 | 89.39 | 86.66 | Match |
| 1512 | 87.31 | 87.37 | 87.79 | Match |
| 999 | 88.67 | 88.64 | 87.29 | Match |

Aggregate values were recomputed with sample standard deviation (`ddof=1`):

| Metric | Paper | Recomputed | Match |
|---|---:|---:|---|
| Holdout accuracy | 87.94 +/- 1.10 | 87.94 +/- 1.10 | Match |
| Holdout macro-F1 | 87.96 +/- 1.06 | 87.96 +/- 1.06 | Match |
| CV accuracy | 87.35 +/- 0.43 | 87.35 +/- 0.43 | Match |
| CV macro-F1 | 87.34 +/- 0.43 | 87.34 +/- 0.43 | Match |

### Table 9: normalization ablation

The paper correctly reports pooled five-fold CV macro-F1 from `experiments/v4_signal_normalization_ablation/metrics_summary.csv`, not holdout macro-F1.

| Setting | Paper | Artifact `f1_macro_pooled` x 100 | Match |
|---|---:|---:|---|
| Original features | 84.09 | 84.09 | Match |
| Remove DC | 84.02 | 84.02 | Match |
| RMS normalization | 80.56 | 80.56 | Match |
| Peak normalization | 79.81 | 79.81 | Match |
| 23 amplitude-independent features | 77.99 | 77.99 | Match |

### Table 10: clipping rates

The values match `high_clip_window_ratio` in `experiments/v4_signal_quality_ablation/clipping_by_label.csv`.

| Class | Paper | Artifact high-clipping window rate | Match |
|---|---:|---:|---|
| Xanh | 1.46 | 252 / 17,280 = 1.46 | Match |
| Chin | 13.11 | 2,266 / 17,280 = 13.11 | Match |
| Vua chin | 9.79 | 1,739 / 17,760 = 9.79 | Match |

Minor wording issue: these are not sample-level clipping ratios. The sample-level clip ratios in the same artifact are 0.20% for Xanh, 2.61% for Chin, and 1.64% for Vua. The paper should clarify that Table 10 reports high-clipping window rate using the `clip_ratio > 5%` threshold.

## 7. Claim-scope consistency result

Pass.

The manuscript does not overclaim:

| Claim type | Manuscript status | Result |
|---|---|---|
| Physical fruit-level generalization | Explicitly disclaimed; uses unseen groups/signals | Pass |
| Field-ready deployment | Not claimed | Pass |
| Production-ready system | Not claimed | Pass |
| Zero leakage | Not claimed; says "reduce window-level leakage risk" | Pass |
| Cross-device/cross-session robustness | Explicitly listed as not established and future work | Pass |

Metadata limitations are also handled correctly:

| Metadata limitation | Manuscript treatment | Result |
|---|---|---|
| 8-second acquisition duration | Treated as provider information, not independently verified | Pass |
| 24.75 kHz sampling frequency | Presented as implied/derived from 198,000 samples / 8 s | Pass |
| Missing device/tapping protocol/physical fruit IDs | Listed explicitly in limitations | Pass |

The repository metadata supports this cautious wording: `data/metadata/fruits.csv` and `recordings.csv` contain headers only, and `data/Processed/source_metadata_template.csv` has blank `fruit_id`, `device`, tapping, and session fields for current sources.

## 8. Any exact paper changes needed

One small wording change is recommended for factual precision. No numeric values need to change.

Recommended change in `paper_aicon2026/latex/sections/05_results.tex`:

- Change Table 10 caption from:
  `Observed clipping rate by class.`
- To:
  `Observed high-clipping window rate by class, where high clipping denotes windows with clip_ratio greater than 5%.`

Recommended Table 10 header change:

- Change:
  `Clipping rate (%)`
- To:
  `High-clipping windows (%)`

Recommended surrounding text change:

- Replace "observed clipping rate" with "observed high-clipping window rate" in Section 5.4 and the matching sentence in Section 6.

Optional reproducibility clarification, not required for factual correctness:

- In Table 3 or the hardware note, mention that the report-grade full GPU runs used `xgb_device=cuda` for XGBoost, while RF, SVM, scaling, and SMOTE are not GPU-scientific conditions.
- Consider updating or clearly de-emphasizing the inactive YAML templates if they may be read as active configs.

## 9. Final recommendation

The manuscript is consistent with the active repository code and generated results. It is ready from a code-to-paper consistency standpoint after the small Table 10 wording clarification.

Do not change the reported dataset counts, feature counts, model comparison values, confusion matrix, multi-seed table, aggregate means/stds, or normalization ablation values. Keep the current bounded claim scope: unseen groups/signals under the current group definition, not verified physical fruit-level, cross-device, cross-session, field, or production generalization.
