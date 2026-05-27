# Code-to-Paper Consistency Audit — Fix Report

**Fix date:** 2026-05-28  
**Trigger:** Final code-to-paper consistency audit (minor issue: Table 10 wording underspecified)  
**Verdict after fix:** Gate 1 pass after wording clarification

---

## 1. Files Edited

| File | Change type |
|---|---|
| [05_results.tex](file:///d:/NguyenBaoChau_DurianSoundAI/paper_aicon2026/latex/sections/05_results.tex) | 3 wording changes in §5.4 |
| [06_limitations.tex](file:///d:/NguyenBaoChau_DurianSoundAI/paper_aicon2026/latex/sections/06_limitations.tex) | 1 wording change in §6 |

Files **not** changed (as required):

- `main.tex`, `01_introduction.tex`, `02_related_work.tex`, `03_methodology.tex`, `04_experiments.tex`, `07_conclusion.tex`
- All figures (Figure 1 pipeline, Figure 2 DWT feature construction)
- Tables 1–9 (numerics and wording untouched)
- Abstract and References

---

## 2. Exact Wording Changes

### Change 1 — §5.4 lead sentence (`05_results.tex` line 122)

**Before:**
```
Signal clipping was not uniformly distributed across classes. As shown in
Table~\ref{tab:clipping-analysis}, the observed clipping rate was much lower
for \ClassXanh{} than for \ClassChin{} and \ClassVuaChin{}.
```

**After:**
```
Signal clipping was not uniformly distributed across classes. As shown in
Table~\ref{tab:clipping-analysis}, the observed high-clipping window rate,
defined as the percentage of windows with \texttt{clip\_ratio} greater than
5\%, was much lower for \ClassXanh{} than for \ClassChin{} and \ClassVuaChin{}.
```

---

### Change 2 — Table 10 caption (`05_results.tex` line 126)

**Before:**
```latex
\caption{Observed clipping rate by class.}
```

**After:**
```latex
\caption{Observed high-clipping window rate by class, where high clipping
denotes windows with \texttt{clip\_ratio} greater than 5\%.}
```

---

### Change 3 — Table 10 column header (`05_results.tex` line 130)

**Before:**
```
Class & Clipping rate (\%) \\
```

**After:**
```
Class & High-clipping windows (\%) \\
```

---

### Change 4 — §6 Limitations clipping sentence (`06_limitations.tex` line 12)

**Before:**
```
Clipping was class-dependent in the current data, with observed rates of
1.46\% for \ClassXanh{}, 13.11\% for \ClassChin{}, and 9.79\% for \ClassVuaChin{}.
This pattern should be treated as evidence that recording-level quality control,
clipping checks, and cross-session validation are necessary future work, rather
than as an already controlled source of variation.
```

**After:**
```
High-clipping window rates were class-dependent in the current data, with
observed rates of 1.46\% for \ClassXanh{}, 13.11\% for \ClassChin{}, and
9.79\% for \ClassVuaChin{}, using the \texttt{clip\_ratio} greater than 5\%
window-level threshold. This pattern should be treated as evidence that
recording-level quality control, clipping checks, and cross-session validation
are necessary future work, rather than as an already controlled source of
variation.
```

---

## 3. Compile Result

Command:
```
latexmk -pdf -interaction=nonstopmode -halt-on-error main.tex
```

Result: **Success** — PDF written: `main.pdf` (14 pages, 355,556 bytes)

```
Output written on main.pdf (14 pages, 355556 bytes).
Transcript written on main.log.
Latexmk: All targets (main.pdf) are up-to-date
```

---

## 4. Page Count

| Before fix | After fix | Change |
|---:|---:|---|
| 14 pages | 14 pages | No change |

---

## 5. Warnings Status

Log scan command: `Select-String -Path main.log -Pattern "Warning|Overfull|Underfull|undefined|Error"`

Result: **No real warnings.** The only match was the `infwarerr` package description line (a standard LaTeX package identifier, not a warning). Specifically:

- ✅ No LaTeX warnings
- ✅ No citation warnings
- ✅ No undefined references or citations
- ✅ No overfull/underfull hbox warnings
- ✅ Table 10 renders cleanly (14-page layout preserved)

---

## 6. Numeric Values Confirmed Unchanged

Table 10 data rows were not touched:

| Class | Value (%) | Status |
|---|---:|---|
| Xanh | 1.46 | Unchanged ✅ |
| Chin | 13.11 | Unchanged ✅ |
| Vua chin | 9.79 | Unchanged ✅ |

These values continue to match `high_clip_window_ratio` × 100 from
`experiments/v4_signal_quality_ablation/clipping_by_label.csv`:
- Xanh: 252 / 17,280 = **1.458…% → 1.46%** ✅
- Chin: 2,266 / 17,280 = **13.113…% → 13.11%** ✅
- Vua: 1,739 / 17,760 = **9.791…% → 9.79%** ✅

All other Tables (1–9), figures, abstract, and conclusion numerics were not modified and remain consistent with the repository artifacts as verified in the base audit.

---

## 7. Final Verdict

**Gate 1 pass after wording clarification.**

The manuscript now correctly specifies that Table 10 reports the high-clipping window rate (percentage of windows with `clip_ratio > 5%`) rather than an undifferentiated "clipping rate". The clarification is consistent in both §5.4 (Signal Quality and Clipping) and §6 (Limitations). No numeric values were changed. The PDF compiles cleanly to 14 pages with no warnings.
