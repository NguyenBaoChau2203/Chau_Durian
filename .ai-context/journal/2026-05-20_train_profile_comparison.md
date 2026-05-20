
# 2026-05-20 Train Profile Comparison

## Date
2026-05-20

## Spec name
train-profile-comparison-report

## Goal
Implement Phase 2 Train Profile Comparison and Daily Report as a read-only adapter over Phase 1 run history.

## Files inspected
- .kiro/specs/train-profile-comparison-report/requirements.md
- .kiro/specs/train-profile-comparison-report/design.md
- .kiro/specs/train-profile-comparison-report/tasks.md
- src/utils/run_history.py
- reports/experiment_logs/README.md

## Files changed
- src/evaluation/__init__.py
- src/evaluation/compare_train_profiles.py
- tests/test_compare_train_profiles.py
- tests/test_profile_anomaly_detection.py
- reports/experiment_logs/README.md
- .ai-context/journal/2026-05-20_train_profile_comparison.md

## Important design decisions
- Reused Phase 1 `load_run_history`, `classify_comparison`, `compare_two_runs`, and canonical evaluation protocol helpers.
- Kept Phase 2 implementation standard-library only.
- Implemented report output as non-overwriting Markdown generation.
- Kept anomaly detection separate from report rendering.

## Commands added
- python src/evaluation/compare_train_profiles.py
- python src/evaluation/compare_train_profiles.py --latest-only
- python src/evaluation/compare_train_profiles.py --profile quick_gpu --profile full_gpu
- python src/evaluation/compare_train_profiles.py --include-unknown
- python src/evaluation/compare_train_profiles.py --output reports/experiment_logs/manual_train_profile_comparison.md

## Tests added
- tests/test_compare_train_profiles.py
- tests/test_profile_anomaly_detection.py

## Test results
Pending initial pytest verification.

## Known limitations
- The report depends on Phase 1 run-history metadata quality.
- Contextual comparisons are descriptive only and are not confirmed improvements.
- Missing or legacy metadata can reduce strict-comparison availability.

## Next steps
Run targeted Phase 2 tests, then run Phase 1 + Phase 2 targeted tests together.

## Test results update
- Initial Phase 2 pytest command with MSYS `python` failed because pytest was not installed for that interpreter.
- Retried with `C:\Users\chau1\AppData\Local\Python\bin\python.exe`; tests ran but Windows temp permissions blocked default pytest temp setup, and one no-short-circuit fixture made latest run incomparable before strict anomaly checks.
- Fixed the no-short-circuit fixture so strict anomaly rules and missing-metadata rules are exercised by separate applicable records.

## Test results final
- Phase 2 targeted: `C:\Users\chau1\AppData\Local\Python\bin\python.exe -m pytest tests/test_compare_train_profiles.py tests/test_profile_anomaly_detection.py -q --basetemp D:\NguyenBaoChau_DurianSoundAI\.pytest-tmp` -> 17 passed in 0.15s.
- Phase 1 + Phase 2 targeted first run without `-s` hit Windows Python 3.14 subprocess/capture handle errors in Phase 1 `git_commit` tests.
- Retried the exact targeted set with `-s` and workspace basetemp: 64 passed in 0.56s.

## Test results final rerun
- After restoring existing `src/evaluation/__init__.py` exports, Phase 2 targeted tests passed again: 17 passed in 4.92s.
- Final Phase 1 + Phase 2 targeted command with `-s` and workspace basetemp passed: 64 passed in 2.49s.

## 2026-05-20 Phase 2 polish review

## Review findings
- Phase 2 review found Runtime/Metric comparison section mismatch: both sections were rendering selected fastest/best runs instead of Pair A/B/C/D comparison entries.
- Phase 2 review found anomaly message detail gaps: several warnings did not include required run identifiers and deltas.

## Files changed
- src/evaluation/compare_train_profiles.py
- tests/test_compare_train_profiles.py
- tests/test_profile_anomaly_detection.py
- .ai-context/journal/2026-05-20_train_profile_comparison.md

## Tests run
Pending verification after polish changes.

## Final result
Pending verification.

## 2026-05-20 Phase 2 polish verification

## Tests run
- `C:\Users\chau1\AppData\Local\Python\bin\python.exe -m pytest tests/test_compare_train_profiles.py tests/test_profile_anomaly_detection.py -q --basetemp D:\NguyenBaoChau_DurianSoundAI\.pytest-tmp` -> 19 passed in 2.30s.
- `C:\Users\chau1\AppData\Local\Python\bin\python.exe -m pytest tests/test_train_profiles.py tests/test_run_history_profiles.py tests/test_compare_train_profiles.py tests/test_profile_anomaly_detection.py -q -s --basetemp D:\NguyenBaoChau_DurianSoundAI\.pytest-tmp` -> 66 passed in 2.69s.

## Final result
- Runtime Comparison and Metric Comparison now render Pair A/B/C/D entries using full 19-column run rows when both sides exist.
- Anomaly warnings now include required run IDs and deltas for metric, accuracy/F1, runtime, GPU-vs-CPU, and quick-vs-full checks.

## 2026-05-21 Phase 2 fastest selection audit

## Problem found
- Fastest Run Per Profile could select old smoke/legacy runs with very short runtime and incomplete audit metadata such as missing `split_protocol` or `selected_models`.

## Fix
- Fastest selection now requires audit-eligible metadata: finite positive runtime, known train profile, and populated dataset signature, split protocol, selected models, and best model.
- The rule does not require `report_grade=True`, so intentional quick CPU/GPU runs remain eligible when their audit metadata is complete.
- The report now states that fastest selection excludes smoke/legacy runs with incomplete audit metadata.
- Academic notes now clarify that old smoke/legacy warnings should not be interpreted as failures of the new 2903bab web training runs.

## Tests added
- Regression coverage confirms a short incomplete smoke/legacy run is not selected over a slower real audit run.
- Negative coverage confirms fastest is `None` and the rendered report shows an empty/no-data fastest table when all runs are incomplete.

## Test results
- `python -m pytest tests/test_compare_train_profiles.py tests/test_profile_anomaly_detection.py -q` could not run with the default MSYS Python because pytest is not installed there.
- `C:\Users\chau1\AppData\Local\Python\bin\python.exe -m pytest tests/test_compare_train_profiles.py tests/test_profile_anomaly_detection.py -q --basetemp D:\NguyenBaoChau_DurianSoundAI\.pytest-tmp` -> 22 passed in 2.31s.
- `C:\Users\chau1\AppData\Local\Python\bin\python.exe -m pytest tests/test_train_profiles.py tests/test_run_history_profiles.py tests/test_compare_train_profiles.py tests/test_profile_anomaly_detection.py -q -s --basetemp D:\NguyenBaoChau_DurianSoundAI\.pytest-tmp` -> 69 passed in 2.56s.

## Report regenerated
- `python src/evaluation/compare_train_profiles.py` -> `reports/experiment_logs/2026-05-21_train_profile_comparison_5.md`.
