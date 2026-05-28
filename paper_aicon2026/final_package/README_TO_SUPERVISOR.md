\# README TO SUPERVISOR



\## Manuscript



Title: Leakage-Aware Acoustic Signal Processing for Non-Destructive Durian Ripeness Classification Using Machine Learning



Student: Nguyen Bao Chau



Target: EAI AICON 2026



\## Main PDF



`NguyenBaoChau\_AICON2026\_DurianSoundAI\_main.pdf`



\## Summary



This manuscript presents a leakage-aware acoustic signal-processing pipeline for non-destructive durian ripeness classification using tapping-acoustic signals and machine learning.



The method uses:

\- 2048-sample acoustic windows

\- 3-level DWT using db2

\- 69 handcrafted acoustic features

\- feature whitelist to exclude metadata-like inputs

\- group-aware holdout split

\- StratifiedGroupKFold cross-validation

\- fold-local StandardScaler and SMOTE

\- comparison of Random Forest, SVM-RBF, and XGBoost



\## Main result



Across five complete runs, XGBoost + SMOTE was consistently selected as the best model among the compared models.



Reported aggregate results:

\- Holdout macro-F1: 87.96 ± 1.06%

\- Cross-validation macro-F1: 87.34 ± 0.43%



The manuscript intentionally scopes this as performance on unseen groups/signals under the current group definition, not verified physical fruit-level, cross-device, cross-session, or field generalization.



\## Important limitation



Detailed acquisition/provenance metadata are unavailable in the preserved repository, including recording device, tapping protocol, verified physical fruit identifiers, cultivar, collection session/location, and environmental conditions.



Therefore, the manuscript uses conservative wording and does not invent unavailable metadata.



\## Review status



The manuscript has passed:

\- Paperpal final language review

\- Gemini external review with false-positive triage

\- Claude adversarial review

\- Final external-review synthesis

\- AI-research-feedback-style review

\- Opus final scorecard

\- Overleaf/Paperpal final delta check



Final status:

Ready to send to supervisor.



\## Included files



\- `NguyenBaoChau\_AICON2026\_DurianSoundAI\_main.pdf`

\- `NguyenBaoChau\_AICON2026\_LaTeX\_Source.zip`

\- `gate8\_external\_review\_synthesis.md`

\- `gate8\_5\_ai\_research\_feedback\_fix\_report.md`

\- `gate8\_6\_opus\_final\_scorecard.md`

\- `overleaf\_paperpal\_final\_delta\_check.md`

\- `final\_claim\_scope\_lock.md`

\- `metadata\_unavailable\_status.md`

