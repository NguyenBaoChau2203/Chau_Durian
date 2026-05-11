## Context

The training code compares multiple classifiers on a feature table derived from sliding windows of audio signals. The dataset includes `source_file`, `group_id`, and `window_id`, which means many samples are not independent: several rows can come from the same original recording. The current pipeline already keeps `StandardScaler` and `SMOTE` inside `imblearn.pipeline.Pipeline`, but validation still uses plain stratified folds, so related windows can leak across train and validation partitions.

This change targets evaluation integrity rather than model capability. The main stakeholders are whoever trusts reported metrics and downstream experiment comparisons.

## Goals / Non-Goals

**Goals:**
- Prevent leakage from related windows appearing in both train and validation folds.
- Ensure preprocessing and oversampling remain fold-local.
- Keep the training script’s model comparison structure intact.
- Produce evaluation metrics that are more representative of true generalization.

**Non-Goals:**
- Redesign the feature extraction pipeline.
- Change the model family shortlist.
- Tune hyperparameters beyond what is needed to preserve the evaluation flow.
- Rewrite all historical experiment artifacts.

## Decisions

1. **Use group-aware cross-validation for evaluation**
   - Decision: prefer `StratifiedGroupKFold` when available; otherwise fall back to `GroupKFold`.
   - Rationale: group-aware folds prevent windows from the same source file or logical group from leaking across folds.
   - Alternatives considered: `StratifiedKFold` alone keeps label balance but does not prevent related-sample leakage.

2. **Keep scaling and oversampling inside `imblearn.pipeline.Pipeline`**
   - Decision: continue wrapping `StandardScaler` and `SMOTE` inside the estimator pipeline.
   - Rationale: this guarantees both transforms are fit only on each training fold, avoiding classic preprocessing leakage.
   - Alternatives considered: fitting scaler/SMOTE outside CV is simpler but invalidates fold scores.

3. **Pass `groups` explicitly through CV helpers**
   - Decision: update the cross-validation calls to accept the group vector from the dataset.
   - Rationale: this makes the evaluation contract explicit and prevents silent regression if the splitter changes.
   - Alternatives considered: infer grouping from filenames inside the splitter, but that hides important evaluation semantics.

4. **Keep metrics reporting unchanged except for fold source**
   - Decision: preserve the same metrics and comparison tables, only changing how folds are formed.
   - Rationale: this isolates the impact of leakage prevention and makes before/after comparisons interpretable.
   - Alternatives considered: adding new metrics now, but that would mix evaluation redesign with diagnostics work.

## Risks / Trade-offs

- [Group-aware folds may reduce class balance in some folds] → use the most balanced group-aware splitter available and monitor per-fold label counts.
- [SMOTE can still amplify minority noise inside a fold] → keep SMOTE as an optional branch and compare against class-weighted baselines.
- [Historical metrics will no longer be directly comparable] → annotate the change in experiment notes and metadata.
- [Fallback to `GroupKFold` may weaken label stratification] → prefer `StratifiedGroupKFold` when the installed scikit-learn version supports it.

## Migration Plan

1. Update the training script to build group-aware folds from `group_id` or `source_file`.
2. Keep each model wrapped in `imblearn.pipeline.Pipeline` with scaler and optional SMOTE.
3. Update CV calls to pass `groups` and use the new splitter.
4. Re-run the benchmark script and regenerate comparison artifacts.
5. Document the protocol change in experiment notes and metadata.

Rollback strategy:
- If group-aware splitting causes unstable folds or incompatibilities, revert to the previous splitter while keeping the pipeline-based preprocessing structure.

## Open Questions

- Should the group key be `group_id` or `source_file` as the canonical source of truth?
- Should `SMOTE` remain enabled for all models, or only for models that benefit from synthetic oversampling?
- Do we need a dedicated “group holdout” evaluation in addition to cross-validation?
