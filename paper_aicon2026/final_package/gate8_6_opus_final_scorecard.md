# Gate 8.6 — Final Opus Scorecard

**Date:** 2026-05-28  
**Reviewer model:** Claude Opus 4.6 (Thinking)  
**Manuscript:** Leakage-Aware Acoustic Signal Processing for Non-Destructive Durian Ripeness Classification Using Machine Learning  
**Compiled PDF:** `paper_aicon2026/latex/main.pdf` — 14 pages  
**Prior gate status:** Gates 8.1–8.5 all PASS  
**Constraint references:** `gate7/final_claim_scope_lock.md`, `gate7/metadata_unavailable_status.md`

---

## 1. Overall Score

**9.0 / 10**

The manuscript is methodologically careful, scientifically honest, and consistently scoped. All fixes from Gates 8.1–8.5 have been applied and verified. No fatal scientific issues remain. No disallowed claims are present. The paper is ready to send to the supervisor.

---

## 2. Verdict

**✅ Ready to send to supervisor.**

---

## 3. Score Table

| # | Dimension | Score (1–10) | Assessment |
|---|---|:---:|---|
| 1 | **Scientific claim safety** | 9.5 | All claims are within the allowed scope. "Non-trivial classification performance," "unseen groups/signals under the current group definition," "reduced window-level leakage risk," and "best among compared models under the current protocol" are used consistently. No overclaims detected. The terms "leakage-free," "leakage-safe," "zero leakage," "state-of-the-art," "causal feature importance," "fruit-level generalization," and "deployment readiness" are absent or used only in explicit negation/limitation contexts. |
| 2 | **Leakage-aware evaluation clarity** | 9.5 | The paper clearly explains why windowed acoustic data requires group-aware splitting (Section 3.2), describes the group-aware holdout and StratifiedGroupKFold protocol (Section 3.5), and specifies that StandardScaler and SMOTE are fold-local (Section 3.5). The abstract now defines ± as standard deviation across random states (Gate 8.5 fix). The distinction between "reduced leakage risk" and "zero leakage" is maintained throughout. |
| 3 | **Methodology reproducibility** | 9.0 | All hyperparameters are listed in Table 3. Five random states are documented. scikit-learn version 1.8.0 is now stated (Gate 8.5 fix). Equation (1) is generalized to C classes with C=3 annotation (Gate 8.5 fix). Window size (2048), DWT wavelet (db2), DWT level (3), feature count (69), feature whitelist concept, and SMOTE/StandardScaler placement are all specified. Minor residual: `max_features` default for RF is not stated explicitly, but the scikit-learn version pins the default. |
| 4 | **Result consistency** | 9.0 | Table 8 aggregate values (holdout macro-F1 87.96 ± 1.06%, CV macro-F1 87.34 ± 0.43%) are consistent with the five individual runs in Table 7. Table 8 CV accuracy min/max (86.66, 87.79) coinciding with CV macro-F1 min/max was verified from source run artifacts in Gate 8.5 — the values are genuine, not duplicated. Reference run values in Table 4 match Table 7 seed 42. Confusion matrix row totals (3456, 3456, 3552) match Table 2 holdout class counts. |
| 5 | **Table/figure/caption clarity** | 9.0 | Table 6 caption specifies "± = fold-level std. dev." (Gate 8.3 fix). Table 8 caption specifies "± = seed-level std. dev." (Gate 8.3 fix). Figure 3 caption includes "seed 42" (Gate 8.3 fix). Section 5.3 heading reads "Auxiliary RF-Based Normalization Ablation" (Gate 8.3 fix). Figure 1 caption now includes arrow-direction statement (Gate 8.5 fix). Table 9 caption simplified to avoid double "ablation" (Gate 8.5 fix). Section 5.3 opening sentence clarifies RF-based scope (Gate 8.5 fix). |
| 6 | **Citation/reference readiness** | 9.0 | 15 references in `references.bib` all with DOIs. No undefined references or undefined citations in the LaTeX compile log. BibTeX reports 0 warnings. All cited works are used to support specific claims: leakage literature (Hammerla 2015, Brookshire 2024), SMOTE methodology (Chawla 2002, Santos 2018, Demircioglu 2024), fruit acoustics (Chen 2018, Chen 2021), durian acoustics (Phoophuangpairoj 2013, 2014, Nguyen 2025, Orkweha 2025), and non-destructive sensing surveys (Li 2018, Liu 2025, Ditcharoen 2023, Timkhum 2012). No citation supports a claim beyond its actual contribution. |
| 7 | **Language and academic tone** | 8.5 | The manuscript reads as careful, conservative academic prose. Gate 8.1 (Paperpal) reported only minor article-use issues, which were fixed. The tone is appropriately cautious throughout. "Non-trivial" appears 3+ times, which is intentionally consistent rather than stylistically varied — acceptable for a submission where the hedge is part of the scientific contribution. |
| 8 | **Limitations honesty** | 9.5 | Section 6 (Limitations) is thorough: unverified physical fruit identifiers, missing acquisition metadata, no cross-device/cross-session/cross-location/field robustness, amplitude-sensitivity from normalization ablation, and class-dependent clipping are all disclosed. The limitations are not buried — they have their own section and are also referenced in the Abstract, Introduction, Experiments, Results interpretation, and Conclusion. |
| 9 | **Metadata-unavailable safety** | 10.0 | All 12 metadata items from `metadata_unavailable_status.md` are correctly handled. No unavailable metadata (recording device, confirmed sampling frequency, verified 8-second duration, tapping protocol, physical fruit count, fruit identifiers, cultivar, collection date/location/session, environmental conditions) are invented or asserted as fact. The derived sampling frequency is explicitly flagged as unverified. |
| 10 | **Supervisor-readiness** | 9.0 | The manuscript is a complete, self-contained 14-page paper with abstract, 7 sections, 10 tables, 3 figures, and 12 references. All prior gate fixes are applied. The claim scope is conservative and defensible. The supervisor can read and evaluate this paper without encountering false claims, missing disclosures, or unresolved review items. |
| 11 | **Submission-readiness** | 8.5 | The manuscript is structurally ready for venue submission. Minor venue-specific formatting (style file, page limits, author formatting) will depend on the target venue template. The scientific content, claim scope, and methodological disclosure are submission-grade. |

---

## 4. Remaining Risks

| Risk | Severity | Mitigation status |
|---|---|---|
| Table 8 CV accuracy and CV macro-F1 sharing identical min/max | Low | Verified from source artifacts in Gate 8.5. Values are genuine. No footnote was added, but the evidence is documented in the fix report. A reviewer might still flag this coincidence. |
| RF `max_features` default not explicitly stated | Very low | scikit-learn version 1.8.0 is now documented, which pins the default. Acceptable for reproducibility. |
| "Non-trivial" repetition across Abstract, Results, Conclusion | Very low | Intentional consistency for claim safety. A venue reviewer might note the repetition but this is a style preference, not a scientific risk. |
| Sampling frequency caveat placement (mid-paragraph in Section 3.2) | Low | Content is correct and present. A reviewer could miss it. Gate 8.5 intentionally declined to restructure the paragraph. |

---

## 5. Must-Fix Issues

**None.**

All must-fix items from Gates 8.1–8.5 have been applied and verified. No new must-fix issues were identified in this final review.

---

## 6. Should-Fix Issues

**None outstanding.**

All should-fix items from Gates 8.1–8.5 have been applied. The two intentionally deferred items from Gate 8.5 (moving the hardware-acceleration sentence and repositioning the sampling-frequency caveat) were correctly classified as structural reorganizations outside the safe-fix scope and do not affect scientific correctness.

---

## 7. Can-Ignore Issues

| Item | Reason |
|---|---|
| "Non-trivial" used 3+ times | Consistent bounded claim language; variation is style preference |
| "Taken together" opener in Section 2.6 | Standard academic phrasing; no scientific impact |
| Feature name capitalization (Entropy, Mean, etc.) | Internally consistent; venue style guide may differ |
| Table 8 coincident min/max without footnote | Verified correct; fix report documents the evidence |

---

## 8. Do-Not-Follow Suggestions

| Suggestion | Why it must not be followed |
|---|---|
| Add fruit-level accuracy or generalization claims | Physical fruit identifiers are unavailable; would be fabrication |
| Add cross-device, cross-session, or field experiments | Outside scope of current dataset; no data to support |
| Remove leakage/limitation language | Core methodological contribution; removing it would weaken the paper |
| Claim zero leakage or leakage-free evaluation | Scientifically unsupportable; manuscript correctly uses "reduced risk" |
| Claim state-of-the-art superiority | Comparison is limited to evaluated models under current protocol |
| Claim causal feature importance | Feature importance is model-specific and descriptive only |
| Strengthen ablation conclusion to apply to XGBoost | Ablation is RF-based and explicitly not comparable |
| Add cross-paper numeric accuracy comparison | Methodology differences make comparison unreliable |
| Invent or assert unavailable acquisition metadata | Prohibited by Gate 7 metadata-unavailable status |
| Change Table 8 CV accuracy values | Verified correct from source run artifacts |

---

## 9. Final Recommendation

**The manuscript is ready to send to the supervisor.**

The paper has passed through a rigorous multi-gate review process:

1. **Gate 8.1 (Paperpal)** — PASS. Two article-use fixes applied.
2. **Gate 8.2 (Gemini)** — PASS. All four reported issues triaged as false positives.
3. **Gate 8.3 (Claude adversarial)** — PASS. Three must-fix and two should-fix items applied.
4. **Gate 8.4 (Synthesis)** — PASS. All fixes verified, claim scope confirmed.
5. **Gate 8.5 (AI research feedback)** — PASS. Table 8 verified from source artifacts, notation/caption improvements applied.
6. **Gate 8.6 (This scorecard)** — PASS. Final comprehensive review confirms no remaining issues.

The claim scope is conservative, honest, and within the Gate 7 lock. The metadata-unavailable constraints are fully respected. The limitations section is thorough and transparent. All numeric results are internally consistent and verified from source artifacts.

---

## 10. Manuscript Edit Requirement

**No manuscript edit is required before sending to supervisor.**

All accepted fixes from Gates 8.1–8.5 have already been applied to the LaTeX source and compiled into the PDF. No new issues of any severity were identified that would require a manuscript change. The paper is ready in its current form.
