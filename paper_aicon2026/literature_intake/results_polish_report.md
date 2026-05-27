# Results Polish Report

## Files Edited

- `paper_aicon2026/latex/sections/05_results.tex`
- `paper_aicon2026/literature_intake/results_revision_report.md`
- `paper_aicon2026/literature_intake/results_polish_report.md`

No ML/source code was modified. No experiments were rerun. No citations were added. `references.bib` was not edited.

## Internal-Log Wording Removed Or Kept

- Removed "report-grade" wording from the Results section.
- Removed "full GPU" emphasis from the scientific prose.
- Removed long run identifiers from the result tables.
- Kept only a short reproducibility sentence noting that archived run identifiers are retained in the project experiment records.
- Kept the leakage-aware and group-aware framing, including "reduce window-level leakage risk" and "unseen groups/signals under the current group definition."

## Tables Changed

- Simplified the reference-run table by removing the `Report-grade` and `Warnings` columns.
- Shortened the multi-seed table by removing the long `Run ID` column.
- Kept the aggregate multi-seed, normalization ablation, and clipping tables with the same reported values.

## Numeric Results

No numeric results were changed.

- Seed 42 reference run: holdout accuracy 87.61%, holdout macro-F1 87.67%, CV macro-F1 87.57%.
- Multi-seed aggregate: holdout macro-F1 87.96 +/- 1.06%, CV macro-F1 87.34 +/- 0.43%.
- Ablation values unchanged: 84.09%, 84.01%, 80.54%, 79.79%, and 77.96%.
- Clipping values unchanged: 1.46%, 13.11%, and 9.79%.

## Compile Result

Command run from `paper_aicon2026/latex/`:

```powershell
latexmk -pdf -interaction=nonstopmode -halt-on-error main.tex
```

Result: success. `main.pdf` compiles.

## Citation Warnings

No citation warnings were found in `main.log`.

## LaTeX Warnings

No `LaTeX Warning`, `Overfull`, or `Underfull` lines were found in `main.log` after the polish pass.
