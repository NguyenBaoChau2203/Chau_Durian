# Consistency Fix After Visual Revision Report

Date: 2026-05-27

## Files edited

- `paper_aicon2026/latex/main.tex`
- `paper_aicon2026/latex/sections/03_methodology.tex`
- `paper_aicon2026/latex/sections/04_experiments.tex`
- `paper_aicon2026/latex/sections/05_results.tex`
- `paper_aicon2026/literature_intake/consistency_fix_after_visual_revision_report.md`

`paper_aicon2026/latex/sections/06_limitations.tex` was inspected but not edited.

## Fix summary

- Ablation wording fixed: yes. The normalization ablation is now described as an auxiliary v4 RF-based experiment using RandomForestClassifier with 100 trees and no SMOTE. The table caption now states that values are pooled five-fold macro-F1 percentages. The text also states that the auxiliary ablation is not directly comparable to the main XGBoost + SMOTE holdout macro-F1 of 87.67%.
- Confusion matrix artifact verified or replaced with table: replaced with a LaTeX table. The PNG at `reports/figures/confusion_matrix_holdout_test.png` did not match the reference CSV values from `experiments/run_history/full_gpu/20260520T234658_full_2903bab_web-full_gpu/confusion_matrix_holdout.csv`.
- Model comparison artifact verified or replaced with table: replaced with a LaTeX table. The PNG at `reports/figures/model_comparison.png` showed older rounded values and did not exactly match `experiments/run_history/full_gpu/20260520T234658_full_2903bab_web-full_gpu/model_comparison.csv`.
- 15 DWT statistics added: yes. Methodology now lists Entropy, Mean, Variance, StdDev, Max, Min, Median, Energy, RMS, PeakToPeak, ZCR, Skewness, Kurtosis, MAD, and IQR.
- Class distribution table added: yes, in `paper_aicon2026/latex/sections/04_experiments.tex`.
- Hyperparameter table added: yes, in `paper_aicon2026/latex/sections/04_experiments.tex`.

## Compile result

Compile command run from `paper_aicon2026/latex`:

```powershell
latexmk -pdf -interaction=nonstopmode -halt-on-error main.tex
```

Result: success. `main.pdf` compiles to 13 pages.

## Warning and search checks

- Citation warnings: none found in the final `main.log`; BibTeX reports `warning$ -- 0` in `main.blg`.
- LaTeX warnings: none found in the final `main.log` for `LaTeX Warning`, natbib warnings, undefined references, overfull boxes, or underfull boxes.
- Required manuscript searches returned no matches for: `TODO`, `eliminate leakage`, `zero leakage`, `unseen fruits`, `production-ready`, `deployment-ready`, `field-ready`, `solved`, `holdout macro-F1 in this ablation`, and `STFT`.

## Unresolved concerns

- The requested evidence file `paper_aicon2026/literature_intake/evidence_report_aicon2026.md` was not present at that path. The consistency checks used the listed CSV/JSON evidence files that were present.
- No ML/source code was modified, experiments were not rerun, `references.bib` was not edited, and no commit was created.
