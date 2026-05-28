# Gate 8.4 — Final External-Review Synthesis

**Date:** 2026-05-28  
**Manuscript:** Leakage-Aware Acoustic Signal Processing for Non-Destructive Durian Ripeness Classification Using Machine Learning  
**Compiled PDF:** `paper_aicon2026/latex/main.pdf` — 14 pages, 409 925 bytes  
**Gate 7 references:** `final_claim_scope_lock.md`, `metadata_unavailable_status.md`

---

## 1. Overall Gate 8 Verdict

**PASS — Ready to send to supervisor.**

All three external-review sub-gates (8.1 Paperpal, 8.2 Gemini, 8.3 Claude adversarial) are present, their accepted fixes have been applied to the LaTeX source, the manuscript compiles without errors or actionable warnings, and the final PDF remains 14 pages. No disallowed claims were introduced. The Gate 7 claim-scope lock is preserved.

---

## 2. Paperpal Review Summary (Gate 8.1)

**Source:** `paperpal_final_score_review.md`

Paperpal reported 13 suggestions (10 grammar, 1 readability, 2 vocabulary). After manual triage:

| # | Suggestion | Decision |
|---|---|---|
| 1 | "This paper" → "This study" | Can ignore |
| 2 | "across training and test partitions" → add article "the" | **Should fix** |
| 3 | Abstract pipeline verbs → past tense | Do not follow |
| 4 | "Evaluation uses…" → "The evaluation uses…" | **Should fix** |
| 5 | Rewrite RF/SVM-RBF/XGBoost sentence | Do not follow |
| 6 | "but they measure…" → "however, they measure…" | Do not follow |

**Two safe article-use fixes accepted; four suggestions rejected** (style preference, tense consistency, no scientific impact).

---

## 3. Gemini Review Summary and False-Positive Triage (Gate 8.2)

**Source:** `gemini_final_external_review.md`, `gemini_final_external_review_triage.md`

Two Gemini reviewer passes (Flash 3.5 scored 8.5/10; Pro 3.1 scored 9/10) returned a verdict of "minor edits only." Four must-fix / should-fix findings were reported:

| # | Finding | Triage decision | Reason |
|---|---|---|---|
| 1 | Introduction ± sign error | **False positive** | Compiled PDF correctly shows ± |
| 2 | Table 3 RF `n_estimators` omission | **False positive** | Compiled PDF correctly shows full parameter |
| 3 | Table 3 XGBoost punctuation | **False positive** | Compiled PDF correctly uses commas |
| 4 | Table 8 positional transposition | **False positive** | Compiled PDF columns are correctly aligned |

**All four Gemini must-fix/should-fix issues were triaged as false positives.** The discrepancies originated from Gemini reading LaTeX math-mode source syntax rather than the compiled output. One can-ignore item (derived sampling frequency) was confirmed as already handled.

**No manuscript edits were required from Gate 8.2.**

---

## 4. Claude Adversarial Review Summary (Gate 8.3)

**Source:** `claude_final_adversarial_review.md`, `gate8_claude_adversarial_fix_report.md`

Claude scored the manuscript 8/10 with a verdict of "minor edits only" and found no fatal scientific issues. The review verified arithmetic consistency across all tables and confirmed correct claim scoping.

**Three must-fix and two should-fix items were identified:**

### Must-fix items:
| ID | Issue | Status |
|---|---|---|
| MF-1 | Table 6 caption: add "± = fold-level std. dev." qualifier | Applied |
| MF-2 | Table 8 caption: add "± = seed-level std. dev." qualifier | Applied |
| MF-3 | Conclusion: replace "leakage-safe" → "leakage-aware" | Applied |

### Should-fix items:
| ID | Issue | Status |
|---|---|---|
| SF-1 | Section 5.3 heading: add "Auxiliary RF-Based" | Applied |
| SF-2 | Figure 3 caption: add "seed 42" | Applied |

---

## 5. Must-Fix Items Accepted and Applied

| Gate | ID | Fix | Applied in |
|---|---|---|---|
| 8.1 | PP-2 | Add article "the" before "training and test partitions" | `main.tex`, `02_related_work.tex` |
| 8.1 | PP-4 | Add article "The" before "evaluation uses…" | `main.tex` |
| 8.3 | MF-1 | Table 6 caption: fold-level ± qualifier | `05_results.tex` |
| 8.3 | MF-2 | Table 8 caption: seed-level ± qualifier | `05_results.tex` |
| 8.3 | MF-3 | "leakage-safe" → "leakage-aware" | `07_conclusion.tex` |

All must-fix items have been applied and verified in the compiled PDF.

---

## 6. Should-Fix Items Accepted and Applied

| Gate | ID | Fix | Applied in |
|---|---|---|---|
| 8.3 | SF-1 | Section 5.3 heading: "Auxiliary RF-Based Normalization Ablation" | `05_results.tex` |
| 8.3 | SF-2 | Figure 3 caption: add "(seed 42)" | `05_results.tex` |

Both should-fix items have been applied and verified in the compiled PDF.

---

## 7. Can-Ignore Items

| Gate | Item | Reason |
|---|---|---|
| 8.1 | "This paper" → "This study" | Acceptable academic wording; no impact |
| 8.2 / 8.3 | Derived 24,750 Hz sampling frequency caveat | Already disclosed as a limitation in Section 3.2 |
| 8.3 | Class-dependent clipping discussion | Appropriately conservative |
| 8.3 | "Non-trivial classification performance" phrasing | Used consistently and is not an overclaim |

---

## 8. Do-Not-Follow Items

| Gate | Suggestion | Reason for rejection |
|---|---|---|
| 8.1 | Abstract verbs → past tense | Present tense is consistent and acceptable for a pipeline description |
| 8.1 | Rewrite RF/SVM-RBF/XGBoost comparison sentence | Current sentence is clear and preserves model names |
| 8.1 | "but they measure…" → "however, they measure…" | Original contrast is grammatically correct and concise |
| 8.2 | All four Gemini must-fix edits | Triaged as false positives — compiled PDF already correct |
| 8.3 | Add cross-paper accuracy comparison | Methodology differences make numeric comparison unreliable |
| 8.3 | Claim verified fruit-level generalization | Prohibited by claim-scope lock |
| 8.3 | Remove leakage limitation discussion | Core methodological contribution |
| 8.3 | Pool fold and seed variance into single ± | Would misrepresent uncertainty structure |
| 8.3 | Strengthen ablation conclusion to XGBoost | Ablation is RF-based and explicitly not comparable |

---

## 9. Claim-Scope Safety Check

**PASS.**

The Gate 7 `final_claim_scope_lock.md` was verified against the current LaTeX source. Specific checks performed:

| Check | Result |
|---|---|
| "leakage-safe" in LaTeX source | ✗ Absent (removed in Gate 8.3) |
| "leakage-free" in LaTeX source | ✗ Absent |
| "zero leakage" in LaTeX source | ✗ Absent |
| "state of the art" / "state-of-the-art" in LaTeX source | ✗ Absent |
| Verified fruit-level generalization claim | ✗ Not present |
| Cross-device / cross-session / deployment readiness claim | ✗ Not present |
| Causal feature importance claim | ✗ Not present |

The manuscript consistently uses "leakage-aware," "reduce window-level leakage risk," and "non-trivial classification performance" — all within the allowed claim scope.

---

## 10. Metadata-Unavailable Safety Check

**PASS.**

The Gate 7 `metadata_unavailable_status.md` was cross-referenced. The manuscript does not invent, infer, or assert as fact any of the following unavailable metadata:

- Recording device / microphone / sensor
- Confirmed sampling frequency (stated as derived/unverified)
- Verified 8-second acquisition duration
- Tapping protocol / tool / force / position
- Number of physical durian fruits
- Physical fruit identifiers
- Cultivar / variety
- Collection date / location / session
- Environmental / acquisition conditions

Conservative wording is retained throughout.

---

## 11. Final Recommendation

### ✅ Ready to send to supervisor.

**Basis for this determination:**

1. **Gate 8.1 (Paperpal)** — PASS. Two safe article-use fixes applied; scope control confirmed.
2. **Gate 8.2 (Gemini)** — PASS. All reported issues triaged as false positives against the compiled PDF; no edits required.
3. **Gate 8.3 (Claude adversarial)** — PASS. Three must-fix and two should-fix items accepted and applied; no fatal scientific errors found.
4. **Compiled PDF** — 14 pages, compiles without errors or actionable warnings.
5. **Claim-scope lock** — Preserved. No disallowed claims introduced.
6. **Metadata-unavailable status** — Preserved. No unavailable metadata invented.
7. **Numeric consistency** — All table values cross-checked and confirmed by the Claude adversarial review.

No remaining must-fix or should-fix items are outstanding. The manuscript is ready for supervisor review.
