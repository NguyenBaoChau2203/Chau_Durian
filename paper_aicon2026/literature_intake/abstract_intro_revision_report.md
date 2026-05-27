# Abstract and Introduction Revision Report

## Files Edited

- `paper_aicon2026/latex/main.tex`
- `paper_aicon2026/latex/sections/01_introduction.tex`
- `paper_aicon2026/literature_intake/abstract_intro_revision_report.md`

No ML/source code was modified. No experiments were rerun. No citations were added. `references.bib` was not edited.

## Title

Kept the existing title:

`Leakage-Aware Acoustic Signal Processing for Non-Destructive Durian Ripeness Classification Using Machine Learning`

The title is academic, concise, and consistent with the current paper scope.

## Abstract Summary

Rewrote the abstract as a compact conference-style summary covering:

- non-destructive durian ripeness classification from tapping-acoustic signals;
- window-level leakage risk in windowed acoustic data;
- 2048-sample windows, three-level Daubechies-2 DWT, handcrafted acoustic features, and feature whitelisting;
- group-aware holdout evaluation, StratifiedGroupKFold, and fold-local StandardScaler and SMOTE;
- Random Forest, SVM-RBF, and XGBoost comparison;
- XGBoost + SMOTE as the consistently selected best model across five complete experimental runs;
- holdout macro-F1 `87.96 +/- 1.06%` and CV macro-F1 `87.34 +/- 0.43%`;
- scope limited to unseen groups/signals under the current group definition.

## Keywords Updated

Updated keywords to:

- durian ripeness classification;
- acoustic signal processing;
- non-destructive testing;
- discrete wavelet transform;
- group-aware evaluation;
- data leakage;
- machine learning.

## Introduction Claims Updated

- Improved the motivation flow from subjective fruit ripeness assessment to durian acoustic tapping and leakage-aware evaluation.
- Clarified that DWT decomposes each acoustic window into coefficient bands, while the final feature vector is formed from handcrafted raw-domain and wavelet-domain statistics.
- Added fold-local scaling and synthetic oversampling to the evaluation-leakage discussion.
- Updated contributions to match the finalized paper:
  - DWT-supported handcrafted acoustic feature pipeline;
  - leakage-aware grouped evaluation;
  - fold-local StandardScaler and SMOTE;
  - RF/SVM-RBF/XGBoost comparison;
  - repeated-seed reporting, normalization ablation, and signal-quality analysis.
- Added the aggregate holdout and cross-validation macro-F1 results with bounded interpretation.

## Claims Softened

- Avoided production-ready and solved-classification claims.
- Avoided claiming generalization to unseen physical fruits.
- Avoided cross-device, cross-session, or field generalization claims.
- Used "reduce window-level leakage risk" and avoided zero-leakage wording.
- Used "unseen groups/signals under the current group definition" for evaluation scope.
- Avoided any claim that DWT directly creates 69 features.

## Numeric Results

No numeric results were changed.

## Compile Result

Command run from `paper_aicon2026/latex/`:

```powershell
latexmk -pdf -interaction=nonstopmode -halt-on-error main.tex
```

Result: success. `main.pdf` compiles.

## Citation Warnings

No citation warnings were found in `main.log`.

## LaTeX Warnings

No `LaTeX Warning`, `Overfull`, or `Underfull` lines were found in `main.log` after this revision.
