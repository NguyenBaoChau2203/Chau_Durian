# Gate 4: Final BibTeX and Citation Integrity Audit

## 1. Verdict

**PASS after minor fixes.**

The manuscript has no fatal citation issue: LaTeX/BibTeX compilation is clean, all cited keys exist in `references.bib`, every bibliography entry is cited, and the current 15-reference bibliography aligns with the Zotero-checked export on all substantive identifiers and publication metadata. The only minor findings are capitalization/bracing parity issues in two titles and one journal-name style difference.

The manuscript can proceed to Gate 5 after deciding whether to apply the minor BibTeX parity fixes listed below.

## 2. LaTeX Citation Status

- **Compile result:** `latexmk -pdf -interaction=nonstopmode -halt-on-error main.tex` completed with exit code 0. `latexmk` reported that `main.pdf` was up to date and all targets were current.
- **Undefined citations:** None found in `main.log`.
- **Undefined references:** None found in `main.log`.
- **Citation warnings:** None found. No `natbib` citation warnings were present.
- **BibTeX warnings:** None. `main.blg` reports `You've used 15 entries` and `warning$ -- 0`.
- **Every `\cite` key exists in `references.bib`:** Yes. The `.tex` sources cite 15 unique keys, and all 15 are present in `references.bib`.
- **Unused references:** None. `references.bib` contains 15 entries and all 15 are cited.
- **Zotero key parity:** `references.bib` and `references_zotero_checked.bib` contain the same 15 citation keys. No missing or extra keys were found.

## 3. Reference-by-Reference Audit Table

| Ref # | Short name | Status | Issue if any | Required action |
|---:|---|---|---|---|
| 1 | EEG data leakage paper | OK | Core metadata matches Zotero. | None. |
| 2 | SMOTE paper | OK | Core metadata matches Zotero. | None. |
| 3 | Watermelon wavelet acoustic impulse response paper | OK | Core metadata matches Zotero. | None. |
| 4 | Pineapple acoustic screening wavelet kernel paper | OK | Core metadata matches Zotero. | None. |
| 5 | Oversampling before cross-validation bias paper | OK | Core metadata matches Zotero. | None. |
| 6 | NIR durian maturity classification paper | **Should fix** | Title capitalization protection differs: `near-Infrared` in `references.bib` vs `near-{{Infrared}}` in Zotero. | Safe fix: align the title bracing with Zotero. No key change. |
| 7 | Pairwise similarity biases cross-validation paper | **Should fix** | Title capitalization protection differs: `Pairwise` is unbraced in `references.bib` but protected as `{{Pairwise}}` in Zotero. | Safe fix: align the title bracing with Zotero. No key change. |
| 8 | Fruit ripeness non-destructive review | OK | Core metadata matches Zotero. | None. |
| 9 | Non-destructive fruit quality review, Foods 2025 | **Can ignore** | Journal differs: `Foods` in `references.bib` vs `Foods (Basel, Switzerland)` in Zotero. | Keep `Foods` unless strict Zotero parity is required; it is a cleaner journal label for the manuscript bibliography. |
| 10 | Machine Learning-Based Acoustic System for Maturity Classification of Durian Fruit Before Harvesting | OK | Core metadata matches Zotero. | None. |
| 11 | RFAConv-KAN durian knocking sounds paper | OK | Core metadata matches Zotero. | None. |
| 12 | Computerized unripe and ripe durian striking sound recognition | OK | Core metadata matches Zotero. | None. |
| 13 | Durian ripeness striking sound recognition using N-gram Models | OK | Core metadata matches Zotero. | None. |
| 14 | Cross-validation for imbalanced datasets paper | OK | Core metadata matches Zotero. | None. |
| 15 | Visible spectroscopy of durian spine paper | OK | Core metadata matches Zotero. | None. |

## 4. Zotero Comparison Summary

| Ref # | `references.bib` vs Zotero | Action |
|---:|---|---|
| 1 | Same authors, title, year, journal, volume, article number, DOI, and ISSN. Only local Zotero file path differs. | No action. |
| 2 | Same authors, title, year, journal, volume, pages, DOI, and ISSN. Abstract whitespace/local file path differs only. | No action. |
| 3 | Same authors, title, year, journal, volume, pages, DOI, and ISSN. | No action. |
| 4 | Same authors, title, year, journal, volume/issue, article number, DOI, and ISSNs. | No action. |
| 5 | Same author, title, year, journal, volume/issue, article number, DOI, and ISSN. Abstract whitespace/local file path differs only. | No action. |
| 6 | Same authors, year, journal, volume, pages, DOI, and ISSN. Title differs only in capitalization protection for `Infrared`. | Should fix for Zotero parity. |
| 7 | Same authors, year, book title, pages, publisher, address, DOI, and ISBN. Title differs only in capitalization protection for `Pairwise`. | Should fix for Zotero parity. |
| 8 | Same authors, title, year, journal, volume/issue, article number, DOI, and ISSN. | No action. |
| 9 | Same authors, title, year, volume/issue, article number, DOI, and ISSN. Journal is `Foods` vs `Foods (Basel, Switzerland)`. | Can ignore; optional style decision. |
| 10 | Same authors, title, book title, editors, year, volume, pages, publisher, address, DOI, and ISBNs. | No action. |
| 11 | Same authors, title, year, journal, volume, article number, DOI, and ISSN. | No action. |
| 12 | Same author, title, year, journal, volume, pages, DOI, and ISSN. Zotero lacks the nonessential copyright field present in `references.bib`. | No action. |
| 13 | Same author, title, book title, editors, year, volume, pages, publisher, address, DOI, and ISBNs. | No action. |
| 14 | Same authors, title, year, journal, volume/issue, pages, DOI, and ISSNs. Zotero lacks the nonessential copyright field present in `references.bib`. | No action. |
| 15 | Same authors, title, year, journal, volume/issue, pages, DOI, and ISSN. Nonessential copyright/langid field difference only. | No action. |

## 5. Claim-Support Audit

| Claim area | Supporting citations | Status |
|---|---|---|
| Non-destructive fruit ripeness assessment | Li et al. 2018; Liu et al. 2025 | Supported. |
| Durian optical/NIR maturity work | Timkhum and Terdwongworakul 2012; Ditcharoen et al. 2023 | Supported. |
| Acoustic tapping / striking sound work | Phoophuangpairoj 2013; Phoophuangpairoj 2014; Nguyen et al. 2025; Orkweha et al. 2025 | Supported. |
| Wavelet-based acoustic feature extraction | Chen et al. 2018; Chen et al. 2021 | Supported for application-level acoustic fruit analysis. |
| Data leakage in windowed/segmented datasets | Brookshire et al. 2024; Hammerla and Ploetz 2015 | Supported by analogous segmented/windowed EEG and activity-recognition evidence. |
| Group-aware or leakage-aware evaluation motivation | Brookshire et al. 2024; Hammerla and Ploetz 2015 | Supported. |
| SMOTE and fold-local oversampling | Chawla et al. 2002; Santos et al. 2018; Demircioglu 2024 | Supported. |
| Oversampling-before-cross-validation bias | Demircioglu 2024; Santos et al. 2018 | Supported. |

No major claim area appears unsupported by the current citation set. No new citation is needed for Gate 4.

## 6. Must-Fix Issues

None.

There are no undefined citations, undefined references, missing BibTeX keys, unused bibliography entries, BibTeX warnings, or unsupported major claim areas.

## 7. Should-Fix Issues

1. **Ref #6 title capitalization/bracing parity.**  
   `references.bib` uses `near-Infrared`; Zotero uses `near-{{Infrared}}`. This is a safe metadata cleanup if exact Zotero parity is desired.

2. **Ref #7 title capitalization/bracing parity.**  
   `references.bib` leaves `Pairwise` unbraced; Zotero protects it as `{{Pairwise}}`. This is a safe metadata cleanup if exact Zotero parity is desired.

These fixes should be made in place only; do not replace `references.bib` wholesale and do not change citation keys.

## 8. Can-Ignore Issues

1. **Ref #9 journal-name variant.**  
   `references.bib` uses `Foods`, while Zotero uses `Foods (Basel, Switzerland)`. Keeping `Foods` is acceptable and likely preferable for a clean manuscript bibliography unless strict Zotero export parity is required.

2. **Non-core Zotero export differences.**  
   Local `file` paths, copyright fields, `langid`, and abstract whitespace differ in a few entries. These do not affect citation integrity, rendered bibliography correctness, or manuscript claims.

3. **Rendered title case under `plainnat`.**  
   Some titles are sentence-cased by the bibliography style. This is normal for `plainnat` and is not a citation-integrity failure.

## 9. Final Recommendation

The manuscript can proceed to Gate 5. There are no fatal or must-fix citation issues. If one more cleanup pass is allowed before Gate 5, apply the two safe capitalization-bracing fixes for Refs #6 and #7 only; otherwise the current bibliography is acceptable for citation integrity.
