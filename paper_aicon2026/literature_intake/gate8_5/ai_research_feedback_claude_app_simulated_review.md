\# Pre-Submission Review Report

\*\*Manuscript:\*\* Leakage-Aware Acoustic Signal Processing for Non-Destructive Durian Ripeness Classification Using Machine Learning

\*\*Reviewer role:\*\* Strict but fair ML/signal-processing conference reviewer

\*\*Review date:\*\* 2026-05-28



\---



\## 1. Overall Score



\*\*7 / 10\*\*



The paper is methodologically careful, the leakage-awareness framing is well-maintained, and claim scope is consistently bounded. Several internal consistency issues and one notation risk need correction before submission.



\---



\## 2. Verdict



\*\*Minor edits only\*\* — No fatal scientific issues. Fix the must-fix items below; the paper is then ready to send.



\---



\## 3. Must-Fix Issues



\### M1 — Table 8 internal inconsistency (CV accuracy ≠ CV macro-F1 rows)



\*\*Location:\*\* Table 8, rows "CV accuracy" and "CV macro-F1"



Table 8 reports:

\- CV accuracy: Mean 87.35 ± 0.43, Min 86.66, Max 87.79

\- CV macro-F1: Mean 87.34 ± 0.43, Min 86.66, Max 87.79



The min and max values for both rows are identical (86.66 and 87.79). Cross-checking against Table 7, the five CV macro-F1 values are 87.57, 87.39, 86.66, 87.79, 87.29 — these are consistent with the CV macro-F1 row. However, accuracy and macro-F1 are different quantities and would not be expected to share identical min/max values by coincidence. \*\*The CV accuracy row either (a) accidentally duplicates the macro-F1 row, or (b) is genuinely coincident.\*\* The paper must verify that the CV accuracy row in Table 8 reflects correct computed values and not a copy-paste error. If they are genuinely identical, a footnote acknowledging this coincidence is required to forestall reviewer suspicion.



\### M2 — Equation (1) denominator hard-codes 3 without generalization caveat



\*\*Location:\*\* Section 4.3, Equation (1)



$$F\_{1,\\text{macro}} = \\frac{1}{3} \\sum\_{c=1}^{3} F\_{1,c}$$



The summation upper limit and the denominator are both written as 3, consistent with this specific three-class task. This is technically correct but stylistically fragile: the summation index runs to 3 and the denominator is 3, which is redundant and could be misread as an error (should be $\\frac{1}{C}\\sum\_{c=1}^{C}$ in general form, then stated as $C=3$ here). \*\*Either generalize and annotate $C=3$, or add a parenthetical clarifying that the denominator matches the number of classes.\*\* As written, a reviewer may flag it as sloppy notation.



\### M3 — Abstract ± usage is inconsistent with Table 8 precision



\*\*Location:\*\* Abstract, lines reporting aggregate results



The abstract states: \*"achieving an aggregate holdout macro-F1 of 87.96 ± 1.06% and aggregate cross-validation macro-F1 of 87.34 ± 0.43%"\*



Table 8 confirms these numbers. However, the abstract does not clarify what ± denotes (standard deviation across five seeds). The body (Table 8 caption) correctly states \*"± denotes standard deviation across the five random states"\* but the abstract omits this. \*\*Add a brief parenthetical in the abstract, e.g., "(± std. dev. across five seeds)"\*\* to make the abstract self-contained and prevent a reviewer from inferring it is a confidence interval.



\---



\## 4. Should-Fix Issues



\### S1 — "Hardware acceleration is treated as an implementation detail" — ambiguous academic phrasing



\*\*Location:\*\* Section 4.2, last sentence of the hyperparameter table caption (Table 3)



The sentence \*"Hardware acceleration is treated as an implementation detail rather than a scientific condition; Random Forest, SVM, scaling, and resampling may still be CPU-based"\* is appropriate for reproducibility disclosure but reads awkwardly as a table caption continuation. \*\*Move this sentence to a separate Reproducibility paragraph in Section 4.4\*\* or into a footnote below Table 3. Table captions should describe what the table contains, not carry disclosures.



\### S2 — "derived sampling frequency" caveat is buried mid-paragraph



\*\*Location:\*\* Section 3.2, paragraph 2



The sampling frequency provenance caveat (\*"this value is reported as a derived sampling frequency for the present data representation"\*) is important for reproducibility and is handled correctly in content. However, it is embedded mid-paragraph alongside unrelated windowing details. \*\*Move it to a dedicated sentence or short parenthetical clearly flagged\*\*, e.g., as a footnote, so reviewers do not overlook it. The current placement risks the reviewer either missing it (and then raising it as an undisclosed assumption) or treating it as clutter.



\### S3 — Figure 1 pipeline diagram uses non-standard arrow-label style



\*\*Location:\*\* Figure 1 caption and diagram



The pipeline diagram uses bare noun phrases as node labels with implied directional flow. The caption says \*"Leakage-aware acoustic signal-processing and evaluation pipeline used in this study"\* but does not note that the arrow direction represents temporal/processing order. For a camera-ready figure, \*\*explicitly state in the caption that arrows represent processing order\*\*, e.g., \*"Arrows indicate processing order from left to right."\* This is a minor clarity issue but reviewers in signal-processing venues frequently flag ambiguous flow diagrams.



\### S4 — "Other defaults" in Table 3 is under-specified for Random Forest



\*\*Location:\*\* Table 3, Random Forest + SMOTE row



The hyperparameter entry reads \*"n\_estimators=500, class\_weight=balanced, random\_state=42, n\_jobs=-1; other defaults."\* For Random Forest, key defaults affecting reproducibility include `max\_features` (which changed default value between scikit-learn versions). \*\*State the scikit-learn version explicitly\*\* either in Table 3 or in a software/implementation footnote. "Other defaults" is insufficient for reproduction when defaults are version-dependent.



\### S5 — Section 5.3 result (84.09%) is described as "not directly comparable" but is still tabulated alongside other results without a visual separator



\*\*Location:\*\* Table 9 and surrounding text



The paper correctly states this ablation value is not comparable to the main holdout macro-F1. However, Table 9 appears in the Results section without a clear visual or structural separator from the main comparison results. A reviewer skimming the results section could misread 84.09% as a holdout figure. \*\*Add a bolded or italicized note directly beneath Table 9's title\*\*, such as \*"Note: values are pooled five-fold CV macro-F1 under an auxiliary RF-only configuration and are not comparable to XGBoost + SMOTE holdout results in Tables 4 and 7."\* The current note is in the body text but not in the table itself.



\---



\## 5. Can-Ignore Issues



\### C1 — "non-trivial" used repeatedly (appears 3+ times)



The phrase \*"non-trivial classification performance"\* is used in the Abstract, Section 5.5, and Section 7. It is accurate and appropriately modest, but the repetition is noticeable. Consider varying phrasing in one instance (e.g., \*"above-chance classification performance"\*). Not a reviewer-facing risk.



\### C2 — "Taken together" opener in Section 2.6



Standard filler phrase. Acceptable but slightly informal for a conference paper. Can be dropped.



\### C3 — Comma usage around restrictive clauses



Several sentences use commas around restrictive relative clauses, e.g., \*"The 15 DWT statistics computed for each coefficient band are Entropy, Mean, Variance..."\* This list read is clear; no issue. Minor house-style matter for the target venue's style guide.



\### C4 — Capitalization of feature names in body text



Feature names such as Entropy, Mean, Variance, StdDev, etc. are capitalized in Figure 2 and Section 3.3. This is consistent within the paper. Some venues prefer lowercase for generic statistical terms in prose. Check the target venue's style guide; no scientific impact.



\---



\## 6. Do-Not-Follow Suggestions (anticipated from reviewers — resist these)



These are suggestions a reviewer might make that the authors should \*\*not\*\* follow, given the paper's design constraints:



| Anticipated reviewer suggestion | Why to resist |

|---|---|

| "Report fruit-level accuracy" | Physical fruit identifiers are unavailable; claiming fruit-level results would be fabrication. Resist. |

| "Add cross-device or cross-session experiments" | Outside scope of current dataset; adding such claims without data would weaken, not strengthen, the paper. |

| "Remove the leakage/limitation language as too defensive" | The leakage language is a scientific contribution, not a weakness. It is what separates this paper from inflated prior work. |

| "Use a larger window size to reduce group ambiguity" | This is a new experiment suggestion and is not required to fix any current claim. |

| "Claim zero leakage" | Impossible; the paper correctly uses "reduced window-level leakage risk." Never upgrade this to "leakage-free." |

| "Replace SMOTE with a more recent oversampling method" | Out of scope; the method choice is documented and the comparison is fair across models. |



\---



\## 7. Table / Figure / Caption Risks



| Item | Risk | Severity |

|---|---|---|

| Table 8, CV accuracy row | Possibly duplicated from CV macro-F1 row; identical min/max values require verification | \*\*Must-fix\*\* |

| Table 9 | Not visually distinguished from main results; could mislead skimming reviewers | Should-fix |

| Figure 3 caption | Caption correctly identifies seed and model. No issue. | None |

| Figure 2 caption | Feature count arithmetic (5 + 60 + 4 = 69) is correct and stated explicitly. No issue. | None |

| Figure 1 | Arrow directionality not stated in caption | Should-fix |

| Table 6 caption | "± denotes standard deviation across the five cross-validation folds" — correct and sufficient. | None |

| Table 3 caption | "Other defaults" without scikit-learn version | Should-fix |



\---



\## 8. Claim-Scope Risks



All major claims in the paper are within the allowed scope. The following specific phrasings carry residual risk and are flagged:



\*\*Risk 8.1 — Abstract, sentence 6:\*\*

\*"These results indicate that the proposed pipeline achieves non-trivial classification performance on the current dataset under the current group-aware protocol"\*

→ \*\*Scope: acceptable.\*\* No action needed. This is the correctly bounded claim.



\*\*Risk 8.2 — Section 5.2, sentence 3:\*\*

\*"The range across seeds reflects sensitivity to group assignment under the current protocol rather than confirming stability across broader conditions."\*

→ \*\*Scope: acceptable and well-hedged.\*\* Retain as-is. A reviewer might push back, but this framing is scientifically correct.



\*\*Risk 8.3 — Section 7, sentence 5:\*\*

\*"...but they should be interpreted as performance on unseen groups/signals under the current group definition rather than confirmed physical fruit-level, cross-device, cross-session, or field generalization."\*

→ \*\*Scope: correct.\*\* This sentence appears in both the Abstract and the Conclusion. The repetition is intentional and appropriate; do not remove it under pressure.



\*\*Risk 8.4 — Section 3.2, group identifier description:\*\*

\*"This operational grouping prevents windows from the same signal column from crossing evaluation partitions, but it does not by itself verify separation at the physical-fruit level"\*

→ \*\*Scope: correct.\*\* This is a known limitation properly disclosed. No strengthening is needed.



\*\*One latent risk not fully addressed:\*\* Section 5.3's normalization ablation uses language like \*"amplitude- and energy-related information contributes to classification performance."\* This is a reasonable inference, but it is drawn from an auxiliary RF-100-tree experiment, not from the main XGBoost model. The paper does note this in the last sentence of Section 5.3, but the \*first\* sentence of 5.3 should also carry a hedge. \*\*Suggested minor addition:\*\* open Section 5.3 with \*"The following auxiliary experiment uses a lighter RF-based configuration and should not be interpreted as an ablation of the main XGBoost + SMOTE model."\* Currently this clarification appears only at the end of the section.



\---



\## 9. Metadata / Provenance Risks



| Issue | Assessment |

|---|---|

| Sampling frequency derived from 8-second acquisition duration | Correctly disclosed as derived; the caveat is present. Risk is low if reviewers read carefully. Move caveat to a more prominent position (see S2). |

| group\_id may not correspond to physical fruit identity | Disclosed in Sections 3.2, 4.1, 6, and 7. Consistent and complete. No risk. |

| Recording device, tapping protocol not preserved | Acknowledged in Section 6. Correct. No fabrication risk. |

| Class-dependent clipping rates | Reported in Table 10 and discussed as uncontrolled confound. Correctly framed. No risk. |

| SMOTE random\_state=42 fixed across all seeds | This means SMOTE synthetic samples are deterministic for each seed. This is consistent with the paper's design but a reviewer may flag that varying the SMOTE seed independently was not done. The current protocol is defensible; the paper need only confirm this matches what was implemented. |



\---



\## 10. Sentence-Level Edits (Only Truly Necessary)



Only edits required for correctness or unambiguous meaning are listed here.



\---



\*\*Edit E1\*\* — Abstract, ± clarification (Must-fix M3)



> \*\*Current:\*\* \*"...achieving an aggregate holdout macro-F1 of 87.96 ± 1.06% and aggregate cross-validation macro-F1 of 87.34 ± 0.43% across five runs."\*



> \*\*Suggested:\*\* \*"...achieving an aggregate holdout macro-F1 of 87.96 ± 1.06% and aggregate cross-validation macro-F1 of 87.34 ± 0.43% across five runs (± standard deviation across seeds)."\*



\---



\*\*Edit E2\*\* — Equation (1) notation clarification (Must-fix M2)



> \*\*Current:\*\* $F\_{1,\\text{macro}} = \\frac{1}{3}\\sum\_{c=1}^{3} F\_{1,c}$



> \*\*Suggested:\*\* Replace with $F\_{1,\\text{macro}} = \\frac{1}{C}\\sum\_{c=1}^{C} F\_{1,c}$ and add the inline annotation \*"where $C = 3$ for the three-class task in this study."\* This is a notational improvement, not a change of meaning.



\---



\*\*Edit E3\*\* — Section 5.3, opening sentence (Claim-scope risk 8.4 extension)



> \*\*Current:\*\* \*"Table 9 summarizes an auxiliary signal-normalization ablation."\*



> \*\*Suggested:\*\* \*"Table 9 summarizes an auxiliary signal-normalization ablation conducted under a lighter RF-based configuration; it should not be interpreted as a direct ablation of the main XGBoost + SMOTE model."\*



(The clarification currently appears only at the end of the section, not at the start.)



\---



\*\*Edit E4\*\* — Table 9 title/note (Should-fix S5)



> \*\*Current table title:\*\* \*"Normalization ablation from the auxiliary RF-based ablation experiment. Values are pooled five-fold CV macro-F1 percentages; they are not directly comparable to the main XGBoost + SMOTE holdout macro-F1 results."\*



The note is already in the caption — this is adequate. However, the word "ablation" appears twice (\*"Normalization ablation from the auxiliary RF-based ablation experiment"\*). Simplify to: \*"Auxiliary RF-based normalization ablation. Values are pooled five-fold CV macro-F1 percentages; not directly comparable to XGBoost + SMOTE holdout results in Tables 4 and 7."\*



\---



\## Summary Checklist



| Priority | Item | Action |

|---|---|---|

| ✅ Must-fix | Table 8 CV accuracy vs. CV macro-F1 min/max identity | Verify or footnote |

| ✅ Must-fix | Equation (1) denominator notation | Add $C=3$ annotation |

| ✅ Must-fix | Abstract ± undefined | Add "(± std. dev. across seeds)" |

| ⚠️ Should-fix | Table 3 "other defaults" + scikit-learn version | Add version |

| ⚠️ Should-fix | Table 9 not visually separated from main results | Add in-table note |

| ⚠️ Should-fix | Figure 1 caption missing arrow-direction statement | Add one sentence |

| ⚠️ Should-fix | Section 5.3 ablation scope hedge at opening sentence | Move clarification earlier |

| ⚠️ Should-fix | Sampling frequency caveat placement | Improve prominence |

| 💬 Can-ignore | "Non-trivial" repetition | Optional variation |

| 🚫 Do not follow | Any suggestion to claim fruit-level, cross-device, or field generalization | Resist |

