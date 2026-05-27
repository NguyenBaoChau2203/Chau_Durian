# Results Revision Report

## Files Edited

- `paper_aicon2026/latex/sections/05_results.tex`
- `paper_aicon2026/literature_intake/results_revision_report.md`

No ML/source code was modified. No experiments were rerun. `references.bib` was not edited.

## TODO Comments

- Removed 3 non-citation TODO comments from `05_results.tex`:
  - per-model comparison table placeholder;
  - confusion-matrix placeholder;
  - feature-importance placeholder.
- Remaining TODO comments in `05_results.tex`: 0.

## Tables Added Or Revised

- Added a compact reference complete experimental run table with:
  - run ID `20260520T234658_full_2903bab_web-full_gpu`;
  - seed 42;
  - XGBoost + SMOTE;
  - holdout accuracy 87.61%;
  - holdout macro-F1 87.67%;
  - CV macro-F1 87.57%.
- Revised the multi-seed robustness table for the five complete experimental runs.
- Kept and polished the aggregate multi-seed table:
  - holdout accuracy `87.94 +/- 1.10%`;
  - holdout macro-F1 `87.96 +/- 1.06%`;
  - CV accuracy `87.35 +/- 0.43%`;
  - CV macro-F1 `87.34 +/- 0.43%`.
- Kept and polished the normalization ablation table.
- Kept and polished the class clipping table.

## Figures Referenced Or Left As Placeholders

- No figures are referenced in the revised Results section.
- No figure placeholders were left, because confirmed artifact paths and figure filenames were not provided in the current task.

## Claims Softened

- Stated that XGBoost + SMOTE was consistently selected as best only under the compared models, current dataset, current group definition, and current protocol.
- Interpreted holdout variation as sensitivity to selected signal groups, not as evidence of broader generalization.
- Interpreted amplitude/energy features as useful under the current dataset while noting possible sensitivity to tapping force, microphone position, recording device, and session-specific acquisition conditions.
- Treated clipping as signal-quality evidence and a limitation, not as a solved issue.
- Used "unseen groups/signals under the current group definition" and avoided fruit-level generalization claims.
- Used "reduce window-level leakage risk" and avoided zero-leakage wording.

## Compile Result

Command run from `paper_aicon2026/latex/`:

```powershell
latexmk -pdf -interaction=nonstopmode -halt-on-error main.tex
```

Result: success. `latexmk` returned exit code 0 and reported that all targets for `main.pdf` are up-to-date.

## Citation Warnings

No citation warnings were found in `main.log`.

## LaTeX Warnings For Manual Review

No `LaTeX Warning`, `Overfull`, or `Underfull` lines were found in `main.log` after the Results revision.
