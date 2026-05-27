# Final Adversarial ML/Leakage Red-Team Fix Report

Manuscript: `paper_aicon2026/latex/main.tex`  
Compiled PDF: `paper_aicon2026/latex/main.pdf`  
Date: 2026-05-28

## Files edited

- `paper_aicon2026/latex/main.tex`
- `paper_aicon2026/latex/sections/03_methodology.tex`
- `paper_aicon2026/latex/sections/05_results.tex`
- `paper_aicon2026/latex/sections/06_limitations.tex`
- `paper_aicon2026/latex/sections/07_conclusion.tex`

No edits were made to:

- `paper_aicon2026/latex/sections/01_introduction.tex`
- references/BibTeX files
- figures
- numeric tables

## Exact wording changes made

### Abstract

Replaced:

`These results indicate promising feasibility on the current dataset`

with:

`These results indicate that the proposed pipeline achieves non-trivial classification performance on the current dataset under the current group-aware protocol`

The surrounding scope limitation about unseen groups/signals rather than verified physical fruit-level or field generalization was preserved.

### Section 3.2 sampling frequency

Replaced the sampling-frequency sentence with safer wording:

`The implied sampling frequency is approximately 24,750 Hz (derived as 198,000 samples divided by 8 s), though this derivation depends on an 8-second acquisition duration reported in the available dataset description, which could not be independently verified from the preserved repository metadata.`

The manuscript still treats 24.75 kHz as implied/derived, not independently verified.

### Section 3.2 window dependency

Added:

`Windows derived from the same signal source are therefore not independent observations, even though they provide separate fixed-length inputs for feature extraction.`

### Section 3.2 group_id limitation

Added:

`This operational grouping prevents windows from the same signal column from crossing evaluation partitions, but it does not by itself verify separation at the physical-fruit level; this limitation is discussed further in the Limitations section.`

### Section 5.2 multi-seed wording

Replaced the stability-oriented phrase with:

`The range across seeds reflects sensitivity to group assignment under the current protocol rather than confirming stability across broader conditions.`

The numeric range `86.71% to 89.39%` was preserved.

### Section 5.3 normalization ablation

Added:

`This ablation is retained as an auxiliary exploratory diagnostic because it was run under a lighter RF-based configuration, and it is not intended as a direct ablation of the final XGBoost + SMOTE model.`

Replaced the interpretation sentence with:

`The ablation is consistent with amplitude- and energy-related features contributing under this RF-based configuration, and it motivates stronger acquisition controls in future work; it should not be interpreted as causal evidence about the main XGBoost model's feature reliance.`

### Section 5.4 clipping wording

Replaced:

`This pattern should be treated as signal-quality evidence and a limitation, not as an already controlled source of variation.`

with:

`This class-dependent high-clipping pattern should be treated as an uncontrolled acquisition confound and a limitation, not as a controlled or interpretable source of variation.`

### Section 5.5 final interpretation cleanup

Replaced:

`Overall, the results indicate promising feasibility for non-destructive durian ripeness classification under the current dataset, current group definition, and current acquisition setting.`

with:

`Overall, the results indicate that the proposed pipeline achieves non-trivial classification performance for non-destructive durian ripeness classification under the current dataset, current group definition, and current acquisition setting.`

Replaced:

`The consistent selection of XGBoost with SMOTE across five complete experimental runs suggests that boosted tree models are effective for the current handcrafted acoustic feature representation.`

with:

`The consistent selection of XGBoost with SMOTE across five complete experimental runs suggests that boosted-tree models performed best among the compared model families for the current handcrafted acoustic feature representation.`

### Section 6 clipping wording

Adjusted the final limitation sentence to avoid implying a controlled or interpretable source of variation:

`This pattern should be treated as evidence that recording-level quality control, clipping checks, and cross-session validation are necessary future work, rather than as a controlled or interpretable source of variation.`

### Conclusion

Replaced:

`These results indicate promising feasibility on the current dataset`

with:

`These results indicate that the proposed pipeline achieves non-trivial classification performance on the current dataset under the current group-aware protocol`

The existing limitation about unseen groups/signals rather than physical fruit-level, cross-device, cross-session, or field generalization was preserved.

## Gate 1 Table 10 wording

Gate 1 Table 10 wording was already present before this Gate 2 pass:

- Caption already stated: `Observed high-clipping window rate by class, where high clipping denotes windows with \texttt{clip\_ratio} greater than 5\%.`
- Column header already stated: `High-clipping windows (\%)`
- Section 6 already referred to `High-clipping window rates`

No numeric Table 10 values were changed.

## Compile result

Command run from `paper_aicon2026/latex`:

```powershell
latexmk -pdf -interaction=nonstopmode -halt-on-error main.tex
```

Result: success, exit code 0.

Output PDF:

- `paper_aicon2026/latex/main.pdf`
- PDF size: 356,293 bytes
- Page count: 14 pages

## Warnings status

Log scan checked for:

- `Warning`
- `Citation`
- `undefined`
- `Undefined`
- `Overfull`
- `Underfull`
- `Rerun`

Status:

- No LaTeX warnings.
- No citation warnings.
- No undefined references.
- No undefined citations.
- No overfull boxes.
- No underfull boxes.
- No rerun-required warning.

The only log matches were package/info lines such as `infwarerr` package metadata and `rerunfilecheck Info: File main.out has not changed`, not actual warnings.

## Figure/table verification

- Figure 1 and Figure 2 LaTeX source blocks were not edited.
- PDF text extraction shows Figure 1 and Figure 2 captions and in-figure labels still present and readable.
- Tables 1-10 numeric values were unchanged.

Numeric-result preservation spot checks confirmed unchanged values for:

- Reference run: 87.61, 87.67, 87.57
- Confusion matrix rows: `3,052 / 355 / 49`, `407 / 2,986 / 63`, `150 / 272 / 3,130`
- Model comparison: 83.64, 83.57, 79.00, 79.15, 87.59, 87.57
- Multi-seed range and aggregate values: 86.71 to 89.39, 87.96 +/- 1.06, 87.34 +/- 0.43
- Normalization ablation: 84.09, 84.02, 80.56, 79.81, 77.99
- High-clipping window rates: 1.46, 13.11, 9.79

## Claim-scope check

No new overclaiming language was introduced. The edits weaken or clarify claims by:

- replacing broad "promising feasibility" wording in the abstract/conclusion with "non-trivial classification performance" under the current protocol;
- clarifying that windows from the same signal source are not independent observations;
- clarifying that signal-column grouping does not verify physical-fruit separation;
- reframing multi-seed variation as sensitivity to group assignment rather than broad stability;
- reframing the RF-based normalization ablation as auxiliary and non-causal with respect to the final XGBoost model;
- treating high-clipping differences as uncontrolled acquisition confounding.

## Final verdict

Gate 2 passes after this final wording cleanup.

The manuscript now incorporates the requested adversarial ML/leakage red-team wording changes, compiles cleanly, preserves all numeric results, and keeps the claim scope bounded to the current dataset and current group-aware protocol.
