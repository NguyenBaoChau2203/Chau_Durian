# PDF Review Cleanup Report

## Files Edited Or Verified

- `paper_aicon2026/latex/main.tex`
- `paper_aicon2026/latex/sections/04_experiments.tex`
- `paper_aicon2026/latex/sections/05_results.tex`
- `paper_aicon2026/literature_intake/pdf_review_cleanup_report.md`

No ML/source code was modified. No experiments were rerun. No citations were added. `references.bib` was not edited.

## Applied Cleanup

- Verified `\usepackage{placeins}` is present in `main.tex`.
- Verified `\FloatBarrier` appears immediately before `\section{Results}` in `05_results.tex`.
- Verified Table 3 no longer has a `CV acc.` column.
- Verified the approximate Table 3 value `$\sim$87.57` is removed.
- Rephrased one ordinary word, `similar`, to `comparable` in the ablation paragraph so the requested broad `sim` search does not create a false positive.
- Verified manuscript-facing internal-log wording has been removed:
  - `archived identifier`;
  - `execution configuration`;
  - `warnings that invalidate`.

## Exact Search Output After Editing

Command:

```powershell
Select-String -Path paper_aicon2026\latex\main.tex -Pattern "placeins"
```

Output:

```text
paper_aicon2026\latex\main.tex:11:\usepackage{placeins}
```

Command:

```powershell
Select-String -Path paper_aicon2026\latex\sections\05_results.tex -Pattern "FloatBarrier|CV acc|sim|archived identifier|execution configuration"
```

Output:

```text
paper_aicon2026\latex\sections\05_results.tex:1:\FloatBarrier
paper_aicon2026\latex\sections\05_results.tex:57:        CV accuracy & $87.35 \pm 0.43$ & 86.66 & 87.79 \\
```

Note: the remaining `CV acc` match is the required Table 4 aggregate `CV accuracy` row, not the removed Table 3 `CV acc.` column.

Command:

```powershell
Select-String -Path paper_aicon2026\latex\sections\04_experiments.tex -Pattern "warnings that invalidate"
```

Output:

```text
<no output>
```

Supplemental precise check:

```powershell
Select-String -Path paper_aicon2026\latex\sections\05_results.tex -SimpleMatch -Pattern 'CV acc.','$\sim$87.57','archived identifier','execution configuration'
```

Output:

```text
<no output>
```

## Table 3 CV Accuracy Column

The Table 3 `CV acc.` column was removed. Table 3 now contains:

- Seed;
- Best model;
- Holdout accuracy;
- Holdout macro-F1;
- CV macro-F1.

## Approximate Value

The approximate value `$\sim$87.57` was removed from Table 3.

## Numeric Results

No confirmed numeric results were changed. The only numerical cleanup was removing the approximate CV accuracy column from Table 3.

Table 4 aggregate metrics remain unchanged:

- holdout accuracy `87.94 +/- 1.10%`;
- holdout macro-F1 `87.96 +/- 1.06%`;
- CV accuracy `87.35 +/- 0.43%`;
- CV macro-F1 `87.34 +/- 0.43%`.

## Compile Result

Command run from `paper_aicon2026/latex/`:

```powershell
latexmk -pdf -interaction=nonstopmode -halt-on-error main.tex
```

Result: success. `main.pdf` compiles.

## Citation Warnings

No citation warnings were found in `main.log`.

## LaTeX Warnings

No `LaTeX Warning`, `Overfull`, or `Underfull` lines were found in `main.log` after this cleanup pass.
