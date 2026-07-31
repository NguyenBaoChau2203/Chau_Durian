# Gate 7: Final Claim Scope Lock

**Date:** 2026-05-28  
**Purpose:** Lock the final allowed and disallowed manuscript claim scope when acquisition/provenance metadata are unavailable

---

## Allowed Claims

The manuscript may claim:

- Non-trivial classification performance on the current dataset.
- Performance on unseen groups/signals under the current group definition.
- Group-aware splitting reduces window-level leakage risk.
- Fold-local preprocessing/SMOTE avoids validation/holdout leakage from those steps.
- XGBoost + SMOTE is best among compared models under the current protocol.
- Acquisition metadata are unavailable and therefore the claim scope is conservative.

---

## Disallowed Claims

The manuscript must not claim:

- Verified physical fruit-level generalization.
- Confirmed physical fruit identifiers.
- Confirmed recording device.
- Confirmed tapping protocol.
- Confirmed cultivar/session/location.
- Cross-device robustness.
- Cross-session robustness.
- Cross-location robustness.
- Field/deployment readiness.
- Zero leakage.
- Leakage-free evaluation.
- State-of-the-art superiority.
- Causal feature importance.
- Real-world operational validity.

---

## Exact Wording Examples

| Type | Wording |
|---|---|
| Safe wording | "The XGBoost + SMOTE model achieved non-trivial holdout performance on unseen groups/signals under the current group definition." |
| Unsafe wording | "The model generalizes to unseen physical durian fruits." |
| Replacement wording | "The model was evaluated on unseen groups/signals, where `group_id` operationally corresponds to one signal/source column and does not verify physical fruit-level separation." |
| Safe wording | "Group-aware splitting reduces the risk of window-level leakage." |
| Unsafe wording | "The evaluation is leakage-free." |
| Replacement wording | "The protocol reduces window-level leakage risk, but the paper does not claim zero leakage or fully leakage-free evaluation." |
| Safe wording | "Fold-local preprocessing and SMOTE were applied within the training folds to avoid validation/holdout leakage from those steps." |
| Unsafe wording | "All sources of leakage were eliminated." |
| Replacement wording | "The implemented preprocessing protocol avoids leakage from normalization and SMOTE steps, while broader provenance limitations remain." |
| Safe wording | "Detailed acquisition metadata were not fully preserved." |
| Unsafe wording | "The recordings were collected with a confirmed device, tapping protocol, cultivar, session, and location." |
| Replacement wording | "Recording device, tapping protocol, cultivar, session, and location metadata are unavailable from the preserved repository metadata." |
| Safe wording | "The available dataset description reports 198,000 samples per signal column; if these correspond to 8 seconds, the implied sampling frequency is approximately 24,750 Hz." |
| Unsafe wording | "The confirmed sampling frequency is 24,750 Hz and every recording is verified as 8 seconds." |
| Replacement wording | "The sampling frequency and 8-second acquisition duration are not independently verified from preserved repository metadata." |
| Safe wording | "XGBoost + SMOTE was the best model among the compared methods under the current protocol." |
| Unsafe wording | "The method is state of the art for durian ripeness classification." |
| Replacement wording | "The comparison is limited to the evaluated models and current dataset/protocol." |
| Safe wording | "Feature-importance analysis is descriptive for the fitted model." |
| Unsafe wording | "The features causally determine ripeness." |
| Replacement wording | "Feature-importance results are interpreted as model-specific descriptive evidence, not causal evidence." |

---

## Final Lock Rule

The conservative claim scope is final for this submission pass unless new documented metadata appears later in the repository. No manuscript claim should be expanded using undocumented acquisition assumptions.
