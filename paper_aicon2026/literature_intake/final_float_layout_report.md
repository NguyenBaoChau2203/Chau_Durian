# Final Float Layout Report

Date: 2026-05-27

## Files edited

- `paper_aicon2026/latex/main.tex`
- `paper_aicon2026/latex/sections/04_experiments.tex`
- `paper_aicon2026/latex/sections/05_results.tex`
- `paper_aicon2026/latex/sections/06_limitations.tex`
- `paper_aicon2026/literature_intake/final_float_layout_report.md`

## Float/table placement changes

- Added the LaTeX `float` package in `main.tex` so `[H]` placement can be used safely.
- Changed the Results tables in `sections/05_results.tex` from `[t]` to `[H]`:
  - reference run table
  - holdout confusion matrix table
  - model comparison table
  - multi-seed table
  - aggregate table
  - normalization ablation table
  - clipping table
- Added `\FloatBarrier` at the end of `sections/05_results.tex` to prevent Results floats from crossing into Section 6.
- Added `\FloatBarrier` at the end of `sections/06_limitations.tex` to prevent any later floats from drifting into the conclusion or references.
- Changed Experiment tables in `sections/04_experiments.tex` from `[t]` to `[!htbp]` for stronger local placement without pinning all Experiment floats.

## Placement confirmation

- All Results tables now appear before the Section 6 Limitations heading: yes. PDF text extraction shows Tables 4 through 10 before `6 Limitations`.
- The clipping table appears before References: yes. It appears in Section 5.4 Signal Quality and Clipping before Section 6.
- Numeric results changed: no.
- Scientific claims changed: no.
- New figures added: no.

## Compile result

Compile command run from `paper_aicon2026/latex`:

```powershell
latexmk -pdf -interaction=nonstopmode -halt-on-error main.tex
```

Result: success. `main.pdf` compiles to 13 pages.

## Warnings

- Citation warnings: none found in the final `main.log`; BibTeX reports `warning$ -- 0` in `main.blg`.
- LaTeX warnings: none found in the final `main.log` for `LaTeX Warning`, natbib warnings, undefined references, overfull boxes, or underfull boxes.
