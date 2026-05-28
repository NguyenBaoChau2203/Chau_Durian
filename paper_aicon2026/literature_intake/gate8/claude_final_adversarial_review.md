\## Gate 8.3 — Final Adversarial Reviewer Audit



\---



\### Score: 8 / 10

\### Verdict: \*\*Minor edits only\*\* — safe to send to supervisor after addressing must-fix items below.



The manuscript is scientifically honest, the scope is consistently bounded, and the core claim chain (abstract → methodology → results → limitations → conclusion) is internally coherent. No fatal scientific error was found. Numbers across all tables check out arithmetically. The main risks are two precision issues in ± notation and one inconsistent phrase in the conclusion.



\---



\## 1. Fatal Scientific Issues



\*\*None found.\*\*



Methodology is sound: fold-local SMOTE and StandardScaler, group-aware holdout, StratifiedGroupKFold, and the whitelist design are all implemented and described consistently. The normalization ablation is explicitly scoped as auxiliary and RF-based, not as a direct ablation of the final XGBoost model. No fabricated or implausible results detected.



\---



\## 2. Unsafe or Overclaiming Statements



\*\*One minor instance — must-fix (see §8).\*\*



Section 7 (Conclusion), final paragraph:



> "Deep learning models may also be explored in future work, provided that \*\*leakage-safe\*\* group-aware evaluation and fold-local preprocessing are preserved."



The phrase \*\*"leakage-safe"\*\* is categorically stronger than the carefully maintained language used everywhere else in the manuscript ("leakage-aware," "reduce window-level leakage risk," "leakage-aware protocol"). The paper never claims zero leakage or a fully safe evaluation, and this single instance contradicts that discipline. A reviewer trained to catch overclaims will flag it.



\---



\## 3. Leakage-Related Ambiguity



\*\*No ambiguity found in the leakage framing itself.\*\* The manuscript consistently uses "reduce" rather than "eliminate," and "leakage-aware" rather than "leakage-free." The group definition limitation (signal-column identifier vs. physical fruit identity) is stated in Sections 3.2, 4.1, 5.5, 6, and 7 without contradiction.



\*\*One precision issue — must-fix (see §8).\*\*



The manuscript uses ± in two structurally different senses across Table 6 and Table 8, without labeling which is which. This is a reader confusion risk, not a scientific error, but a careful reviewer will notice:



\- \*\*Table 6 ±\*\* = standard deviation \*across five folds\* within one seed (fold-level uncertainty, reference run only).

\- \*\*Table 8 ±\*\* = standard deviation \*across five seeds\* (seed-level/run-level uncertainty, aggregate reporting).



These are legitimately different quantities measuring different things. The problem is that both are presented with bare ± without labels, and a reader skimming Tables 6 and 8 together may (incorrectly) treat them as comparable or conflate fold-level and seed-level variance. The Table 6 caption says "cross-validation model comparison for the reference run" and Table 8 says "aggregate multi-seed performance," which partially signals the difference, but it is not explicit.



\---



\## 4. Contradictions Between Sections



\*\*No contradictions found.\*\* The following cross-checks were verified:



| Claim location | Value | Cross-checked against | Result |

|---|---|---|---|

| Abstract, holdout macro-F1 | 87.96 ± 1.06% | Table 8 | ✓ matches |

| Abstract, CV macro-F1 | 87.34 ± 0.43% | Table 8 | ✓ matches |

| Section 5.1, reference run | 87.61 / 87.67 / 87.57 | Table 4 and Table 7, seed 42 | ✓ matches |

| Table 8 mean, holdout acc | 87.94 | Manual sum of Table 7 / 5 = 87.944 | ✓ matches |

| Table 8 mean, holdout macro-F1 | 87.96 | Manual sum of Table 7 / 5 = 87.956 | ✓ matches |

| Table 8 mean, CV macro-F1 | 87.34 | Manual sum of Table 7 / 5 = 87.34 | ✓ matches |

| Table 8 min/max, holdout acc | 86.70 / 89.43 | Table 7 | ✓ matches |

| Table 8 min/max, holdout macro-F1 | 86.71 / 89.39 | Table 7 | ✓ matches |

| Table 8 min/max, CV macro-F1 | 86.66 / 87.79 | Table 7 | ✓ matches |

| Contribution 3 (Introduction) | "avoid preprocessing and resampling leakage" | Methodology Section 3.5 | ✓ — this narrower "avoid" is technically accurate for fold-local ops |



The scope of claims (allowed/not allowed per your brief) is applied consistently throughout.



\---



\## 5. Wording That Could Mislead Reviewers



\*\*One instance — should-fix.\*\*



Section 5.3, Table 9 caption:



> "they are not directly comparable to the main XGBoost + SMOTE holdout macro-F1 results"



This disclaimer exists in both the caption and the body text, which is good. However, the section header is "Normalization Ablation," and a skimming reviewer may take the headline and the 84.09% pooled CV figure at face value without reading the disclaimers, then write a review comment such as "the ablation shows only a 0.1% drop from removing DC, which seems insignificant." Consider adding a one-clause qualifier in the section heading or first sentence to make the scope unmissable — e.g., "Auxiliary RF-based normalization ablation." This is a low-risk item but costs nothing to fix.



\---



\## 6. Table / Figure / Caption Statements That Could Be Misread



\*\*Two items — one must-fix, one should-fix.\*\*



\*\*Must-fix:\*\* Tables 6 and 8 ± ambiguity (described in §3 above). Specific edits in §8.



\*\*Should-fix:\*\* Figure 3 caption reads:



> "Holdout confusion matrix for the reference run using XGBoost + SMOTE under the group-aware holdout split."



This is accurate. However, the caption does not specify which random seed ("reference run, seed 42"), while Table 4 and Table 5 both do. If a reviewer compares Figure 3 to Table 5 they will match, but the asymmetry is a minor gap. Consider adding "seed 42" to the figure caption for self-contained readability.



\---



\## 7. Final Readiness for Supervisor Review



The paper is ready to send to a supervisor with the must-fix edits applied. The manuscript demonstrates:



\- Appropriate conservatism throughout, with no overclaiming beyond the allowed scope.

\- A consistently applied leakage-aware framing with no slip into "leakage-free" or "zero-leakage" language — except the single "leakage-safe" in the conclusion.

\- Honest acknowledgment of dataset and metadata limitations without inventing unavailable provenance information.

\- Numerically consistent tables that survive arithmetic cross-check.



\---



\## 8. Must-Fix Issues — Exact Sentence-Level Edits



\*\*MF-1. Table 6 caption — add fold-level qualifier\*\*



\*Current:\*

> "Cross-validation model comparison for the reference run. Values are percentages."



\*Replace with:\*

> "Cross-validation model comparison for the reference run (seed 42). ± denotes standard deviation across the five cross-validation folds. Values are percentages."



\*\*MF-2. Table 8 caption — add seed-level qualifier\*\*



\*Current:\*

> "Aggregate multi-seed performance. Values are percentages."



\*Replace with:\*

> "Aggregate multi-seed performance across five complete experimental runs. ± denotes standard deviation across the five random states. Values are percentages."



\*\*MF-3. Conclusion, final paragraph — replace "leakage-safe"\*\*



\*Current:\*

> "…provided that \*\*leakage-safe\*\* group-aware evaluation and fold-local preprocessing are preserved."



\*Replace with:\*

> "…provided that \*\*leakage-aware\*\* group-aware evaluation and fold-local preprocessing are preserved."



\---



\## 9. Should-Fix Issues



\*\*SF-1.\*\* Section 5.3 header or opening sentence: add "auxiliary" or "RF-based" to make the non-comparability of this ablation unmissable to a skimming reviewer. A single word in the header ("5.3 Auxiliary RF-Based Normalization Ablation") is sufficient.



\*\*SF-2.\*\* Figure 3 caption: add "seed 42" to match Table 4 and Table 5 formatting.



\---



\## 10. Can-Ignore Issues



\- The 24,750 Hz derived sampling frequency caveat is already adequately disclosed in Section 3.2 and does not need further action.

\- The class-dependent clipping discussion in Section 5.4 is appropriately conservative and does not overclaim.

\- The phrase "non-trivial classification performance" is used consistently and is appropriate; it is not an overclaim.



\---



\## 11. Dangerous Suggestions You Should NOT Follow



If a reviewer (human or otherwise) suggests any of the following, reject them:



\- "Add a comparison to prior durian acoustic papers' accuracy figures." — The methodology differences (group definitions, windowing, no prior leakage controls) make cross-paper numeric comparison unreliable and would invite overclaiming.

\- "Claim verified fruit-level generalization based on the holdout results." — Explicitly prohibited by your known scope and correct to refuse.

\- "Remove the leakage limitation discussion to streamline the paper." — This discussion is the paper's primary methodological contribution; removing it would make the results uninterpretable.

\- "Report a single combined ± that pools fold and seed variance." — Would misrepresent the uncertainty structure.

\- "Strengthen the ablation conclusion to apply to the XGBoost model." — The ablation is RF-based and explicitly not comparable; the paper is correct to disclaim this.



\---



\## 12. False-Positive Risks in This Review



\- The ± ambiguity between Tables 6 and 8 is a \*\*reader clarity issue\*\*, not a scientific error. Do not over-interpret this as a methodology flaw.

\- Contribution 3's use of "avoid" for fold-local preprocessing leakage is \*\*technically accurate\*\* in its narrow scope (fold-local ops genuinely avoid that specific leakage vector). I did not flag it as a must-fix; it does not need change.

\- The normalization ablation's incomparability is \*\*already disclosed twice\*\* in the manuscript. SF-1 above is a low-cost improvement, not a correction of an error.

