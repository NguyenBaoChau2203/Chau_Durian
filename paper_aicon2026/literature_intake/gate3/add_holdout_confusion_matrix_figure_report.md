# Add Holdout Confusion Matrix Figure — Report

**Date:** 2026-05-28  
**Task:** Add one new figure (holdout confusion matrix heatmap) to the AICON 2026 manuscript.

---

## 1. Confusion Matrix Source

**Source:** Loaded from artifact file — values verified against manuscript Table 5.

**Artifact path:**
```
experiments/run_history/full_gpu/20260520T234658_full_2903bab_web-full_gpu/confusion_matrix_holdout.csv
```

The CSV contained:

| True \ Predicted | Xanh | Chin | Vua chin |
|-----------------|------|------|----------|
| **Xanh**        | 3052 |  355 |       49 |
| **Chin**        |  407 | 2986 |       63 |
| **Vua chin**    |  150 |  272 |     3130 |

These values **exactly match** the manuscript Table 5 (`tab:holdout-confusion-matrix`). No values were generated from scratch.

---

## 2. Output Image

**Path:**
```
paper_aicon2026/latex/figures/confusion_matrix_holdout_seed42.png
```

**Generation script:**
```
paper_aicon2026/latex/figures/gen_confusion_heatmap.py
```

**Settings used:**
- `dpi=300`, `bbox_inches="tight"`, white background
- Blue (`Blues`) colormap
- Figure size: 4.2 × 3.4 inches (compact, conference-appropriate)
- Cell values displayed in bold; white text on dark cells, black text on light cells
- Axis labels: "Predicted class" (x), "True class" (y)
- Title: "Holdout confusion matrix"
- Class labels: Xanh, Chin, Vua chin

---

## 3. LaTeX Files Edited

**File:** `paper_aicon2026/latex/sections/05_results.tex`

**Changes made:**
1. Added one cross-reference sentence after Table 5 (holdout confusion matrix table):
   > "The same holdout confusion matrix is visualized in Figure~\ref{fig:holdout_confusion_matrix}."
2. Added a `\begin{figure}[htbp]` block with:
   - `\includegraphics[width=0.62\linewidth]{figures/confusion_matrix_holdout_seed42.png}`
   - Caption: "Holdout confusion matrix for the reference run using XGBoost + SMOTE under the group-aware holdout split."
   - Label: `fig:holdout_confusion_matrix`

**Placement:** Between Table 5 (`tab:holdout-confusion-matrix`) and Table 6 (`tab:model-comparison`) in Section 5.1.

**No other files were modified.** Table 5 was preserved in full.

---

## 4. Compile Result

| Check | Result |
|-------|--------|
| LaTeX errors (`!` lines) | **0** |
| Compilation status | **SUCCESS** |
| Output | `main.pdf` generated |
| Page count | **14 pages** (unchanged from pre-edit) |
| Overfull/underfull boxes | **0** |
| Undefined references | **None** |
| Citation warnings | **None** |
| Existing Figure 1 & Figure 2 | **Unchanged** |
| Tables 1–10 numeric values | **Unchanged** |

---

## 5. Verification Checklist

- [x] PDF compiles successfully with no errors
- [x] No undefined references
- [x] No citation warnings  
- [x] No overfull/underfull boxes introduced
- [x] Page count remains at 14 (acceptable, no layout degradation)
- [x] Figure is readable at 300 dpi
- [x] Table 5 numbers and figure values match exactly
- [x] Existing Figure 1 and Figure 2 are unchanged
- [x] Tables 1–10 numeric values are unchanged
- [x] Table 5 (`tab:holdout-confusion-matrix`) was **not removed**

---

## 6. Final Recommendation

**KEEP the figure.**

The figure compiled cleanly, did not increase the page count, introduced zero layout warnings, and provides genuine visual value for the reader alongside Table 5. The values in the figure exactly match the manuscript table. No scientific content was altered.
