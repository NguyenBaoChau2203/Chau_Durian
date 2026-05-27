# Submission Readiness Report

## Files Edited

- `paper_aicon2026/latex/main.tex`
- `paper_aicon2026/literature_intake/submission_readiness_report.md`

Reviewed without edits:

- `paper_aicon2026/latex/sections/01_introduction.tex`
- `paper_aicon2026/latex/sections/02_related_work.tex`
- `paper_aicon2026/latex/sections/03_methodology.tex`
- `paper_aicon2026/latex/sections/04_experiments.tex`
- `paper_aicon2026/latex/sections/05_results.tex`
- `paper_aicon2026/latex/sections/06_limitations.tex`
- `paper_aicon2026/latex/sections/07_conclusion.tex`

No ML/source code was modified. No experiments were rerun. No citations were added. `references.bib` was not edited.

## Author And Affiliation Changes

Replaced the remaining author placeholder in `main.tex` with:

- Nguyen Bao Chau
- Institute of Digital Technology
- Thu Dau Mot University
- Ho Chi Minh City, Vietnam
- `2424802010046@student.tdmu.edu.vn`

## Supervisor / Co-Author Status

Dr. Hoang Manh Ha was not added as a co-author because the instruction did not explicitly confirm co-authorship. No acknowledgement was added because the current simple article template does not include a dedicated acknowledgements section.

Manual confirmation needed before submission:

- confirm whether Dr. Hoang Manh Ha should be listed as a co-author, acknowledged as supervisor, or omitted from the manuscript metadata;
- confirm the exact affiliation formatting required by AICON 2026.

## Title, Abstract, And Keywords

- Title status: publication-style and scope-safe.
- Abstract status: compact conference-style abstract, includes problem, leakage risk, method, models, aggregate results, and scope limitation.
- Keywords status: 7 keywords, aligned with the paper topic and scope.

## Section Order

Section order is correct:

1. Introduction
2. Related Work
3. Methodology
4. Experiments
5. Results
6. Limitations
7. Conclusion

## Terminology Checks

Confirmed manuscript uses the intended terminology:

- leakage-aware;
- group-aware;
- unseen groups/signals under the current group definition;
- fold-local StandardScaler and SMOTE;
- DWT-supported handcrafted acoustic features.

## TODOs Remaining

No `TODO` terms remain in `main.tex` or `sections/*.tex`.

## Unsafe Terms Remaining

Search terms checked:

- `TODO`
- `undefined`
- `Citation`
- `eliminate leakage`
- `zero leakage`
- `unseen fruits`
- `production-ready`
- `deployment-ready`
- `field-ready`
- `solved`

No matches were found in `main.tex` or `sections/*.tex` after the front-matter pass.

## Numeric Results

No numeric results were changed.

Key checked results remain:

- holdout macro-F1 `87.96 +/- 1.06%`;
- CV macro-F1 `87.34 +/- 0.43%`;
- holdout accuracy `87.94 +/- 1.10%`;
- CV accuracy `87.35 +/- 0.43%`;
- clipping rates: `Xanh` 1.46%, `Chin` 13.11%, `Vua chin` 9.79%.

## Compile Result

Command run from `paper_aicon2026/latex/`:

```powershell
latexmk -pdf -interaction=nonstopmode -halt-on-error main.tex
```

Result: success. `main.pdf` compiles.

## Citation Warnings

No citation warnings were found in `main.log`.

## LaTeX Warnings

No `LaTeX Warning`, `Overfull`, or `Underfull` lines were found in `main.log`.

## Suggested Final Manual Checks

- Confirm AICON 2026 template requirements, page limit, font size, margins, and bibliography style.
- Confirm final author order, supervisor/co-author status, and exact affiliation wording.
- Confirm whether Vietnamese class labels should remain ASCII transliterations or use official Vietnamese labels in the final venue template.
- Review final PDF visually for table placement and page breaks.
- Confirm all citations in `references.bib` are intended Zotero imports and not unresolved temporary records.
