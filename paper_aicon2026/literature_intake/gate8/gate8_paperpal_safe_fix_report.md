# Gate 8.1 Paperpal Safe Fix Report

## Files edited

- `paper_aicon2026/latex/main.tex`
- `paper_aicon2026/latex/sections/02_related_work.tex`

## Exact fixes applied

1. Replaced `across training and test partitions` with `across the training and test partitions`.
   - Applied in the abstract in `main.tex`.
   - Applied in the related-work leakage discussion in `sections/02_related_work.tex`, where the same exact phrase appeared.
2. Replaced `Evaluation uses a group-aware holdout split` with `The evaluation uses a group-aware holdout split`.
   - Applied in the abstract in `main.tex`.

## Scope control

No other Paperpal suggestions were applied.

Specifically, this fix did not:

- change `This paper` to `This study`
- change the abstract pipeline verbs to past tense
- rewrite the Random Forest / SVM-RBF / XGBoost comparison sentence
- replace `but they measure` with `however, they measure`
- add citations
- remove limitations
- change claims
- change numeric results
- change figures, tables, captions, or references
- change LaTeX layout

Numeric-token verification on the edited source diff found matching deleted and added numeric tokens:
`2048, 2, 87.96, 1.06, 87.34, 0.43, 2015, 2024`.

## Compile result

Command run from `paper_aicon2026/latex`:

```powershell
latexmk -pdf -interaction=nonstopmode -halt-on-error main.tex
```

Result: compile succeeded.

## Warnings status

- Undefined references: none found.
- Undefined citations: none found.
- BibTeX warnings: none (`warning$ -- 0` in `main.blg`).
- Actionable LaTeX warning diagnostics: none found.

## Page count

The compiled `main.pdf` remains 14 pages.

## PDF wording verification

Normalized text extracted from the compiled PDF confirms:

- `across the training and test partitions` appears.
- `The evaluation uses a group-aware holdout split` appears.
- `across training and test partitions` is absent.
- `Evaluation uses a group-aware holdout split` is absent as a standalone old sentence.

## Final verdict

Gate 8.1 Paperpal safe fixes applied.
