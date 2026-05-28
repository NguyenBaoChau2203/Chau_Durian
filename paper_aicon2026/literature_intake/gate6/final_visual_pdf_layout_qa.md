# Gate 6: Final Visual PDF & Layout QA

**Manuscript:** Leakage-Aware Acoustic Signal Processing for Non-Destructive Durian Ripeness Classification Using Machine Learning  
**File:** `paper_aicon2026/latex/main.pdf`  
**Date:** 2026-05-28  
**Reviewer:** Antigravity (automated visual QA)  
**Method:** Page-by-page visual inspection of 200 dpi renders + LaTeX log analysis + cross-reference audit

---

## 1. Verdict

### ✅ PASS

The manuscript is visually clean and submission-ready. No must-fix issues were found. Zero overfull/underfull box warnings in the LaTeX log, zero undefined references, zero multiply-defined labels. All 14 pages, 3 figures, 10 tables, 1 equation, and 15 references render correctly with professional layout quality.

---

## 2. Page-by-Page Visual QA

| Page | Main content | Visual status | Issue if any | Action |
|------|-------------|---------------|-------------|--------|
| 1 | Title, author, abstract, keywords, §1 Introduction begins | ✅ Clean | None | — |
| 2 | §1 Introduction cont'd (contributions list), §2 Related Work, §2.1 | ✅ Clean | Minor bottom white space (~3 lines) from section break | Can ignore |
| 3 | §2.2, §2.3, §2.4, §2.5 | ✅ Clean | None — dense, well-filled | — |
| 4 | §2.5 cont'd, §2.6, §3 Methodology, §3.1 + Figure 1 (pipeline) | ✅ Clean | None — Figure 1 well-placed after intro text | — |
| 5 | §3.1 cont'd (steps 5–7), §3.2, §3.3 begins | ✅ Clean | None — well-filled | — |
| 6 | §3.3 cont'd + Figure 2 (DWT diagram), §3.4, §3.5 begins | ✅ Clean | None — Figure 2 well-positioned | — |
| 7 | §3.5 cont'd, §3.6, §4 Experiments, §4.1 + Table 1 | ✅ Clean | Minor bottom white space (~2 lines) after Table 1 | Can ignore |
| 8 | Table 2, §4.2 + Table 3, §4.3 + Eq. (1) | ✅ Clean | Minor bottom white space (~3 lines) | Can ignore |
| 9 | §4.4, §5 Results, §5.1 + Table 4 + Table 5 + Figure 3 | ✅ Clean | Dense but well-organized; all elements fit naturally | — |
| 10 | Table 6, §5.2 + Table 7 + Table 8, §5.3 begins | ✅ Clean | None — very well-packed | — |
| 11 | Table 9, §5.3 cont'd, §5.4 + Table 10, §5.5 | ✅ Clean | None | — |
| 12 | §5.5 cont'd, §6 Limitations, §7 Conclusion | ✅ Clean | None — well-filled | — |
| 13 | §7 Conclusion cont'd, References [1]–[9] | ✅ Clean | None | — |
| 14 | References [10]–[15] | ✅ Acceptable | Bottom ~40% blank (6 references on final page) | Can ignore |

### Page-level summary
- **No excessive blank space** — minor bottom gaps on pp. 2, 7, 8 are normal LaTeX `\flushbottom` behavior
- **No ugly float placement** — all figures/tables are well-placed
- **No figure interrupting a sentence** — all floats follow their text references
- **No caption separated from its figure/table** — all captions adjacent
- **No table split awkwardly** — all tables fit on single pages
- **No orphan/widow lines** — none observed
- **No single-reference final page** — page 14 has 6 references
- **No visual overflow** — zero overfull box warnings
- **No unreadably small text** — all text at readable size

---

## 3. Figure QA

| Figure | Page | Status | Issue if any | Action |
|--------|------|--------|-------------|--------|
| Figure 1 (pipeline diagram) | 4 | ✅ Clean | TikZ-rendered, readable, properly sized (~textwidth), all box labels legible, arrows clear, caption adjacent, referenced in §3.1 body text | — |
| Figure 2 (DWT feature construction) | 6 | ✅ Clean | TikZ-rendered, readable, labels not crowded, arrows/boxes visually clear, coefficient bands and statistics list well-organized, caption adjacent, referenced in §3.3 body text | — |
| Figure 3 (confusion matrix heatmap) | 9 | ✅ Clean | High-resolution PNG, not distorted, blue colorbar readable and correctly scaled (0–3000), axis labels ("True class" / "Predicted class") clear, class names (Xanh/Chin/Vua chin) readable, cell values bolded and legible, caption adjacent, placed on page 9 directly after Table 5 — natural flow | — |

### Figure-specific notes
- **Figure 3 source image** (`confusion_matrix_holdout_seed42.png`): Verified high resolution with crisp labels and professional color scheme
- All three figures are referenced in body text via `\ref{}` before they appear
- No figure is orphaned or placed on a page without context

---

## 4. Table QA

| Table | Page | Status | Issue if any | Action |
|-------|------|--------|-------------|--------|
| Table 1 (dataset summary) | 7 | ✅ Clean | `booktabs` rules, properly centered, values aligned, caption above | — |
| Table 2 (class distribution) | 8 | ✅ Clean | 3-column layout clear, comma-separated numbers readable | — |
| Table 3 (hyperparameters) | 8 | ✅ Clean | Two-column layout, `ttfamily` parameters readable, no overflow | — |
| Table 4 (reference run) | 9 | ✅ Clean | Compact single-row table, clearly labeled | — |
| Table 5 (confusion matrix) | 9 | ✅ Clean | 3×3 matrix with `ttfamily` class names, values aligned | — |
| Table 6 (CV model comparison) | 10 | ✅ Clean | ±std notation clear, properly aligned | — |
| Table 7 (multi-seed results) | 10 | ✅ Clean | 5 rows × 4 columns, well-proportioned | — |
| Table 8 (aggregate stats) | 10 | ✅ Clean | Mean±std, min, max columns clear | — |
| Table 9 (normalization ablation) | 11 | ✅ Clean | Two-column layout, decimal alignment acceptable | — |
| Table 10 (clipping analysis) | 11 | ✅ Clean | Compact 3-row table, % values clear | — |

### Table-level summary
- All 10 tables use `booktabs` styling (professional `\toprule`, `\midrule`, `\bottomrule`)
- No table overflows margins
- All captions are directly above their respective tables
- No table is split across pages
- All numeric values are visually clear with consistent formatting
- All tables are referenced in body text before they appear

---

## 5. Results Section Layout (§5.1–§5.5)

| Section | Pages | Flow status | Notes |
|---------|-------|-------------|-------|
| §5.1 Reference Experimental Run | 9 | ✅ Natural | Text → Table 4 → Table 5 → "visualized in Figure 3" → Figure 3 — seamless flow |
| §5.2 Multi-Seed Robustness | 10 | ✅ Natural | Table 6 (top) → text → Table 7 → text → Table 8 — clean progression |
| §5.3 Normalization Ablation | 10–11 | ✅ Natural | Begins p.10 bottom, Table 9 on p.11 top — natural page break |
| §5.4 Signal Quality and Clipping | 11 | ✅ Natural | Text → Table 10 — no disruption |
| §5.5 Interpretation | 11–12 | ✅ Natural | Flows across page boundary naturally |

- **No figure/table disrupts a sentence** — all floats are placed at natural pause points
- **Section transitions are clean** — no awkward breaks between subsections

---

## 6. References QA

| Location | Status | Issue if any | Action |
|----------|--------|-------------|--------|
| Page 13: References [1]–[9] | ✅ Clean | All entries properly formatted with authors, title, journal/venue, year, ISSN, DOI | — |
| Page 14: References [10]–[15] | ✅ Clean | All entries properly formatted; DOI wrapping acceptable | — |
| DOI formatting | ✅ Acceptable | DOIs render as `doi: 10.xxxx/...` — standard natbib/plainnat format | — |
| Author formatting | ✅ Clean | Full author lists, no truncation issues | — |
| Title formatting | ✅ Clean | Sentence case preserved where appropriate, book/journal titles italicized | — |
| ISBN formatting | ✅ Clean | Multi-ISBN entries (refs [10], [13]) render correctly | — |
| Special characters | ✅ Clean | Diacritics (ğ in ref [5], ö in ref [7], é in ref [1]) render correctly | — |
| Final page fill | ✅ Acceptable | Page 14 has 6 references (~55% fill) — normal for a 15-reference paper | — |

### Reference-level summary
- All 15 references render correctly ([1]–[15])
- No visually corrupted reference entries
- No single-reference final page
- DOI line wrapping is acceptable throughout
- `plainnat` bibliography style produces clean, professional output

---

## 7. Must-Fix Issues

**None.**

---

## 8. Should-Fix Issues

**None.**

---

## 9. Can-Ignore Issues

| # | Location | Description | Rationale |
|---|----------|-------------|-----------|
| 1 | Page 2 bottom | ~3 lines of white space before page number | Normal LaTeX `\flushbottom` vertical justification at section break. Standard behavior, not a visual defect. |
| 2 | Page 7 bottom | ~2 lines of white space after Table 1 | Table placement leaves minor gap. Acceptable. |
| 3 | Page 8 bottom | ~3 lines of white space after §4.3 text | Natural paragraph/section endpoint. Acceptable. |
| 4 | Page 14 bottom | ~40% blank below reference [15] | Final page of references — unavoidable and completely normal for any paper. |

All four are cosmetic non-issues that are standard for any LaTeX document and would not affect review or acceptance.

---

## 10. LaTeX Compilation Health

| Check | Result |
|-------|--------|
| Overfull hbox warnings | **0** |
| Underfull hbox warnings | **0** |
| Overfull vbox warnings | **0** |
| Underfull vbox warnings | **0** |
| Undefined references | **0** |
| Multiply-defined labels | **0** |
| Missing citations | **0** |
| Rerun needed | **No** |
| Total pages | **14** |
| Total figures | **3** (Figures 1–3) |
| Total tables | **10** (Tables 1–10) |
| Total equations | **1** (Equation 1) |
| Total references | **15** ([1]–[15]) |
| PDF file size | **409 KB** |

---

## 11. Final Recommendation

### ✅ The manuscript PASSES Gate 6 visual/layout QA with no required changes.

The PDF is visually clean, professionally typeset, and submission-ready:

- All 14 pages have acceptable layout with no visual defects
- All 3 figures are readable, properly sized, captioned, and referenced
- All 10 tables are clean, within margins, and properly captioned
- Equation (1) renders correctly with proper numbering
- All 15 references are properly formatted with correct DOI/ISSN rendering
- The LaTeX compilation is entirely warning-free
- No content overflow, no orphan/widow issues, no awkward float placement

**The manuscript can proceed to Gate 7 (supervisor metadata confirmation / final submission package).**
