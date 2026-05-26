# Train Profile Comparison Report

- Generated: 2026-05-26T21:52:11
- Output: D:/NguyenBaoChau_DurianSoundAI/reports/experiment_logs/2026-05-26_train_profile_comparison_2.md
- Profiles in scope: quick_cpu, quick_gpu, full_cpu, full_gpu
- Source/read-only: Reads Phase 1 run history via load_run_history; writes only this Markdown report.

## Summary
- Runs in scope: 15
- Profiles with data: full_cpu, full_gpu, quick_cpu, quick_gpu
- Anomaly warnings: 8

## Latest Run Per Profile
| run_id | timestamp | train_profile | speed_mode | device_mode | selected_models | xgb_device | git_commit | dataset_signature | split_protocol | best_model | holdout_accuracy | holdout_f1_macro | cv_f1_macro_mean | runtime_seconds | report_grade | warnings | notes | summary_path |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 20260521T001947_quick_2903bab_web-quick_cpu | 2026-05-21T00:22:51 | quick_cpu | quick | cpu | rf,xgb | cpu | 2903bab | processed-durian-features-v3-all-columns:50dd2ce06137 | group-aware-holdout-and-group-kfold-cv | XGBoost + SMOTE | 87.5 | 87.56 | 87.63 | 183.99 | False | - | Started from local web demo: Train nhanh CPU | experiments/run_history/summaries/20260521T001947_quick_2903bab_web-quick_cpu-summary.md |
| 20260521T002320_quick_2903bab_web-quick_gpu | 2026-05-21T00:26:13 | quick_gpu | quick | gpu | rf,xgb | cuda | 2903bab | processed-durian-features-v3-all-columns:50dd2ce06137 | group-aware-holdout-and-group-kfold-cv | XGBoost + SMOTE | 87.61 | 87.67 | 87.57 | 173.06 | False | - | Started from local web demo: Train nhanh GPU | experiments/run_history/summaries/20260521T002320_quick_2903bab_web-quick_gpu-summary.md |
| 20260520T231942_full_2903bab_web-full_cpu | 2026-05-20T23:46:00 | full_cpu | full | cpu | rf,svm,xgb | cpu | 2903bab | processed-durian-features-v3-all-columns:50dd2ce06137 | group-aware-holdout-and-group-kfold-cv | XGBoost + SMOTE | 87.5 | 87.56 | 87.63 | 1577.25 | True | - | Started from local web demo: Train full CPU | experiments/run_history/summaries/20260520T231942_full_2903bab_web-full_cpu-summary.md |
| 20260526T212433_full_52bce1c_web-full_gpu | 2026-05-26T21:52:11 | full_gpu | full | gpu | rf,svm,xgb | cuda | 52bce1c | processed-durian-features-v3-all-columns:50dd2ce06137 | group-aware-holdout-and-group-kfold-cv | XGBoost + SMOTE | 87.61 | 87.67 | 87.57 | 1657.83 | True | - | Started from local web demo: Train full GPU | experiments/run_history/summaries/20260526T212433_full_52bce1c_web-full_gpu-summary.md |

## Best Run Per Profile
| run_id | timestamp | train_profile | speed_mode | device_mode | selected_models | xgb_device | git_commit | dataset_signature | split_protocol | best_model | holdout_accuracy | holdout_f1_macro | cv_f1_macro_mean | runtime_seconds | report_grade | warnings | notes | summary_path |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 20260521T001947_quick_2903bab_web-quick_cpu | 2026-05-21T00:22:51 | quick_cpu | quick | cpu | rf,xgb | cpu | 2903bab | processed-durian-features-v3-all-columns:50dd2ce06137 | group-aware-holdout-and-group-kfold-cv | XGBoost + SMOTE | 87.5 | 87.56 | 87.63 | 183.99 | False | - | Started from local web demo: Train nhanh CPU | experiments/run_history/summaries/20260521T001947_quick_2903bab_web-quick_cpu-summary.md |
| 20260521T002320_quick_2903bab_web-quick_gpu | 2026-05-21T00:26:13 | quick_gpu | quick | gpu | rf,xgb | cuda | 2903bab | processed-durian-features-v3-all-columns:50dd2ce06137 | group-aware-holdout-and-group-kfold-cv | XGBoost + SMOTE | 87.61 | 87.67 | 87.57 | 173.06 | False | - | Started from local web demo: Train nhanh GPU | experiments/run_history/summaries/20260521T002320_quick_2903bab_web-quick_gpu-summary.md |
| 20260520T231942_full_2903bab_web-full_cpu | 2026-05-20T23:46:00 | full_cpu | full | cpu | rf,svm,xgb | cpu | 2903bab | processed-durian-features-v3-all-columns:50dd2ce06137 | group-aware-holdout-and-group-kfold-cv | XGBoost + SMOTE | 87.5 | 87.56 | 87.63 | 1577.25 | True | - | Started from local web demo: Train full CPU | experiments/run_history/summaries/20260520T231942_full_2903bab_web-full_cpu-summary.md |
| 20260526T212433_full_52bce1c_web-full_gpu | 2026-05-26T21:52:11 | full_gpu | full | gpu | rf,svm,xgb | cuda | 52bce1c | processed-durian-features-v3-all-columns:50dd2ce06137 | group-aware-holdout-and-group-kfold-cv | XGBoost + SMOTE | 87.61 | 87.67 | 87.57 | 1657.83 | True | - | Started from local web demo: Train full GPU | experiments/run_history/summaries/20260526T212433_full_52bce1c_web-full_gpu-summary.md |

## Fastest Run Per Profile
Fastest selection excludes smoke/legacy runs with incomplete audit metadata.
| run_id | timestamp | train_profile | speed_mode | device_mode | selected_models | xgb_device | git_commit | dataset_signature | split_protocol | best_model | holdout_accuracy | holdout_f1_macro | cv_f1_macro_mean | runtime_seconds | report_grade | warnings | notes | summary_path |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 20260521T001947_quick_2903bab_web-quick_cpu | 2026-05-21T00:22:51 | quick_cpu | quick | cpu | rf,xgb | cpu | 2903bab | processed-durian-features-v3-all-columns:50dd2ce06137 | group-aware-holdout-and-group-kfold-cv | XGBoost + SMOTE | 87.5 | 87.56 | 87.63 | 183.99 | False | - | Started from local web demo: Train nhanh CPU | experiments/run_history/summaries/20260521T001947_quick_2903bab_web-quick_cpu-summary.md |
| 20260521T002320_quick_2903bab_web-quick_gpu | 2026-05-21T00:26:13 | quick_gpu | quick | gpu | rf,xgb | cuda | 2903bab | processed-durian-features-v3-all-columns:50dd2ce06137 | group-aware-holdout-and-group-kfold-cv | XGBoost + SMOTE | 87.61 | 87.67 | 87.57 | 173.06 | False | - | Started from local web demo: Train nhanh GPU | experiments/run_history/summaries/20260521T002320_quick_2903bab_web-quick_gpu-summary.md |
| 20260520T231942_full_2903bab_web-full_cpu | 2026-05-20T23:46:00 | full_cpu | full | cpu | rf,svm,xgb | cpu | 2903bab | processed-durian-features-v3-all-columns:50dd2ce06137 | group-aware-holdout-and-group-kfold-cv | XGBoost + SMOTE | 87.5 | 87.56 | 87.63 | 1577.25 | True | - | Started from local web demo: Train full CPU | experiments/run_history/summaries/20260520T231942_full_2903bab_web-full_cpu-summary.md |
| 20260520T234658_full_2903bab_web-full_gpu | 2026-05-21T00:13:08 | full_gpu | full | gpu | rf,svm,xgb | cuda | 2903bab | processed-durian-features-v3-all-columns:50dd2ce06137 | group-aware-holdout-and-group-kfold-cv | XGBoost + SMOTE | 87.61 | 87.67 | 87.57 | 1570.02 | True | - | Started from local web demo: Train full GPU | experiments/run_history/summaries/20260520T234658_full_2903bab_web-full_gpu-summary.md |

## Runtime Comparison
### Pair A: quick_cpu vs quick_gpu
- [contextual] Compare fast CPU vs fast GPU. runtime_seconds delta -10.93s. Not a confirmed improvement.
| run_id | timestamp | train_profile | speed_mode | device_mode | selected_models | xgb_device | git_commit | dataset_signature | split_protocol | best_model | holdout_accuracy | holdout_f1_macro | cv_f1_macro_mean | runtime_seconds | report_grade | warnings | notes | summary_path |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 20260521T001947_quick_2903bab_web-quick_cpu | 2026-05-21T00:22:51 | quick_cpu | quick | cpu | rf,xgb | cpu | 2903bab | processed-durian-features-v3-all-columns:50dd2ce06137 | group-aware-holdout-and-group-kfold-cv | XGBoost + SMOTE | 87.5 | 87.56 | 87.63 | 183.99 | False | - | Started from local web demo: Train nhanh CPU | experiments/run_history/summaries/20260521T001947_quick_2903bab_web-quick_cpu-summary.md |
| 20260521T002320_quick_2903bab_web-quick_gpu | 2026-05-21T00:26:13 | quick_gpu | quick | gpu | rf,xgb | cuda | 2903bab | processed-durian-features-v3-all-columns:50dd2ce06137 | group-aware-holdout-and-group-kfold-cv | XGBoost + SMOTE | 87.61 | 87.67 | 87.57 | 173.06 | False | - | Started from local web demo: Train nhanh GPU | experiments/run_history/summaries/20260521T002320_quick_2903bab_web-quick_gpu-summary.md |
### Pair B: full_cpu vs full_gpu
- [contextual] Compare full CPU vs full GPU. runtime_seconds delta +80.58s. Not a confirmed improvement.
| run_id | timestamp | train_profile | speed_mode | device_mode | selected_models | xgb_device | git_commit | dataset_signature | split_protocol | best_model | holdout_accuracy | holdout_f1_macro | cv_f1_macro_mean | runtime_seconds | report_grade | warnings | notes | summary_path |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 20260520T231942_full_2903bab_web-full_cpu | 2026-05-20T23:46:00 | full_cpu | full | cpu | rf,svm,xgb | cpu | 2903bab | processed-durian-features-v3-all-columns:50dd2ce06137 | group-aware-holdout-and-group-kfold-cv | XGBoost + SMOTE | 87.5 | 87.56 | 87.63 | 1577.25 | True | - | Started from local web demo: Train full CPU | experiments/run_history/summaries/20260520T231942_full_2903bab_web-full_cpu-summary.md |
| 20260526T212433_full_52bce1c_web-full_gpu | 2026-05-26T21:52:11 | full_gpu | full | gpu | rf,svm,xgb | cuda | 52bce1c | processed-durian-features-v3-all-columns:50dd2ce06137 | group-aware-holdout-and-group-kfold-cv | XGBoost + SMOTE | 87.61 | 87.67 | 87.57 | 1657.83 | True | - | Started from local web demo: Train full GPU | experiments/run_history/summaries/20260526T212433_full_52bce1c_web-full_gpu-summary.md |
### Pair C: quick_gpu vs full_gpu
- [contextual] Check whether quick GPU is consistent with full GPU. runtime_seconds delta +1484.77s. Not a confirmed improvement.
| run_id | timestamp | train_profile | speed_mode | device_mode | selected_models | xgb_device | git_commit | dataset_signature | split_protocol | best_model | holdout_accuracy | holdout_f1_macro | cv_f1_macro_mean | runtime_seconds | report_grade | warnings | notes | summary_path |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 20260521T002320_quick_2903bab_web-quick_gpu | 2026-05-21T00:26:13 | quick_gpu | quick | gpu | rf,xgb | cuda | 2903bab | processed-durian-features-v3-all-columns:50dd2ce06137 | group-aware-holdout-and-group-kfold-cv | XGBoost + SMOTE | 87.61 | 87.67 | 87.57 | 173.06 | False | - | Started from local web demo: Train nhanh GPU | experiments/run_history/summaries/20260521T002320_quick_2903bab_web-quick_gpu-summary.md |
| 20260526T212433_full_52bce1c_web-full_gpu | 2026-05-26T21:52:11 | full_gpu | full | gpu | rf,svm,xgb | cuda | 52bce1c | processed-durian-features-v3-all-columns:50dd2ce06137 | group-aware-holdout-and-group-kfold-cv | XGBoost + SMOTE | 87.61 | 87.67 | 87.57 | 1657.83 | True | - | Started from local web demo: Train full GPU | experiments/run_history/summaries/20260526T212433_full_52bce1c_web-full_gpu-summary.md |
### Pair D: quick_cpu vs full_cpu
- [contextual] Check whether quick CPU is consistent with full CPU. runtime_seconds delta +1393.26s. Not a confirmed improvement.
| run_id | timestamp | train_profile | speed_mode | device_mode | selected_models | xgb_device | git_commit | dataset_signature | split_protocol | best_model | holdout_accuracy | holdout_f1_macro | cv_f1_macro_mean | runtime_seconds | report_grade | warnings | notes | summary_path |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 20260521T001947_quick_2903bab_web-quick_cpu | 2026-05-21T00:22:51 | quick_cpu | quick | cpu | rf,xgb | cpu | 2903bab | processed-durian-features-v3-all-columns:50dd2ce06137 | group-aware-holdout-and-group-kfold-cv | XGBoost + SMOTE | 87.5 | 87.56 | 87.63 | 183.99 | False | - | Started from local web demo: Train nhanh CPU | experiments/run_history/summaries/20260521T001947_quick_2903bab_web-quick_cpu-summary.md |
| 20260520T231942_full_2903bab_web-full_cpu | 2026-05-20T23:46:00 | full_cpu | full | cpu | rf,svm,xgb | cpu | 2903bab | processed-durian-features-v3-all-columns:50dd2ce06137 | group-aware-holdout-and-group-kfold-cv | XGBoost + SMOTE | 87.5 | 87.56 | 87.63 | 1577.25 | True | - | Started from local web demo: Train full CPU | experiments/run_history/summaries/20260520T231942_full_2903bab_web-full_cpu-summary.md |

## Metric Comparison
### Pair A: quick_cpu vs quick_gpu
- [contextual] Compare fast CPU vs fast GPU. holdout_f1_macro delta +0.11. Not a confirmed improvement.
| run_id | timestamp | train_profile | speed_mode | device_mode | selected_models | xgb_device | git_commit | dataset_signature | split_protocol | best_model | holdout_accuracy | holdout_f1_macro | cv_f1_macro_mean | runtime_seconds | report_grade | warnings | notes | summary_path |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 20260521T001947_quick_2903bab_web-quick_cpu | 2026-05-21T00:22:51 | quick_cpu | quick | cpu | rf,xgb | cpu | 2903bab | processed-durian-features-v3-all-columns:50dd2ce06137 | group-aware-holdout-and-group-kfold-cv | XGBoost + SMOTE | 87.5 | 87.56 | 87.63 | 183.99 | False | - | Started from local web demo: Train nhanh CPU | experiments/run_history/summaries/20260521T001947_quick_2903bab_web-quick_cpu-summary.md |
| 20260521T002320_quick_2903bab_web-quick_gpu | 2026-05-21T00:26:13 | quick_gpu | quick | gpu | rf,xgb | cuda | 2903bab | processed-durian-features-v3-all-columns:50dd2ce06137 | group-aware-holdout-and-group-kfold-cv | XGBoost + SMOTE | 87.61 | 87.67 | 87.57 | 173.06 | False | - | Started from local web demo: Train nhanh GPU | experiments/run_history/summaries/20260521T002320_quick_2903bab_web-quick_gpu-summary.md |
### Pair B: full_cpu vs full_gpu
- [contextual] Compare full CPU vs full GPU. holdout_f1_macro delta +0.11. Not a confirmed improvement.
| run_id | timestamp | train_profile | speed_mode | device_mode | selected_models | xgb_device | git_commit | dataset_signature | split_protocol | best_model | holdout_accuracy | holdout_f1_macro | cv_f1_macro_mean | runtime_seconds | report_grade | warnings | notes | summary_path |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 20260520T231942_full_2903bab_web-full_cpu | 2026-05-20T23:46:00 | full_cpu | full | cpu | rf,svm,xgb | cpu | 2903bab | processed-durian-features-v3-all-columns:50dd2ce06137 | group-aware-holdout-and-group-kfold-cv | XGBoost + SMOTE | 87.5 | 87.56 | 87.63 | 1577.25 | True | - | Started from local web demo: Train full CPU | experiments/run_history/summaries/20260520T231942_full_2903bab_web-full_cpu-summary.md |
| 20260526T212433_full_52bce1c_web-full_gpu | 2026-05-26T21:52:11 | full_gpu | full | gpu | rf,svm,xgb | cuda | 52bce1c | processed-durian-features-v3-all-columns:50dd2ce06137 | group-aware-holdout-and-group-kfold-cv | XGBoost + SMOTE | 87.61 | 87.67 | 87.57 | 1657.83 | True | - | Started from local web demo: Train full GPU | experiments/run_history/summaries/20260526T212433_full_52bce1c_web-full_gpu-summary.md |
### Pair C: quick_gpu vs full_gpu
- [contextual] Check whether quick GPU is consistent with full GPU. holdout_f1_macro delta +0. Not a confirmed improvement.
| run_id | timestamp | train_profile | speed_mode | device_mode | selected_models | xgb_device | git_commit | dataset_signature | split_protocol | best_model | holdout_accuracy | holdout_f1_macro | cv_f1_macro_mean | runtime_seconds | report_grade | warnings | notes | summary_path |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 20260521T002320_quick_2903bab_web-quick_gpu | 2026-05-21T00:26:13 | quick_gpu | quick | gpu | rf,xgb | cuda | 2903bab | processed-durian-features-v3-all-columns:50dd2ce06137 | group-aware-holdout-and-group-kfold-cv | XGBoost + SMOTE | 87.61 | 87.67 | 87.57 | 173.06 | False | - | Started from local web demo: Train nhanh GPU | experiments/run_history/summaries/20260521T002320_quick_2903bab_web-quick_gpu-summary.md |
| 20260526T212433_full_52bce1c_web-full_gpu | 2026-05-26T21:52:11 | full_gpu | full | gpu | rf,svm,xgb | cuda | 52bce1c | processed-durian-features-v3-all-columns:50dd2ce06137 | group-aware-holdout-and-group-kfold-cv | XGBoost + SMOTE | 87.61 | 87.67 | 87.57 | 1657.83 | True | - | Started from local web demo: Train full GPU | experiments/run_history/summaries/20260526T212433_full_52bce1c_web-full_gpu-summary.md |
### Pair D: quick_cpu vs full_cpu
- [contextual] Check whether quick CPU is consistent with full CPU. holdout_f1_macro delta +0. Not a confirmed improvement.
| run_id | timestamp | train_profile | speed_mode | device_mode | selected_models | xgb_device | git_commit | dataset_signature | split_protocol | best_model | holdout_accuracy | holdout_f1_macro | cv_f1_macro_mean | runtime_seconds | report_grade | warnings | notes | summary_path |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 20260521T001947_quick_2903bab_web-quick_cpu | 2026-05-21T00:22:51 | quick_cpu | quick | cpu | rf,xgb | cpu | 2903bab | processed-durian-features-v3-all-columns:50dd2ce06137 | group-aware-holdout-and-group-kfold-cv | XGBoost + SMOTE | 87.5 | 87.56 | 87.63 | 183.99 | False | - | Started from local web demo: Train nhanh CPU | experiments/run_history/summaries/20260521T001947_quick_2903bab_web-quick_cpu-summary.md |
| 20260520T231942_full_2903bab_web-full_cpu | 2026-05-20T23:46:00 | full_cpu | full | cpu | rf,svm,xgb | cpu | 2903bab | processed-durian-features-v3-all-columns:50dd2ce06137 | group-aware-holdout-and-group-kfold-cv | XGBoost + SMOTE | 87.5 | 87.56 | 87.63 | 1577.25 | True | - | Started from local web demo: Train full CPU | experiments/run_history/summaries/20260520T231942_full_2903bab_web-full_cpu-summary.md |

## Strict Comparisons
### quick_cpu
- [strict] Latest strict comparable pair. Metric delta +0; runtime delta -50.96s.
| run_id | timestamp | train_profile | speed_mode | device_mode | selected_models | xgb_device | git_commit | dataset_signature | split_protocol | best_model | holdout_accuracy | holdout_f1_macro | cv_f1_macro_mean | runtime_seconds | report_grade | warnings | notes | summary_path |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 20260520T230903_quick_2903bab_web-quick_cpu | 2026-05-20T23:12:58 | quick_cpu | quick | cpu | rf,xgb | cpu | 2903bab | processed-durian-features-v3-all-columns:50dd2ce06137 | group-aware-holdout-and-group-kfold-cv | XGBoost + SMOTE | 87.5 | 87.56 | 87.63 | 234.95 | False | - | Started from local web demo: Train nhanh CPU | experiments/run_history/summaries/20260520T230903_quick_2903bab_web-quick_cpu-summary.md |
| 20260521T001947_quick_2903bab_web-quick_cpu | 2026-05-21T00:22:51 | quick_cpu | quick | cpu | rf,xgb | cpu | 2903bab | processed-durian-features-v3-all-columns:50dd2ce06137 | group-aware-holdout-and-group-kfold-cv | XGBoost + SMOTE | 87.5 | 87.56 | 87.63 | 183.99 | False | - | Started from local web demo: Train nhanh CPU | experiments/run_history/summaries/20260521T001947_quick_2903bab_web-quick_cpu-summary.md |
### quick_gpu
- [strict] Latest strict comparable pair. Metric delta +0; runtime delta -26.66s.
| run_id | timestamp | train_profile | speed_mode | device_mode | selected_models | xgb_device | git_commit | dataset_signature | split_protocol | best_model | holdout_accuracy | holdout_f1_macro | cv_f1_macro_mean | runtime_seconds | report_grade | warnings | notes | summary_path |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 20260520T231404_quick_2903bab_web-quick_gpu | 2026-05-20T23:17:24 | quick_gpu | quick | gpu | rf,xgb | cuda | 2903bab | processed-durian-features-v3-all-columns:50dd2ce06137 | group-aware-holdout-and-group-kfold-cv | XGBoost + SMOTE | 87.61 | 87.67 | 87.57 | 199.72 | False | - | Started from local web demo: Train nhanh GPU | experiments/run_history/summaries/20260520T231404_quick_2903bab_web-quick_gpu-summary.md |
| 20260521T002320_quick_2903bab_web-quick_gpu | 2026-05-21T00:26:13 | quick_gpu | quick | gpu | rf,xgb | cuda | 2903bab | processed-durian-features-v3-all-columns:50dd2ce06137 | group-aware-holdout-and-group-kfold-cv | XGBoost + SMOTE | 87.61 | 87.67 | 87.57 | 173.06 | False | - | Started from local web demo: Train nhanh GPU | experiments/run_history/summaries/20260521T002320_quick_2903bab_web-quick_gpu-summary.md |
### full_cpu
-
### full_gpu
- [strict] Latest strict comparable pair. Metric delta +0; runtime delta -235.97s.
| run_id | timestamp | train_profile | speed_mode | device_mode | selected_models | xgb_device | git_commit | dataset_signature | split_protocol | best_model | holdout_accuracy | holdout_f1_macro | cv_f1_macro_mean | runtime_seconds | report_grade | warnings | notes | summary_path |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 20260526T205146_full_52bce1c_web-full_gpu | 2026-05-26T21:23:20 | full_gpu | full | gpu | rf,svm,xgb | cuda | 52bce1c | processed-durian-features-v3-all-columns:50dd2ce06137 | group-aware-holdout-and-group-kfold-cv | XGBoost + SMOTE | 87.61 | 87.67 | 87.57 | 1893.8 | True | - | Started from local web demo: Train full GPU | experiments/run_history/summaries/20260526T205146_full_52bce1c_web-full_gpu-summary.md |
| 20260526T212433_full_52bce1c_web-full_gpu | 2026-05-26T21:52:11 | full_gpu | full | gpu | rf,svm,xgb | cuda | 52bce1c | processed-durian-features-v3-all-columns:50dd2ce06137 | group-aware-holdout-and-group-kfold-cv | XGBoost + SMOTE | 87.61 | 87.67 | 87.57 | 1657.83 | True | - | Started from local web demo: Train full GPU | experiments/run_history/summaries/20260526T212433_full_52bce1c_web-full_gpu-summary.md |

## Contextual Cross-Profile Comparisons
### Pair A: quick_cpu vs quick_gpu
- [contextual] Compare fast CPU vs fast GPU. holdout_f1_macro delta +0.11; runtime_seconds delta -10.93s. Not a confirmed improvement.
| run_id | timestamp | train_profile | speed_mode | device_mode | selected_models | xgb_device | git_commit | dataset_signature | split_protocol | best_model | holdout_accuracy | holdout_f1_macro | cv_f1_macro_mean | runtime_seconds | report_grade | warnings | notes | summary_path |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 20260521T001947_quick_2903bab_web-quick_cpu | 2026-05-21T00:22:51 | quick_cpu | quick | cpu | rf,xgb | cpu | 2903bab | processed-durian-features-v3-all-columns:50dd2ce06137 | group-aware-holdout-and-group-kfold-cv | XGBoost + SMOTE | 87.5 | 87.56 | 87.63 | 183.99 | False | - | Started from local web demo: Train nhanh CPU | experiments/run_history/summaries/20260521T001947_quick_2903bab_web-quick_cpu-summary.md |
| 20260521T002320_quick_2903bab_web-quick_gpu | 2026-05-21T00:26:13 | quick_gpu | quick | gpu | rf,xgb | cuda | 2903bab | processed-durian-features-v3-all-columns:50dd2ce06137 | group-aware-holdout-and-group-kfold-cv | XGBoost + SMOTE | 87.61 | 87.67 | 87.57 | 173.06 | False | - | Started from local web demo: Train nhanh GPU | experiments/run_history/summaries/20260521T002320_quick_2903bab_web-quick_gpu-summary.md |
### Pair B: full_cpu vs full_gpu
- [contextual] Compare full CPU vs full GPU. holdout_f1_macro delta +0.11; runtime_seconds delta +80.58s. Not a confirmed improvement.
| run_id | timestamp | train_profile | speed_mode | device_mode | selected_models | xgb_device | git_commit | dataset_signature | split_protocol | best_model | holdout_accuracy | holdout_f1_macro | cv_f1_macro_mean | runtime_seconds | report_grade | warnings | notes | summary_path |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 20260520T231942_full_2903bab_web-full_cpu | 2026-05-20T23:46:00 | full_cpu | full | cpu | rf,svm,xgb | cpu | 2903bab | processed-durian-features-v3-all-columns:50dd2ce06137 | group-aware-holdout-and-group-kfold-cv | XGBoost + SMOTE | 87.5 | 87.56 | 87.63 | 1577.25 | True | - | Started from local web demo: Train full CPU | experiments/run_history/summaries/20260520T231942_full_2903bab_web-full_cpu-summary.md |
| 20260526T212433_full_52bce1c_web-full_gpu | 2026-05-26T21:52:11 | full_gpu | full | gpu | rf,svm,xgb | cuda | 52bce1c | processed-durian-features-v3-all-columns:50dd2ce06137 | group-aware-holdout-and-group-kfold-cv | XGBoost + SMOTE | 87.61 | 87.67 | 87.57 | 1657.83 | True | - | Started from local web demo: Train full GPU | experiments/run_history/summaries/20260526T212433_full_52bce1c_web-full_gpu-summary.md |
### Pair C: quick_gpu vs full_gpu
- [contextual] Check whether quick GPU is consistent with full GPU. holdout_f1_macro delta +0; runtime_seconds delta +1484.77s. Not a confirmed improvement.
| run_id | timestamp | train_profile | speed_mode | device_mode | selected_models | xgb_device | git_commit | dataset_signature | split_protocol | best_model | holdout_accuracy | holdout_f1_macro | cv_f1_macro_mean | runtime_seconds | report_grade | warnings | notes | summary_path |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 20260521T002320_quick_2903bab_web-quick_gpu | 2026-05-21T00:26:13 | quick_gpu | quick | gpu | rf,xgb | cuda | 2903bab | processed-durian-features-v3-all-columns:50dd2ce06137 | group-aware-holdout-and-group-kfold-cv | XGBoost + SMOTE | 87.61 | 87.67 | 87.57 | 173.06 | False | - | Started from local web demo: Train nhanh GPU | experiments/run_history/summaries/20260521T002320_quick_2903bab_web-quick_gpu-summary.md |
| 20260526T212433_full_52bce1c_web-full_gpu | 2026-05-26T21:52:11 | full_gpu | full | gpu | rf,svm,xgb | cuda | 52bce1c | processed-durian-features-v3-all-columns:50dd2ce06137 | group-aware-holdout-and-group-kfold-cv | XGBoost + SMOTE | 87.61 | 87.67 | 87.57 | 1657.83 | True | - | Started from local web demo: Train full GPU | experiments/run_history/summaries/20260526T212433_full_52bce1c_web-full_gpu-summary.md |
### Pair D: quick_cpu vs full_cpu
- [contextual] Check whether quick CPU is consistent with full CPU. holdout_f1_macro delta +0; runtime_seconds delta +1393.26s. Not a confirmed improvement.
| run_id | timestamp | train_profile | speed_mode | device_mode | selected_models | xgb_device | git_commit | dataset_signature | split_protocol | best_model | holdout_accuracy | holdout_f1_macro | cv_f1_macro_mean | runtime_seconds | report_grade | warnings | notes | summary_path |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 20260521T001947_quick_2903bab_web-quick_cpu | 2026-05-21T00:22:51 | quick_cpu | quick | cpu | rf,xgb | cpu | 2903bab | processed-durian-features-v3-all-columns:50dd2ce06137 | group-aware-holdout-and-group-kfold-cv | XGBoost + SMOTE | 87.5 | 87.56 | 87.63 | 183.99 | False | - | Started from local web demo: Train nhanh CPU | experiments/run_history/summaries/20260521T001947_quick_2903bab_web-quick_cpu-summary.md |
| 20260520T231942_full_2903bab_web-full_cpu | 2026-05-20T23:46:00 | full_cpu | full | cpu | rf,svm,xgb | cpu | 2903bab | processed-durian-features-v3-all-columns:50dd2ce06137 | group-aware-holdout-and-group-kfold-cv | XGBoost + SMOTE | 87.5 | 87.56 | 87.63 | 1577.25 | True | - | Started from local web demo: Train full CPU | experiments/run_history/summaries/20260520T231942_full_2903bab_web-full_cpu-summary.md |

## Anomaly Warnings
- `missing_split_protocol`: 20260512T020016_quick_3a4034e_web-quick-cpu: missing split_protocol.
- `missing_split_protocol`: 20260512T015622_quick_3a4034e_web-quick-cuda: missing split_protocol.
- `missing_split_protocol`: 20260512T012012_full_3a4034e_web-full-cuda: missing split_protocol.
- `missing_split_protocol`: 20260511T192113_quick_be1cba0_web-quick-cuda: missing split_protocol.
- `missing_split_protocol`: 20260511T191014_quick_be1cba0_web-quick-cuda: missing split_protocol.
- `missing_split_protocol`: 20260511T183723_full_c730511_smoke-full: missing split_protocol.
- `missing_split_protocol`: 20260511T183701_quick_c730511_smoke-quick: missing split_protocol.
- `gpu_slower_than_cpu`: CPU profile full_cpu run_id 20260520T231942_full_2903bab_web-full_cpu runtime 1577.25s; GPU profile full_gpu run_id 20260526T212433_full_52bce1c_web-full_gpu runtime 1657.83s; runtime delta +80.58s.

## Report-Grade Candidates
| run_id | timestamp | train_profile | speed_mode | device_mode | selected_models | xgb_device | git_commit | dataset_signature | split_protocol | best_model | holdout_accuracy | holdout_f1_macro | cv_f1_macro_mean | runtime_seconds | report_grade | warnings | notes | summary_path |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 20260520T231942_full_2903bab_web-full_cpu | 2026-05-20T23:46:00 | full_cpu | full | cpu | rf,svm,xgb | cpu | 2903bab | processed-durian-features-v3-all-columns:50dd2ce06137 | group-aware-holdout-and-group-kfold-cv | XGBoost + SMOTE | 87.5 | 87.56 | 87.63 | 1577.25 | True | - | Started from local web demo: Train full CPU | experiments/run_history/summaries/20260520T231942_full_2903bab_web-full_cpu-summary.md |
| 20260526T212433_full_52bce1c_web-full_gpu | 2026-05-26T21:52:11 | full_gpu | full | gpu | rf,svm,xgb | cuda | 52bce1c | processed-durian-features-v3-all-columns:50dd2ce06137 | group-aware-holdout-and-group-kfold-cv | XGBoost + SMOTE | 87.61 | 87.67 | 87.57 | 1657.83 | True | - | Started from local web demo: Train full GPU | experiments/run_history/summaries/20260526T212433_full_52bce1c_web-full_gpu-summary.md |

## Notes for Academic Report
- Treat strict comparisons as the only confirmed like-for-like evidence.
- Treat contextual comparisons as descriptive checks only, not confirmed claims.
- Old smoke/legacy anomaly warnings with incomplete audit metadata should not be interpreted as failures of the new 2903bab web training runs.
- Investigate anomalies before quoting metrics in the academic report.

## Next Recommended Experiments
- Repeat report-grade candidates to confirm stability.
