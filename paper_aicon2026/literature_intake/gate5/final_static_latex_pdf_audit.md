# Gate 5 Final Static LaTeX and PDF Audit

Audit date: 2026-05-28  
Manuscript root: `paper_aicon2026/latex`  
Compiled artifact: `paper_aicon2026/latex/main.pdf`

## 1. Verdict

PASS after minor fixes.

The manuscript compiles cleanly, the final PDF has the expected 14 pages, the expected figure/table/equation/reference numbering is present, and the key numeric results remain unchanged. The only substantive audit finding is that Figure 1 is present and numbered but does not appear to be explicitly referenced in the body text. This is a minor cross-reference/readability issue, not a compile or layout failure.

## 2. Compile Status

Command run:

```powershell
cd paper_aicon2026/latex
latexmk -C
latexmk -pdf -interaction=nonstopmode -halt-on-error main.tex
```

Exit status:

- `latexmk -C`: 0
- `latexmk -pdf -interaction=nonstopmode -halt-on-error main.tex`: 0

Page count:

- `main.pdf`: 14 pages

Log and build findings:

| Check | Status |
|---|---|
| LaTeX errors | 0 |
| Final LaTeX warnings in `main.log` | 0 |
| Citation warnings in final `main.log` | 0 |
| Undefined citations in final `main.log` / `main.aux` | 0 |
| Undefined references in final `main.log` / PDF text | 0 |
| Multiply defined labels | 0 |
| BibTeX warnings in `main.blg` | 0 |
| natbib warnings in final `main.log` | 0 |
| Package warnings affecting output | 0 |
| Overfull hbox warnings | 0 |
| Underfull hbox warnings | 0 |
| Missing figure/file warnings | 0 |

Note: the latexmk stdout showed expected first-pass undefined citation/reference warnings after `latexmk -C`; BibTeX and subsequent pdflatex runs resolved them. The final `main.log` is clean.

## 3. PDF Structure Status

| Item | Status |
|---|---|
| Title/author block | Present on page 1 |
| Abstract | Present on page 1 |
| Keywords | Present on page 1 |
| Section numbering | Present and sequential: Sections 1-7 |
| Figures 1-3 | Present and numbered as expected |
| Tables 1-10 | Present and numbered as expected |
| Equation (1) | Present in Section 4.3 |
| References [1]-[15] | Present and numbered as expected |
| `??` placeholders | None found in extracted PDF text |
| `[?]` citation placeholders | None found in extracted PDF text |

Figure/table/equation/reference details:

- Figure 1: page 4, pipeline diagram, caption adjacent.
- Figure 2: page 6, feature-construction diagram, caption adjacent.
- Figure 3: page 9, holdout confusion matrix, caption adjacent.
- Tables 1-10: present on pages 7-11.
- Equation (1): macro-F1 equation on page 8.
- References [1]-[15]: pages 13-14.

Cross-reference findings:

- Figure 1 is labeled and rendered correctly, but no explicit `Figure~\ref{fig:pipeline}` body reference was found. The surrounding text says "The processing flow is:" immediately before the figure, so the location is understandable, but the explicit reference is absent.
- Figure 2 is explicitly referenced in Section 3.3.
- Figure 3 is explicitly referenced in Section 5.1.
- Tables 4, 6, 7, 8, 9, and 10 are explicitly referenced in the Results text.
- Tables 1-3 are placed immediately after their introducing text but are not explicitly referenced with `Table~\ref{...}`. This is acceptable for readability, though explicit references would be more formal if required by the venue checklist.
- Equation (1) is introduced immediately before the displayed equation and is placed correctly; no later explicit equation reference appears to be needed.

## 4. Visual/Layout Findings

| Page/Location | Finding | Severity | Recommended action |
|---|---|---|---|
| Page 1 | Title, author block, abstract, keywords, and start of Introduction are cleanly laid out. | None | No action. |
| Page 4 / Figure 1 | Pipeline diagram is readable and caption is adjacent. Figure is not explicitly referenced in body text. | Minor | Add a minimal explicit body reference if the final checklist requires every figure to be referenced. |
| Page 6 / Figure 2 | Feature-construction diagram is readable, not distorted, and caption is adjacent. | None | No action. |
| Page 7 / Table 1 | Dataset summary table is compact and readable. | None | No action. |
| Page 8 / Tables 2-3 and Equation (1) | Tables and equation are readable. No awkward split. | None | No action. |
| Page 9 / Section 5.1 | Tables 4-5 and Figure 3 are all readable. Figure 3 is small but legible and not distorted. | None | No action. |
| Page 10 / Section 5.2 | Tables 6-8 are readable; no awkward table split. | None | No action. |
| Page 11 / Tables 9-10 | Captions remain close to tables; both tables are readable. | None | No action. |
| Pages 13-14 / References | References split normally across two pages; final page contains references [10]-[15], not a single short leftover reference. | None | No action. |

No huge blank pages, no figure interrupting a sentence, no separated captions, and no table split awkwardly were observed.

## 5. Dangerous Wording Audit

Search scope: `main.tex` and `sections/*.tex`.

| Phrase | Location | Safe or risky | Action |
|---|---|---|---|
| `physical fruit-level generalization` | `sections/04_experiments.tex:43` | Safe. Used as a limitation/disclaimer: the manuscript says the holdout should not be described as confirmed physical fruit-level generalization. | No action. |
| `causal evidence` | `sections/05_results.tex:127` | Safe. Used as a negative/disclaimer: the ablation should not be interpreted as causal evidence. | No action. |
| `fruit-level generalization` | `sections/05_results.tex:156` | Safe. Used as a negative/disclaimer: not confirmed fruit-level generalization. | No action. |
| `physical fruit-level generalization` | `sections/06_limitations.tex:4` | Safe. Used as a limitation: not confirmed physical fruit-level generalization. | No action. |
| `cross-session robustness` | `sections/07_conclusion.tex:8` | Safe. Used as future-work evaluation target, not as a current claim. | No action. |

No risky claim usage was found for the requested dangerous or overclaiming phrases.

## 6. Numeric Immutability Check

All requested key values were found unchanged in the LaTeX source and/or extracted PDF text:

| Number/check | Status |
|---|---|
| 52,320 windows | Unchanged |
| 545 groups | Unchanged |
| 41,856 training windows | Unchanged |
| 436 training groups | Unchanged |
| 10,464 holdout windows | Unchanged |
| 109 holdout groups | Unchanged |
| 69 features | Unchanged |
| 87.61 holdout accuracy | Unchanged |
| 87.67 holdout macro-F1 | Unchanged |
| 87.57 CV macro-F1 | Unchanged |
| Aggregate holdout macro-F1 87.96 +/- 1.06 | Unchanged |
| Aggregate CV macro-F1 87.34 +/- 0.43 | Unchanged |
| Table 5 row 1: 3052, 355, 49 | Unchanged |
| Table 5 row 2: 407, 2986, 63 | Unchanged |
| Table 5 row 3: 150, 272, 3130 | Unchanged |
| Table 9 values: 84.09, 84.02, 80.56, 79.81, 77.99 | Unchanged |
| Table 10 values: 1.46, 13.11, 9.79 | Unchanged |

No manuscript edits were made during this static audit pass, so the compile/regeneration step did not alter scientific claims or numeric results.

## 7. Must-Fix Issues

None.

## 8. Should-Fix Issues

1. Add an explicit in-text reference to Figure 1 if the final submission checklist expects every figure to be referenced in body text. The figure is currently introduced by "The processing flow is:" and then displayed, but no `Figure~\ref{fig:pipeline}` reference was found.

## 9. Can-Ignore Issues

1. Tables 1-3 are not explicitly cross-referenced with `Table~\ref{...}`, but each is placed directly after its introducing text and reads naturally in context.
2. First-pass undefined citation/reference messages appeared in latexmk stdout after the clean build, but these were normal clean-build transients and were resolved by BibTeX plus subsequent pdflatex runs.
3. Figure 3 is compact on page 9, but it remains readable and not distorted.

## 10. Final Recommendation

The manuscript can proceed to Gate 6 final visual PDF QA after the minor Figure 1 body-reference issue is either accepted as-is or addressed with a minimal cross-reference sentence. Compile status, numbering, citations, references, layout, dangerous wording, and numeric immutability all pass the Gate 5 audit.
