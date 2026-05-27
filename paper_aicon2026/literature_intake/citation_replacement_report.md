# Citation Replacement Report

## Scope

Replaced citation TODO placeholders in:

- `paper_aicon2026/latex/sections/01_introduction.tex`
- `paper_aicon2026/latex/sections/02_related_work.tex`

No `.bib` entries were added, and `paper_aicon2026/latex/references.bib` was not edited manually.

## Placeholders Replaced

Total citation placeholder occurrences replaced: 12.

| Placeholder | Replacement |
|---|---|
| `TODO-nondestructive-fruit-assessment` | `liAdvancesNonDestructiveEarly2018,liuNonDestructiveDetectionFruit2025` |
| `TODO-acoustic-tapping-fruit-quality` | `phoophuangpairojDurianRipenessStriking2014,nguyenMachineLearningBasedAcoustic2025,orkwehaRFAConvKANNovelDeep2025,phoophuangpairojComputerizedUnripeRipe2013` |
| `TODO-wavelet-audio-vibration-features` | `chenWatermelonRipenessDetection2018,chenNondestructiveAcousticScreening2021` |
| `TODO-windowed-signal-leakage` | `hammerlaLetsNotStick2015,brookshireDataLeakageDeep2024` |
| `TODO-fruit-ripeness-sensing-survey` | `liAdvancesNonDestructiveEarly2018,liuNonDestructiveDetectionFruit2025` |
| `TODO-acoustic-tapping-agricultural-products` | `chenWatermelonRipenessDetection2018,chenNondestructiveAcousticScreening2021,phoophuangpairojDurianRipenessStriking2014,nguyenMachineLearningBasedAcoustic2025,orkwehaRFAConvKANNovelDeep2025,phoophuangpairojComputerizedUnripeRipe2013` |
| `TODO-discrete-wavelet-transform` | `chenWatermelonRipenessDetection2018,chenNondestructiveAcousticScreening2021` |
| `TODO-wavelet-machine-learning-signal-classification` | `chenWatermelonRipenessDetection2018,chenNondestructiveAcousticScreening2021` |
| `TODO-grouped-validation-signal-classification` | `hammerlaLetsNotStick2015,brookshireDataLeakageDeep2024` |
| `TODO-imbalanced-classification-metrics` | `santosCrossValidationImbalancedDatasets2018,demirciogluApplyingOversamplingCrossvalidation2024,chawlaSMOTESyntheticMinority2002` |

## Minimal Wording Adjustments

- In `02_related_work.tex`, the wavelet sentence was narrowed from broad audio/vibration/biomedical signal-classification wording to acoustic fruit screening and acoustic impulse-response analysis, matching the imported citations.
- In `02_related_work.tex`, the imbalanced-classification sentence was softened from "macro-averaged metrics" to "class-aware evaluation" because the approved citations primarily support imbalanced learning and fold-safe resampling rather than a dedicated macro-F1 metric standard.
- Citation-related `TODO: add verified citations...` sentences in `02_related_work.tex` were removed after citation replacement.
- Non-citation TODO comments in `05_results.tex` were intentionally left unchanged.

## Verification

Search checks after replacement:

- `TODO-`: 0 citation-placeholder matches in `paper_aicon2026/latex/sections/*.tex`.
- `TODO-smote-original`: 0 matches.
- `TODO-windowed-signal-leakage`: 0 matches.
- `TODO-nondestructive-fruit-assessment`: 0 matches.
- `TODO-acoustic-tapping-fruit-quality`: 0 matches.
- `TODO-wavelet-audio-vibration-features`: 0 matches.

Remaining TODO comments:

- 3 non-citation artifact TODO comments remain in `05_results.tex` by instruction.

## Compile Result

Command run from `paper_aicon2026/latex/`:

```powershell
latexmk -pdf -interaction=nonstopmode -halt-on-error main.tex
```

Result: success. `latexmk` returned exit code 0 and reported that `main.pdf` is up-to-date.

## Citation Warnings

No undefined citation warnings were found in `main.log`.

## LaTeX Warnings For Manual Review

- `main.log` reports one overfull hbox: `Overfull \hbox (30.41953pt too wide) in paragraph at lines 15--23`.
