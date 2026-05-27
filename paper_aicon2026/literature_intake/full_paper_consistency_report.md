# Full Paper Consistency Report

## Files Edited

- `paper_aicon2026/latex/sections/02_related_work.tex`
- `paper_aicon2026/latex/sections/03_methodology.tex`
- `paper_aicon2026/latex/sections/04_experiments.tex`
- `paper_aicon2026/latex/sections/05_results.tex`
- `paper_aicon2026/latex/sections/06_limitations.tex`
- `paper_aicon2026/literature_intake/full_paper_consistency_report.md`

Reviewed without edits:

- `paper_aicon2026/latex/main.tex`
- `paper_aicon2026/latex/sections/01_introduction.tex`
- `paper_aicon2026/latex/sections/07_conclusion.tex`

No ML/source code was modified. No experiments were rerun. No citations were added. `references.bib` was not edited.

## Terminology Fixes

- Changed "available group definition" to "current group definition" in Related Work.
- Changed "unseen groups or unseen signals under the current group definition" to "unseen groups/signals under the current group definition" in Experiments.
- Changed "reduce window-level data leakage" to "reduce window-level leakage risk" in Methodology.
- Replaced remaining internal run-quality wording:
  - "report-grade run" -> "complete experimental run";
  - removed manuscript emphasis on the `full_gpu` label and described GPU use as an archived implementation detail.
- Replaced "deployment readiness" / "deployment-oriented" wording with broader-use wording.

## Claim-Safety Fixes

- Removed the phrase "unseen physical fruits" from the manuscript.
- Replaced "resolved issue" in the clipping discussion because it was caught by the unsafe `solved` search.
- Kept all group-aware and leakage-aware claims bounded to the current dataset, current group definition, and current acquisition setting.
- Preserved the required wording "reduce window-level leakage risk" and "unseen groups/signals under the current group definition."

## Numeric Consistency Fixes

No numeric consistency fixes were needed, and no numeric results were changed.

Verified manuscript values include:

- `52,320` acoustic windows;
- `545` groups;
- `2048`-sample windows;
- Daubechies-2 (`db2`) DWT with 3 levels;
- `69` handcrafted features;
- 3 classes: `Xanh`, `Chin`, and `Vua chin`;
- holdout macro-F1 `87.96 +/- 1.06%`;
- CV macro-F1 `87.34 +/- 0.43%`;
- holdout accuracy `87.94 +/- 1.10%`;
- CV accuracy `87.35 +/- 0.43%`;
- clipping rates: `Xanh` 1.46%, `Chin` 13.11%, `Vua chin` 9.79%.

## TODOs Remaining

One TODO remains:

- `paper_aicon2026/latex/main.tex`: `TODO: Author names and affiliations`

Reason: real author and affiliation information has not yet been provided, so this placeholder should not be invented.

## Unsafe Terms Remaining

The required unsafe-term search found no unsafe scientific claims. The only match was the author/affiliation TODO noted above.

Search terms checked:

- `TODO`
- `eliminate leakage`
- `zero leakage`
- `guarantee independence`
- `unseen fruits`
- `production-ready`
- `deployment-ready`
- `field-ready`
- `solved`
- `cross-device generalization`
- `cross-session generalization`

## Compile Result

Command run from `paper_aicon2026/latex/`:

```powershell
latexmk -pdf -interaction=nonstopmode -halt-on-error main.tex
```

Result: success. `main.pdf` compiles.

## Citation Warnings

No citation warnings were found in `main.log`.

## LaTeX Warnings

No `LaTeX Warning`, `Overfull`, or `Underfull` lines were found in `main.log` after this consistency pass.
