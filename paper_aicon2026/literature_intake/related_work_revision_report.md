# Related Work Revision Report

## Files Edited

- `paper_aicon2026/latex/sections/02_related_work.tex`
- `paper_aicon2026/literature_intake/related_work_revision_report.md`

No ML/source code was modified. `references.bib` was not edited manually.

## Summary Of Improvements

- Rewrote Related Work from short note-like paragraphs into six conference-paper subsections:
  - Non-Destructive Fruit Ripeness Assessment
  - Acoustic Tapping and Impulse-Response Analysis
  - Wavelet-Based Acoustic Feature Extraction
  - Leakage-Aware and Group-Aware Evaluation
  - Imbalanced Learning and Fold-Safe Resampling
  - Positioning of the Present Study
- Added a clearer progression from broad fruit NDT, to durian-specific non-acoustic NDT, to acoustic durian prior work, to the paper's grouped-evaluation contribution.
- Added a final positioning subsection emphasizing that the contribution is the combined protocol: windowed durian tapping signals, DWT-supported handcrafted feature extraction, fold-local preprocessing and SMOTE, and group-aware evaluation.

## Claims Softened

- Wavelet claims were kept application-level: the text says imported wavelet/acoustic fruit papers support wavelet representations in acoustic fruit analysis, not foundational DWT theory.
- The text explicitly says DWT decomposes windows into coefficient bands and that the final 69-dimensional vector is formed from handcrafted statistics, avoiding the claim that DWT directly creates 69 features.
- Evaluation wording uses "reduce window-level leakage risk" and "unseen groups/signals under the available group definition."
- The positioning subsection states that the paper does not claim deployment readiness or verified generalization beyond the current evaluation setting.

## Citations Moved Or Added

- Kept broad NDT review citations: `liAdvancesNonDestructiveEarly2018`, `liuNonDestructiveDetectionFruit2025`.
- Added durian non-acoustic NDT citations to Related Work: `timkhumNondestructiveClassificationDurian2012`, `ditcharoenImprovingNondestructiveMaturity2023`.
- Kept and reorganized acoustic fruit/durian citations: `chenWatermelonRipenessDetection2018`, `chenNondestructiveAcousticScreening2021`, `phoophuangpairojDurianRipenessStriking2014`, `phoophuangpairojComputerizedUnripeRipe2013`, `nguyenMachineLearningBasedAcoustic2025`, `orkwehaRFAConvKANNovelDeep2025`.
- Kept leakage citations: `hammerlaLetsNotStick2015`, `brookshireDataLeakageDeep2024`.
- Kept imbalanced learning and fold-safe resampling citations: `chawlaSMOTESyntheticMinority2002`, `santosCrossValidationImbalancedDatasets2018`, `demirciogluApplyingOversamplingCrossvalidation2024`.
- No new BibTeX entries were added.

## Compile Result

Command run from `paper_aicon2026/latex/`:

```powershell
latexmk -pdf -interaction=nonstopmode -halt-on-error main.tex
```

Result: success. `latexmk` returned exit code 0 and reported that all targets for `main.pdf` are up-to-date.

## Citation Warnings

No undefined citation warnings were found in `main.log`.

## LaTeX Warnings For Manual Review

- `main.log` reports one overfull hbox: `Overfull \hbox (30.41953pt too wide) in paragraph at lines 15--23`.
