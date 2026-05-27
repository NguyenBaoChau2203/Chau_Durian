# Limitations and Conclusion Revision Report

## Files Edited

- `paper_aicon2026/latex/sections/06_limitations.tex`
- `paper_aicon2026/latex/sections/07_conclusion.tex`
- `paper_aicon2026/literature_intake/limitations_conclusion_revision_report.md`

No ML/source code was modified. No experiments were rerun. No citations were added. `references.bib` was not edited.

## Main Limitations Added Or Revised

- Clarified that the current `group_id` values may represent signal-source identifiers rather than verified physical fruit identifiers.
- Framed holdout performance as performance on unseen groups/signals under the current group definition.
- Stated that the current dataset does not establish cross-device, cross-session, cross-location, or field robustness.
- Connected holdout variation across random states to sensitivity to selected signal groups.
- Added the amplitude/energy limitation from the normalization ablation, including possible sensitivity to tapping force, microphone position, recording device, and session conditions.
- Added class-dependent clipping rates as signal-quality limitations:
  - `Xanh`: 1.46%;
  - `Chin`: 13.11%;
  - `Vua chin`: 9.79%.

## Conclusion Claims Updated

- Summarized the paper contributions as:
  - leakage-aware grouped evaluation for windowed durian tapping signals;
  - DWT-supported handcrafted acoustic feature extraction;
  - fold-local StandardScaler and SMOTE;
  - comparison of Random Forest, SVM-RBF, and XGBoost;
  - repeated-seed reporting.
- Reported the aggregate result:
  - holdout macro-F1 `87.96 +/- 1.06%`;
  - CV macro-F1 `87.34 +/- 0.43%`.
- Stated that XGBoost + SMOTE was consistently selected as best under the compared models and current protocol.
- Ended with future work on physical fruit-level identifiers, larger and more diverse acquisition, controlled tapping, cross-device/cross-session validation, and deep learning only with leakage-safe evaluation preserved.

## Claims Softened

- Avoided production-ready, solved-classification, and field-deployment claims.
- Avoided claiming generalization to unseen physical fruits.
- Used "reduce window-level leakage risk" rather than zero-leakage wording.
- Used "unseen groups/signals under the current group definition" for generalization scope.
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
