# DWT Feature Figure Report

- Files edited:
  - `paper_aicon2026/latex/sections/03_methodology.tex`
  - `paper_aicon2026/literature_intake/dwt_feature_figure_report.md`
- TikZ figure added: yes.
- Figure location: Section 3.3, "DWT-Based Feature Engineering", after the feature-dimensionality sentence; appears as Figure 2 on PDF page 6.
- Page count: 14 pages.
- Compile result: success with `latexmk -pdf -interaction=nonstopmode -halt-on-error main.tex`.
- Warnings: none in the final `main.log` pass for LaTeX warnings, natbib/citation warnings, undefined references, overfull boxes, or underfull boxes.
- All 15 statistics match the manuscript: yes. The figure uses Entropy, Mean, Variance, StdDev, Max, Min, Median, Energy, RMS, PeakToPeak, ZCR, Skewness, Kurtosis, MAD, and IQR.
- Non-matching statistics removed: yes. No occurrences of Log energy, Mean absolute, 25th percentile, or 75th percentile were found in the LaTeX source checked after editing.
- Numeric results changed: no. No experimental result values were edited.
