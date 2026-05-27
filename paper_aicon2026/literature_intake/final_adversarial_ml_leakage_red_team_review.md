# Gate 2: Adversarial ML / Leakage Red-Team Review

Manuscript: `paper_aicon2026/latex/main.tex` and compiled `paper_aicon2026/latex/main.pdf`
Repository: `D:\NguyenBaoChau_DurianSoundAI`
Prior audit: `paper_aicon2026/literature_intake/final_code_to_paper_consistency_audit.md`
Review date: 2026-05-28
Reviewer posture: adversarial conference ML / signal-processing reviewer

---

## 1. Verdict

**Ready for real submission after supervisor metadata confirmation and the minor wording edits listed below.**

No fatal scientific errors, no evaluation leakage in the code, and no overclaiming detected. The manuscript already hedges most risk points. A small number of wording tightenings would preempt the most likely reviewer attack lines.

---

## 2. Fatal Issues

**None found.**

The following items were specifically checked and cleared:

| Potential fatal issue | Status | Evidence |
|---|---|---|
| Window-level leakage between train/holdout | **Clear.** Group-aware holdout uses `group_id`; overlap is assert-checked in code ([train_model_advanced.py L389](file:///d:/NguyenBaoChau_DurianSoundAI/src/models/train_model_advanced.py#L389)). | Code verified. |
| StandardScaler fitted on holdout/validation | **Clear.** `StandardScaler` is inside `ImbPipeline`, fitted only during `.fit()` of each fold or final training partition ([train_model_advanced.py L238-L291](file:///d:/NguyenBaoChau_DurianSoundAI/src/models/train_model_advanced.py#L238-L291)). | Code verified. |
| SMOTE applied before splitting | **Clear.** `SMOTE` is inside `ImbPipeline`, applied only within training-fold `.fit()` ([train_model_advanced.py L240](file:///d:/NguyenBaoChau_DurianSoundAI/src/models/train_model_advanced.py#L240)). | Code verified. |
| Holdout used for model selection | **Clear.** Model selection is by CV macro-F1 on training partition ([train_model_advanced.py L743](file:///d:/NguyenBaoChau_DurianSoundAI/src/models/train_model_advanced.py#L743)). Holdout evaluated once after selection ([train_model_advanced.py L783-L794](file:///d:/NguyenBaoChau_DurianSoundAI/src/models/train_model_advanced.py#L783-L794)). | Code verified. |
| Metadata columns (group_id, source_file, clip_ratio) leaking into features | **Clear.** Feature whitelist accepts only `Raw_`, `L1_`, `L2_`, `L3_` prefixes and raises on unexpected columns ([train_model_advanced.py L166-L190](file:///d:/NguyenBaoChau_DurianSoundAI/src/models/train_model_advanced.py#L166-L190)). | Code verified. |
| Numeric result fabrication | **Clear.** All values in Tables 4–10 match stored run artifacts. Verified in prior audit. | [Prior audit](file:///d:/NguyenBaoChau_DurianSoundAI/paper_aicon2026/literature_intake/final_code_to_paper_consistency_audit.md). |

---

## 3. Must-Fix Wording

These are the items where current wording creates a realistic reviewer attack surface. Each has an exact safe replacement.

### 3.1 Residual leakage risk from `group_id = signal column` (not physical fruit)

**Location:** [03_methodology.tex L75](file:///d:/NguyenBaoChau_DurianSoundAI/paper_aicon2026/latex/sections/03_methodology.tex#L75)

**Current wording:**
> "In the current dataset, each group identifier operationally corresponds to one signal column, so all windows generated from the same signal column share the same group and are kept within the same evaluation partition."

**Risk:** A reviewer may argue: *"But multiple signal columns could come from the same physical fruit recorded at different positions or different takes. Your group-level split does not protect against fruit-level leakage."* The paper already disclaims this in Sections 4.1, 5.6, and 6, but this particular sentence in the Methodology section does not mention the residual risk explicitly. An adversarial reviewer reading only the Methodology section could think the paper is silently assuming that one column = one fruit.

**Safe replacement:**
> "In the current dataset, each group identifier operationally corresponds to one signal column, so all windows generated from the same signal column share the same group and are kept within the same evaluation partition. However, without verified physical fruit identifiers, this group definition does not guarantee that different signal columns correspond to different physical fruits. The implications of this limitation are discussed in Section~\\ref{sec:limitations}."

### 3.2 `StratifiedGroupKFold` import path unclear to reviewer

**Location:** [03_methodology.tex L201](file:///d:/NguyenBaoChau_DurianSoundAI/paper_aicon2026/latex/sections/03_methodology.tex#L201)

**Current wording:**
> "The training partition is then evaluated using five-fold StratifiedGroupKFold cross-validation."

**Risk:** Minor. `StratifiedGroupKFold` was added to scikit-learn relatively recently (v1.0). An adversarial reviewer might ask: "Did your code actually use `StratifiedGroupKFold`, or did it fall back to `GroupKFold`?" The code has a try/except fallback ([train_model_advanced.py L316-L319](file:///d:/NguyenBaoChau_DurianSoundAI/src/models/train_model_advanced.py#L316-L319)).

**Safe replacement:** No text change needed. The run metadata confirms `StratifiedGroupKFold` was used in the report-grade runs. However, for maximum safety, consider adding a footnote:

> "\\footnote{\\texttt{StratifiedGroupKFold} from scikit-learn $\\geq$1.0 was available and used for all reported runs. The pipeline includes a fallback to \\texttt{GroupKFold} for environments where \\texttt{StratifiedGroupKFold} is not available.}"

**Severity:** Low. Optional fix.

### 3.3 `build_holdout_split` is not literally `GroupShuffleSplit`

**Location:** [04_experiments.tex L43](file:///d:/NguyenBaoChau_DurianSoundAI/paper_aicon2026/latex/sections/04_experiments.tex#L43), [03_methodology.tex L201](file:///d:/NguyenBaoChau_DurianSoundAI/paper_aicon2026/latex/sections/03_methodology.tex#L201)

**Current wording:** The paper says "group-aware holdout split". The code metadata records `holdout_strategy: GroupShuffleSplit` ([train_model_advanced.py L847](file:///d:/NguyenBaoChau_DurianSoundAI/src/models/train_model_advanced.py#L847)).

**Risk:** A reviewer who inspects the code sees that the actual holdout function uses `StratifiedShuffleSplit` over unique groups + group overlap assertion, not the sklearn `GroupShuffleSplit` class. The paper correctly avoids naming `GroupShuffleSplit`, but the code metadata string is misleading. This is not a paper issue — it's a code metadata label issue. No paper edit needed.

**Recommendation:** If the code metadata is ever exposed (e.g., in a supplementary), rename the metadata string from `GroupShuffleSplit` to `custom_group_aware_stratified_holdout`.

### 3.4 Window count inflation wording

**Location:** [03_methodology.tex L69](file:///d:/NguyenBaoChau_DurianSoundAI/paper_aicon2026/latex/sections/03_methodology.tex#L69)

**Current wording:**
> "This produces a consistent input length for feature extraction and increases the number of training examples available to the machine-learning models."

**Risk:** A reviewer may note: *"You windowed 545 signal columns into 52,320 windows (96× inflation). This inflates your effective sample count and your confusion matrix counts. Reporting 52,320 samples when you only have 545 independent signals is misleading."*

The paper already correctly uses group-aware evaluation, which prevents the inflation from creating leakage. But the sentence "increases the number of training examples" could be read as naively inflating the sample count without acknowledging dependency.

**Safe replacement:**
> "This produces a consistent input length for feature extraction and increases the number of training examples available to the machine-learning models, though the resulting windows within each signal source are dependent and are therefore kept together during evaluation splitting."

### 3.5 Abstract: "reduce window-level leakage risk" — why not "eliminate"?

**Location:** [main.tex L40](file:///d:/NguyenBaoChau_DurianSoundAI/paper_aicon2026/latex/main.tex#L40)

**Current wording:**
> "To reduce window-level leakage risk, we segment signals into 2048-sample windows..."

**Risk:** None — this is correct and defensible. The word "reduce" rather than "eliminate" is exactly right because the group definition does not guarantee physical fruit separation. A reviewer who asks "why not eliminate?" is answering their own question: the paper correctly hedges.

**Assessment:** No change needed. This is already safe.

---

## 4. Reviewer Attack Points

These are criticisms a real conference reviewer is likely to raise, ranked by severity.

### 4.1 [HIGH] "Your 545 groups may still leak at the fruit level"

**Attack:** "Multiple signal columns could come from the same physical fruit. Your group = signal column split only prevents within-column leakage, not within-fruit leakage. Your 87.96% may be inflated."

**Manuscript defense:** Already addressed in:
- [04_experiments.tex L43](file:///d:/NguyenBaoChau_DurianSoundAI/paper_aicon2026/latex/sections/04_experiments.tex#L43): "Unless physical fruit identifiers are verified..."
- [05_results.tex L146](file:///d:/NguyenBaoChau_DurianSoundAI/paper_aicon2026/latex/sections/05_results.tex#L146): "...should be interpreted as performance on unseen groups/signals under the current group definition, not as confirmed fruit-level generalization."
- [06_limitations.tex L4](file:///d:/NguyenBaoChau_DurianSoundAI/paper_aicon2026/latex/sections/06_limitations.tex#L4): Full paragraph on this.
- [source_metadata_template.csv](file:///d:/NguyenBaoChau_DurianSoundAI/data/Processed/source_metadata_template.csv): `fruit_id` is blank for all 545 rows.

**Residual risk:** Medium. The defense is present but distributed across four locations. Adding the forward-reference sentence in Section 3.2 (Must-Fix 3.1 above) would make the defense visible earlier.

**Recommendation for supervisor discussion:** If the dataset provider can confirm that each CSV column maps to a distinct physical fruit, this issue evaporates. If they cannot confirm, the current hedging is appropriate and sufficient for a methodological paper.

### 4.2 [HIGH] "Class-dependent clipping is a confound, not just a limitation"

**Attack:** "Chin has 13.11% high-clipping windows vs Xanh at 1.46%. Your amplitude-dependent features (Raw_Energy, Raw_RMS, all absolute-magnitude DWT statistics) could be classifying based on clipping artifacts rather than genuine acoustic properties. This is a systematic confound, not just a data-quality note."

**Manuscript defense:** Already addressed in:
- [05_results.tex L117](file:///d:/NguyenBaoChau_DurianSoundAI/paper_aicon2026/latex/sections/05_results.tex#L117): "reliance on such information may create sensitivity to tapping force, microphone position, recording device..."
- [05_results.tex L139](file:///d:/NguyenBaoChau_DurianSoundAI/paper_aicon2026/latex/sections/05_results.tex#L139): "Class-dependent clipping may interact with amplitude- and energy-related features."
- [06_limitations.tex L10](file:///d:/NguyenBaoChau_DurianSoundAI/paper_aicon2026/latex/sections/06_limitations.tex#L10): Normalization ablation sensitivity paragraph.
- [06_limitations.tex L12](file:///d:/NguyenBaoChau_DurianSoundAI/paper_aicon2026/latex/sections/06_limitations.tex#L12): Clipping limitation paragraph.

**Residual risk:** Medium. The paper correctly presents this as evidence + limitation, not as a solved problem. The ablation showing 77.99% macro-F1 with only amplitude-independent features demonstrates that amplitude matters, which actually *strengthens* the clipping concern. The paper's self-critical treatment is appropriate.

**No wording change needed.** The paper already treats this correctly as a limitation, not a confound that has been controlled for.

### 4.3 [MEDIUM] "96 windows per signal × 545 signals is pseudo-replication"

**Attack:** "Your 52,320 windows are not 52,320 independent observations. They are 545 signal columns × 96 windows each. Your confusion matrix, holdout accuracy, and standard deviations are computed at the window level and inflate precision."

**Manuscript defense:** The group-aware protocol prevents train/test leakage but does not change the fact that within-group windows are highly correlated. The holdout accuracy of 87.61% is technically an average over 10,464 non-independent windows.

**Residual risk:** Low–medium. This is a valid statistical concern but is common in the windowed signal classification literature. The paper handles it by:
1. Using group-aware splitting (so test windows are at least from different groups).
2. Reporting multi-seed results across different group assignments.
3. Not claiming statistical significance with confidence intervals.

**No wording change needed.** The multi-seed std (±1.06%) already shows the sensitivity to group assignment, which implicitly acknowledges this.

### 4.4 [MEDIUM] "No hyperparameter tuning = unfair model comparison"

**Attack:** "You compare RF, SVM, and XGBoost with fixed hyperparameters. XGBoost has more parameters (max_depth=6, learning_rate=0.1, n_estimators=500) that may have been informally tuned, while SVM uses default C=1.0 and gamma=scale. Your comparison is unfair."

**Manuscript defense:** [04_experiments.tex L50-L67](file:///d:/NguyenBaoChau_DurianSoundAI/paper_aicon2026/latex/sections/04_experiments.tex#L50-L67) lists all hyperparameters explicitly. The paper says "under the same protocol" and does not claim that the comparison is exhaustive.

**Residual risk:** Low. This is a standard criticism for any paper without grid/random search. However, for an AICON paper focusing on evaluation methodology, this is acceptable. The paper's contribution is the evaluation design, not the claim that XGBoost is universally best.

**No wording change needed.**

### 4.5 [MEDIUM] "Derived sampling frequency is questionable"

**Attack:** "You report 24,750 Hz based on an 8-second duration communicated by the dataset provider but not independently verified. This is a non-standard sampling rate. Are you sure the data is 24,750 Hz and not resampled from 44,100 Hz?"

**Manuscript defense:** [03_methodology.tex L71](file:///d:/NguyenBaoChau_DurianSoundAI/paper_aicon2026/latex/sections/03_methodology.tex#L71): "the implied sampling frequency is approximately 24,750 Hz (derived as 198,000 samples divided by 8 s), though this value depends on unverified duration information..."

**Residual risk:** Low. The paper correctly hedges. The features are handcrafted statistics rather than frequency-band-specific features, so the exact sampling rate matters less than it would for an MFCC or spectrogram pipeline. The DWT band boundaries would shift with a different sampling rate, but the paper does not make frequency-specific claims about what each band captures.

**No wording change needed.**

### 4.6 [LOW] "Table 9 uses a different model/protocol than the main results"

**Attack:** "Table 9 uses RF with 100 trees, no SMOTE, and pooled 5-fold CV macro-F1. The main results use XGBoost with 500 trees, SMOTE, and holdout macro-F1. These are not comparable."

**Manuscript defense:** [05_results.tex L98](file:///d:/NguyenBaoChau_DurianSoundAI/paper_aicon2026/latex/sections/05_results.tex#L98): "This experiment used RandomForestClassifier with 100 trees and did not use SMOTE. The reported 84.09% value... is pooled five-fold macro-F1 from this RF-based ablation, not a holdout macro-F1. It is therefore not directly comparable..."

**Residual risk:** Very low. The paper already explicitly disclaims comparability.

**No wording change needed.**

### 4.7 [LOW] "Why db2 wavelet? Why 3 levels? No justification."

**Attack:** "You chose db2 wavelet at 3 levels without any justification or ablation over wavelet families/decomposition depths."

**Manuscript defense:** Not explicitly justified. This is a reasonable reviewer concern but is typical for handcrafted feature pipelines in applied ML papers.

**Residual risk:** Very low. The paper does not claim that db2/3-level is optimal — it describes a working pipeline. An ablation over wavelet families would be future work.

**No wording change needed.**

---

## 5. Safe-to-Ignore Criticisms

| Criticism | Why it's safe to ignore |
|---|---|
| "Only 3 classes, dataset too small" | The paper does not claim large scale. The 545-group dataset with multi-seed reporting is appropriate for a methodological paper. |
| "No deep learning comparison" | The paper explicitly focuses on classical ML with handcrafted features. DL is mentioned as future work in the conclusion. |
| "No statistical significance tests" | The paper reports means ± std over 5 seeds with min/max. This is common and sufficient for the claimed scope. |
| "SMOTE is not the best oversampling method" | The paper uses SMOTE as a standard baseline resampling method, not as a novel contribution. |
| "Why macro-F1 and not balanced accuracy?" | Macro-F1 is an appropriate choice for 3-class classification. The paper also reports accuracy. |
| "English grammar imperfect" | This is an international conference. Minor grammar issues are expected and would not be grounds for rejection. |
| "No code/data release" | The paper does not promise a code release. This is a practical concern, not a scientific one. |
| "Feature names are not standard acoustic features" | The paper defines all 69 features explicitly. Standard feature names vary across the acoustic signal processing literature. |

---

## 6. Claim-Scope Audit

| Dangerous claim type | Present in manuscript? | Audit result |
|---|---|---|
| Verified physical fruit-level generalization | **No.** Explicitly disclaimed 6 times (abstract, intro, experiments, results, interpretation, limitations). | ✅ PASS |
| Field-ready or deployment-ready | **No.** Not claimed anywhere. | ✅ PASS |
| Zero leakage / leakage-free | **No.** Uses "reduce window-level leakage risk" consistently. | ✅ PASS |
| Cross-device robustness | **No.** Explicitly listed as not established ([06_limitations.tex L8](file:///d:/NguyenBaoChau_DurianSoundAI/paper_aicon2026/latex/sections/06_limitations.tex#L8)). | ✅ PASS |
| Cross-session robustness | **No.** Explicitly listed as not established. | ✅ PASS |
| Causal claims from clipping/amplitude | **No.** The paper says "may interact", "may create sensitivity" — correlational language only. | ✅ PASS |
| "Best" model claim | **Scoped correctly.** Uses "among the compared models and under the current protocol" — not an absolute claim. | ✅ PASS |
| Sampling frequency as verified fact | **No.** Uses "implied", "derived", "approximately", "depends on unverified duration information". | ✅ PASS |

**All claim-scope checks pass.** The manuscript is notably conservative in its claims.

---

## 7. Final Recommendation

**The manuscript can proceed to Gate 3 after the following minor edits:**

### Required edits (2 items):

1. **Must-Fix 3.1:** In [03_methodology.tex L75](file:///d:/NguyenBaoChau_DurianSoundAI/paper_aicon2026/latex/sections/03_methodology.tex#L75), add a sentence noting that the column-level group definition does not guarantee physical fruit separation, with a forward reference to Limitations.

2. **Must-Fix 3.4:** In [03_methodology.tex L69](file:///d:/NguyenBaoChau_DurianSoundAI/paper_aicon2026/latex/sections/03_methodology.tex#L69), add a clause acknowledging that the resulting windows within each signal source are dependent.

### Optional edits (1 item):

3. **Optional 3.2:** Add a footnote confirming that `StratifiedGroupKFold` (not the `GroupKFold` fallback) was used for all reported runs.

### No edits needed for:

- Numeric values (all verified in prior audit)
- Tables 1–10 (all correct)
- Abstract, conclusion, or related work (all appropriately hedged)
- Claim scope (all pass)

### Supervisor action:

- Confirm with the dataset provider whether each CSV column maps to a distinct physical fruit. If yes, add a sentence in Section 4.1 stating this. If no or unknown, the current hedging is already correct.

---

## Appendix: Code-Verified Leakage Defense Summary

| Defense layer | Code location | Verified? |
|---|---|---|
| Feature whitelist (metadata exclusion) | [train_model_advanced.py L166-L190](file:///d:/NguyenBaoChau_DurianSoundAI/src/models/train_model_advanced.py#L166-L190) | ✅ |
| Group-aware holdout (no group overlap) | [train_model_advanced.py L383-L393](file:///d:/NguyenBaoChau_DurianSoundAI/src/models/train_model_advanced.py#L383-L393) | ✅ |
| StratifiedGroupKFold CV on train only | [train_model_advanced.py L316-L319](file:///d:/NguyenBaoChau_DurianSoundAI/src/models/train_model_advanced.py#L316-L319), [L722](file:///d:/NguyenBaoChau_DurianSoundAI/src/models/train_model_advanced.py#L722) | ✅ |
| StandardScaler inside pipeline | [train_model_advanced.py L239](file:///d:/NguyenBaoChau_DurianSoundAI/src/models/train_model_advanced.py#L239), [L259](file:///d:/NguyenBaoChau_DurianSoundAI/src/models/train_model_advanced.py#L259), [L288](file:///d:/NguyenBaoChau_DurianSoundAI/src/models/train_model_advanced.py#L288) | ✅ |
| SMOTE inside pipeline (fold-local) | [train_model_advanced.py L240](file:///d:/NguyenBaoChau_DurianSoundAI/src/models/train_model_advanced.py#L240), [L260](file:///d:/NguyenBaoChau_DurianSoundAI/src/models/train_model_advanced.py#L260), [L289](file:///d:/NguyenBaoChau_DurianSoundAI/src/models/train_model_advanced.py#L289) | ✅ |
| Model selection by CV macro-F1 (not holdout) | [train_model_advanced.py L743](file:///d:/NguyenBaoChau_DurianSoundAI/src/models/train_model_advanced.py#L743) | ✅ |
| Holdout evaluated once after selection | [train_model_advanced.py L783-L794](file:///d:/NguyenBaoChau_DurianSoundAI/src/models/train_model_advanced.py#L783-L794) | ✅ |
| group_id = source_file::col_NNN (one-to-one) | [extract_features_v3_all_columns.py L159-L160](file:///d:/NguyenBaoChau_DurianSoundAI/src/features/extract_features_v3_all_columns.py#L159-L160) | ✅ |
| fruit_id fields all blank in current data | [source_metadata_template.csv](file:///d:/NguyenBaoChau_DurianSoundAI/data/Processed/source_metadata_template.csv) | ✅ |
| fruits.csv and recordings.csv are headers-only | [fruits.csv](file:///d:/NguyenBaoChau_DurianSoundAI/data/metadata/fruits.csv), [recordings.csv](file:///d:/NguyenBaoChau_DurianSoundAI/data/metadata/recordings.csv) | ✅ |
