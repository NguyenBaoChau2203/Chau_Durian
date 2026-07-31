# Current Status — updated 2026-05-11

## Executive Summary

The project is now in a **Ready with caveats** state for a progress/demo report. The local web demo, run history, report-grade policy, recent-run comparison, and Markdown export are all implemented and pushed to `origin/main`.

Latest synced commit:

```text
1ad8bee feat: polish run history dashboard and exports
```

Git state at the end of the P0/P1/P2 work was clean and synced:

```text
main...origin/main
```

## Current Readiness

- Demo readiness: ready for local demo.
- Academic/report readiness: ready for progress reporting with caveats.
- Final thesis/report conclusion: not final yet because no full run has been explicitly promoted to `report-grade`.
- Key caveat: the current `87.67%` holdout F1-macro result comes from quick GPU runs, not from a full report-grade run.

## Latest Important Runs

Two recent quick GPU runs from the local web demo are the main current evidence for reproducibility/sanity checking:

| Run ID | Mode | Commit | Best model | Holdout F1-macro | Runtime | Report-grade |
|---|---|---|---|---:|---:|---|
| `20260511T191014_quick_be1cba0_web-quick-cuda` | quick | `be1cba0` | XGBoost + SMOTE | `87.67%` | `211.85s` | `False` |
| `20260511T192113_quick_be1cba0_web-quick-cuda` | quick | `be1cba0` | XGBoost + SMOTE | `87.67%` | `195.18s` | `False` |

Interpretation:

- The two quick GPU runs match on metric, dataset signature, model, and protocol.
- The second run is faster by about `16.67s`.
- This is a good reproducibility/demo signal, but not final report-grade evidence.

## Report-Grade Policy

A run should only be treated as `report-grade` when it is a full protocol run with enough audit trail:

- full run mode/protocol
- dataset checksum/signature recorded
- git commit recorded
- command/config recorded
- group-aware split protocol recorded
- train/test group overlap checked
- preprocessing and SMOTE inside the training pipeline
- evaluation artifacts available
- warnings resolved or explicitly explained
- run history/index/summary explicitly mark report-grade status

Quick runs are useful for demo/sanity checking, but should not be presented as final conclusions. Smoke runs are plumbing checks only.

## Leakage Guardrails Currently Documented

The current training/evaluation story should be explained as guardrails, not as an absolute zero-risk proof:

- Feature whitelist excludes metadata from `X`.
- Group-aware CV/holdout reduces group leakage.
- Holdout split checks train/test group overlap.
- StandardScaler/preprocessing lives inside the model pipeline.
- SMOTE is wrapped inside the training pipeline, so oversampling happens inside training folds.
- Metadata/source/group/window columns are not treated as acoustic features.

Recommended wording: “The pipeline has guardrails against common leakage paths.” Do not claim “leakage is impossible.”

## OpenSpec Change: `review-model-and-demo-readiness`

P0/P1/P2 have been completed or intentionally deferred as follows.

### P0 Completed

Purpose: lock the minimum defenses before a report/demo.

Completed items:

- clarified report-grade policy
- documented quick/full/smoke/report-grade differences
- documented leakage guardrails
- updated web local wording so quick runs are not mistaken for final evidence
- updated docs and OpenSpec tasks

Commit:

```text
8807656 docs: clarify report-grade demo readiness
```

### P1 Completed

Purpose: make recent runs easier to compare and export for slides/report notes.

Completed items:

- recent run comparison panel
- summary/export support
- warning that quick GPU `87.67%` is not report-grade
- comparison of the two latest quick GPU runs

Commit:

```text
bf4852d feat: add run comparison and report summary export
```

Deferred P1 items:

- deeper historical backfill
- longer explanation for why XGBoost + SMOTE is outperforming Random Forest + SMOTE

### P2 Completed

Purpose: polish/demo utility, not required for core report validity.

Completed items:

- lightweight run-history dashboard in `tools/local_demo_app.py`
- filter for all/quick/full/report-grade runs
- summary links from the dashboard
- metadata-only Markdown export script: `tools/export_run_history_report.py`
- generated report snapshot: `reports/run_history_report.md`
- `load_run_history()` hydration from per-run `run.json` for older index rows
- fixed local demo import path issue for `src.utils.run_history`
- removed dynamic export timestamp to avoid unnecessary Git dirty state
- updated docs and OpenSpec tasks

Commit:

```text
1ad8bee feat: polish run history dashboard and exports
```

Deferred P2 items:

- multi-seed/repeated-split comparison
- PDF export
- versioned model artifacts per run

Reason for deferral: these are useful long-term but too expensive/risky before the current report checkpoint.

## Local Web Demo

Main file:

```text
tools/local_demo_app.py
```

Run command:

```powershell
python tools/local_demo_app.py --port 8765
```

Open:

```text
http://127.0.0.1:8765
```

Current web capabilities:

- run/report buttons for quick/full CPU/GPU flows
- warning bands for quick/non-report-grade state
- recent run comparison
- run-history dashboard with filter
- links to run summaries/exports
- explanation that this is a local demo/audit tool, not production software

Last smoke check performed during P2:

- `/` returned HTTP 200
- `/api/status` returned HTTP 200
- dashboard data loaded
- comparison data loaded

## Report Export

Main script:

```text
tools/export_run_history_report.py
```

Command:

```powershell
python tools/export_run_history_report.py --output reports/run_history_report.md
```

Current export includes:

- run id
- mode
- git commit
- best model
- primary metric
- holdout F1
- runtime
- report-grade status
- dataset signature
- non-report-grade warning when applicable
- latest-pair comparison

The export is metadata-only and does not read raw signal samples or raw CSV rows.

## Validation Recently Run

Latest P2 checks passed:

- `openspec validate --changes review-model-and-demo-readiness`
- Python syntax check with `ast.parse`
- export report generation
- two quick GPU run hydration check
- local web `/` and `/api/status` smoke check
- Git status clean after push

## Data / Artifact Caveat

No new raw data/archive/model-heavy artifact was added by P2. However, this repository already tracks some large CSV files from earlier history. Do not claim the repo is fully lightweight. The correct statement is:

> The project now has artifact-storage policy, artifact cataloging, and run-history/export structure to manage heavy data more deliberately going forward.

## What To Say In The Report

Good short story:

- The project now has a reproducible run-history workflow.
- Two quick GPU runs reproduced the same holdout F1-macro: `87.67%`.
- The result is promising but still quick/demo, not report-grade.
- Leakage risks are handled with guardrails: feature whitelist, group-aware split, pipeline preprocessing, and SMOTE inside folds.
- The web local app is a demo/audit interface for explaining the pipeline and results.

Avoid saying:

- “The model is perfect.”
- “Leakage is impossible.”
- “87.67% is the final report result.”
- “The local web app is production-ready.”
- “The repository has no large data.”

## Next Recommended Work

1. Run one full report-grade candidate with complete audit trail.
2. Backfill any important historical runs that should appear in the unified index.
3. Add a concise explanation for why XGBoost + SMOTE beats RF + SMOTE on the current feature set.
4. Consider multi-seed or repeated-split evaluation after the report checkpoint.
5. Consider versioned model artifacts in a separate OpenSpec change.

---
# 📍 Trạng thái hiện tại — Cập nhật lần cuối: 2026-05-10

## Đang ở phase nào?

- ✅ **v1** — Baseline Random Forest kế thừa.
- ✅ **v2** — XGBoost + SMOTE + Multi-level DWT kế thừa.
- 🟨 **v3/v4** — Đang triển khai cải tiến: đã phân tích rủi ro, đã lập docs kế hoạch, đã kiểm kê CSV thô v3, đã tạo pipeline feature v3 đọc toàn bộ cột, đã chạy v4 signal-normalization ablation và v4 signal-quality/clipping ablation bằng group-level CV.

## Bối cảnh quan trọng

- Các file `.docx` và `.pptx` trong `reports/` và `references/` là tài liệu của người làm trước, dùng để tham khảo cách trình bày/tổng quan.
- Hướng hiện tại là cải tiến lại pipeline dữ liệu và đánh giá mô hình để kết quả đáng tin cậy hơn.
- Không dùng accuracy cũ làm kết luận cuối nếu chưa tái lập bằng pipeline mới.

## Dữ liệu và pipeline hiện tại

- Dữ liệu thô đang nằm ở `data/raw/[unripe|ripe|mid_ripe]/`.
- Báo cáo kiểm kê dữ liệu thô v3: `data/Processed/raw_inventory_v3.csv`.
- File feature v2 kế thừa: `data/Processed/durian_features_advanced.csv`.
- File feature v3 đọc toàn bộ cột: `data/Processed/durian_features_v3_all_columns.csv`.
- Model hiện tại: `models/best_durian_model_advanced.pkl`.
- Metadata/model kế thừa chưa đồng bộ với feature v3, nên không dùng làm nguồn kết luận duy nhất:
  - `models/training_metadata.json` ghi 1728 mẫu cho pipeline cũ.
  - `experiments/v2_advanced_xgboost/training_metadata.json` ghi 672 mẫu cho experiment v2.
  - Feature v3 hiện tại có `52320` dòng và phải được diễn giải qua snapshot/metadata v3/v4.

## Kết quả kiểm kê raw v3

- Toàn bộ 11 CSV trong `data/raw/[unripe|ripe|mid_ripe]/` khớp giả định mỗi cột là một tín hiệu.
- Mỗi file có 2 dòng metadata, dòng 3 là nhãn `U`/`R`/`M`, và 198000 dòng mẫu tín hiệu.
- Tổng số tín hiệu thực tế: 545.
- Tổng số window 2048 không chồng lấn có thể tạo: 52320.
- Tổng số mẫu clipping tại `-32768`/`32767`: 1592480.
- Tỷ lệ clipping toàn bộ dữ liệu: khoảng `0.014757`.
- Theo lớp:
  - `unripe`: 4 file, 180 tín hiệu, 17280 window, 71394 mẫu clipping.
  - `ripe`: 3 file, 180 tín hiệu, 17280 window, 923379 mẫu clipping.
  - `mid_ripe`: 4 file, 185 tín hiệu, 17760 window, 597707 mẫu clipping.

## Phát hiện rủi ro và trạng thái xử lý

1. ✅ CSV thô có nhiều cột tín hiệu: Đã khắc phục bằng pipeline v3 (`extract_features_v3_all_columns.py`) đọc toàn bộ cột.
2. ✅ Rủi ro leakage giữa các window cùng signal đã được giảm bằng Group-aware CV và Group-aware 20% Holdout theo `group_id` hiện tại; không được diễn giải là leakage-free hoặc fruit-level split.
3. 🟨 Feature quan trọng nghiêng về năng lượng: Đã lượng hóa qua ablation v4, cần thận trọng khi diễn giải.
4. ✅ Clipping: Đã lượng hóa qua ablation v4, đã thêm kiểm tra và loại bỏ window lỗi.
5. ✅ Metadata Leakage: Đã khắc phục bằng Feature Whitelisting (chỉ lấy `Raw_`, `L1_`, `L2_`, `L3_`).
6. ✅ Mismatch nhãn: Đã chuẩn hóa toàn bộ sang `label` (viết thường).
7. ✅ Kiểm tra dữ liệu: Đã thêm fail-fast validation cho `NaN` và `Inf`.

## Docs đã tạo cho giai đoạn cải tiến

- `docs/README.md`
- `docs/risk-mitigation-plan.md`
- `docs/v3-implementation-checklist.md`
- `docs/experiment-protocol.md`
- `docs/data-collection-protocol.md`

## Pipeline feature v3 đã tạo

- Script mới: `src/features/extract_features_v3_all_columns.py`.
- Output mới: `data/Processed/durian_features_v3_all_columns.csv`.
- Feature file có `52320` dòng và `79` cột: `10` metadata + `69` feature hiện tại.
- Metadata theo window gồm `source_file`, `source_column`, `raw_label`, `label`, `window_id`, `start_sample`, `end_sample`, `group_id`, `clip_count`, `clip_ratio`.
- Số `group_id` duy nhất: `545`, khớp tổng số tín hiệu/cột.
- Kiểm tra sau trích xuất: không có missing, infinite, duplicate toàn dòng hoặc duplicate theo `source_file + source_column + window_id`.
- Phân bố nhãn:
  - `label 0` / `U` / `unripe`: `17280` window.
  - `label 1` / `R` / `ripe`: `17280` window.
  - `label 2` / `M` / `mid_ripe`: `17760` window.

## Nền tảng metadata cho test độc lập theo trái/source

- Template metadata nguồn mới: `data/Processed/source_metadata_template.csv`.
- Template có `545` dòng, mỗi dòng là một source hiện tại theo `source_file + source_column`; số group duy nhất cũng là `545`.
- Các cột `fruit_id`, `durian_variety`, `label_status`, `collection_date`, `device`, `tap_position`, `tap_count`, `tapper`, `collection_conditions`, `collection_session_id` và `notes` đang để trống vì dữ liệu hiện tại không có thông tin thật để điền. Không tự bịa `fruit_id`.
- Protocol thu dữ liệu mới: `docs/data-collection-protocol.md`.
- Script v3 `src/features/extract_features_v3_all_columns.py` đã nhận thêm `--source-metadata`. Khi metadata ngoài có `fruit_id`, script dùng `fruit_id` làm `group_id`; nếu thiếu `fruit_id`, script fallback về `source_file + source_column`.
- Mặc định `--source-metadata` chỉ ảnh hưởng cách tạo `group_id`, không tự thêm metadata ngoài vào feature CSV để giữ schema 69 feature tương thích với các script v4 hiện tại. Nếu cần ghi kèm metadata thu mẫu vào feature CSV, dùng thêm `--include-source-metadata-columns`.
- Hạn chế hiện tại vẫn còn: group tạm `source_file + source_column` chỉ chống leakage giữa window cùng source, chưa thay thế được independent fruit-level test.

## Kết quả thí nghiệm v4: signal normalization ablation

- Thư mục mới: `experiments/v4_signal_normalization_ablation/`.
- Script mới: `experiments/v4_signal_normalization_ablation/run_signal_normalization_ablation.py`.
- Mục tiêu: kiểm tra rủi ro mô hình học nhầm âm lượng, lực gõ, gain hoặc biên độ thay vì độ chín.
- Đánh giá chính: group-level 5-fold CV bằng `StratifiedGroupKFold` theo `group_id = source_file + source_column`.
- Model dùng cho ablation: `RandomForestClassifier` với `class_weight="balanced"`.
- Metadata như `source_file`, `source_column`, `group_id`, `clip_count`, `clip_ratio` không đưa vào `X`.
- Không sửa dữ liệu thô và không ghi đè kết quả v3.

Metric chính (`F1-macro mean` trên group-level CV):

| Cấu hình | F1-macro mean | Accuracy mean | Chênh F1 so với gốc |
|---|---:|---:|---:|
| Feature gốc đầy đủ | `0.8409` | `0.8412` | `+0.0000` |
| Remove DC trước khi trích feature | `0.8401` | `0.8404` | `-0.0008` |
| RMS normalization trước khi trích feature | `0.8054` | `0.8035` | `-0.0355` |
| Peak normalization trước khi trích feature | `0.7979` | `0.7959` | `-0.0430` |
| Bỏ feature phụ thuộc thang đo/biên độ | `0.7796` | `0.7774` | `-0.0613` |

Kết luận tạm thời:

- Remove DC gần như không làm thay đổi hiệu năng.
- RMS normalization và peak normalization làm giảm F1-macro khoảng `3.6` đến `4.3` điểm phần trăm.
- Khi bỏ các feature phụ thuộc thang đo/biên độ, F1-macro giảm khoảng `6.1` điểm phần trăm.
- Đây là tín hiệu cần thận trọng: mô hình hiện vẫn có thể đang dựa đáng kể vào thông tin biên độ/năng lượng/gain/lực gõ, không chỉ đặc trưng hình dạng tín hiệu liên quan đến độ chín.
- Chưa thể kết luận cuối cùng nếu chưa có test set độc lập theo trái sầu riêng, phiên thu hoặc điều kiện thu.

Artifacts chính:

- `experiments/v4_signal_normalization_ablation/metrics_summary.csv`
- `experiments/v4_signal_normalization_ablation/classification_report.csv`
- `experiments/v4_signal_normalization_ablation/confusion_matrices.csv`
- `experiments/v4_signal_normalization_ablation/confusion_matrix_group_cv.png`
- `experiments/v4_signal_normalization_ablation/feature_importance.csv`
- `experiments/v4_signal_normalization_ablation/fold_assignments.csv`
- `experiments/v4_signal_normalization_ablation/snapshot.json`
- `experiments/v4_signal_normalization_ablation/training_metadata.json`
- `experiments/v4_signal_normalization_ablation/feature_schema.json`
- `experiments/v4_signal_normalization_ablation/notes.md`

## Kết quả thí nghiệm v4: signal quality clipping ablation

- Thư mục mới: `experiments/v4_signal_quality_ablation/`.
- Script mới: `src/utils/analyze_clipping_v3.py`.
- Mục tiêu: lượng hóa clipping tại `-32768`/`32767` theo lớp, source và window; sau đó so sánh metric khi giữ toàn bộ window, loại window `clip_ratio > 5%`, và giữ window kèm cờ high-clip.
- Đánh giá chính: group-level 5-fold CV bằng cùng `group_id = source_file + source_column`.
- Model dùng cho ablation: `RandomForestClassifier` với `class_weight="balanced"`.
- Không sửa dữ liệu thô; script chỉ đọc `data/Processed/durian_features_v3_all_columns.csv`.
- Metadata `clip_count`, `clip_ratio`, `source_file`, `source_column`, `group_id` không đưa vào `X`; riêng cấu hình 3 thêm cờ nhị phân `high_clip_gt_5pct` để kiểm tra chẩn đoán.

Clipping theo lớp:

| Lớp | Clip ratio | Window >5% | Nhận xét |
|---|---:|---:|---|
| `Xanh` | `0.2017%` | `252 / 17,280` (`1.46%`) | Thấp nhất |
| `Chin` | `2.6092%` | `2,266 / 17,280` (`13.11%`) | Cao nhất |
| `Vua` | `1.6433%` | `1,739 / 17,760` (`9.79%`) | Cao thứ hai |

Metric chính (`F1-macro mean` trên group-level CV):

| Cấu hình | Số window | F1-macro mean | Accuracy mean | Chênh F1 so với toàn bộ |
|---|---:|---:|---:|---:|
| Toàn bộ window | `52,320` | `0.8409` | `0.8412` | `+0.0000` |
| Loại `clip_ratio > 5%` | `48,063` | `0.8327` | `0.8324` | `-0.0081` |
| Giữ window + cờ high-clip | `52,320` | `0.8412` | `0.8415` | `+0.0003` |

Kết luận tạm thời:

- Clipping không phân bố đều theo lớp; `Chin` và `Vua` có tỷ lệ clipping cao hơn `Xanh` rõ rệt.
- Loại window clipping cao làm F1-macro giảm nhẹ, không cải thiện metric chính trong thiết lập này.
- Ảnh hưởng theo lớp không đều: khi loại window `clip_ratio > 5%`, F1 của `Xanh` tăng nhẹ `+0.0037`, `Chin` giảm `-0.0222`, `Vua` giảm `-0.0061`.
- Thêm cờ high-clip gần như không đổi metric (`+0.0003` F1-macro) và importance của cờ này rất thấp, nên chưa thấy bằng chứng mạnh rằng model được lợi trực tiếp từ cờ clipping.
- Dù vậy clipping vẫn là rủi ro chất lượng dữ liệu vì nó tương quan với lớp; cần nêu rõ hạn chế này trong báo cáo và ưu tiên kiểm tra bằng test set độc lập theo trái/phiên thu.

Artifacts chính:

- `experiments/v4_signal_quality_ablation/clipping_by_label.csv`
- `experiments/v4_signal_quality_ablation/clipping_by_source.csv`
- `experiments/v4_signal_quality_ablation/clipping_by_window.csv`
- `experiments/v4_signal_quality_ablation/metrics_summary.csv`
- `experiments/v4_signal_quality_ablation/classification_report.csv`
- `experiments/v4_signal_quality_ablation/class_metric_delta.csv`
- `experiments/v4_signal_quality_ablation/confusion_matrices.csv`
- `experiments/v4_signal_quality_ablation/confusion_matrix_group_cv.png`
- `experiments/v4_signal_quality_ablation/fold_assignments.csv`
- `experiments/v4_signal_quality_ablation/snapshot.json`
- `experiments/v4_signal_quality_ablation/training_metadata.json`
- `experiments/v4_signal_quality_ablation/feature_schema.json`
- `experiments/v4_signal_quality_ablation/notes.md`

- App có hai chế độ:
  - `Demo nhanh`: kiểm tra dependency, compile nhanh `src/`, `experiments/`, `tools/`, đọc artifact v4 sẵn có và giải thích kết quả.
  - `Demo full`: chạy lại extract feature v3, clipping ablation, normalization ablation, rồi đọc lại metric cuối.
- App tự ưu tiên Python 3.14 tại `C:\Users\chau1\AppData\Local\Python\pythoncore-3.14-64\python.exe` cho pipeline ML nếu path tồn tại; có thể override bằng `DURIAN_DEMO_PYTHON`.
- Đã tạo `docs/local-demo-webapp.md` để hướng dẫn demo, giải thích luồng chạy, metric chính và lỗi thường gặp.

## Việc cần làm tiếp

1. Cân nhắc huấn luyện/báo cáo thêm một cấu hình "amplitude-robust" dựa trên RMS/peak normalization hoặc bộ feature ít phụ thuộc biên độ, thay vì chỉ tối ưu accuracy gốc.
2. Điền metadata thật cho lần thu mới theo `docs/data-collection-protocol.md`, đặc biệt là `fruit_id`, rồi tạo split train/validation/test độc lập theo trái; dữ liệu hiện tại vẫn chỉ có group tạm `source_file + source_column`.
3. Nếu vẫn cần snapshot v3 riêng cho baseline all-column group CV, tạo `experiments/v3_all_columns_group_cv/`; hiện v4 đã có group-level CV cho baseline feature gốc trong bối cảnh ablation.
4. Khi cập nhật báo cáo/bài báo, chỉ trích kết quả có snapshot đầy đủ và nêu rõ cả hai rủi ro từ v4: phụ thuộc biên độ/năng lượng và clipping phân bố không đều theo lớp.

## Ghi chú vận hành

- Prompt giao việc cho AI agent không lưu vào repo; chỉ cung cấp trực tiếp trong hội thoại khi cần copy dùng ngay.
- Nhật ký chi tiết nằm trong `.ai-context/journal/2026-05-04.md` và `.ai-context/journal/2026-05-05.md`.
- Sau mỗi phần khắc phục rủi ro hoặc cải tiến pipeline, phải cập nhật cả journal và checklist liên quan theo đúng quy ước trong `.ai-context/CONVENTIONS.md`; journal cần ghi rõ quá trình làm, không chỉ ghi kết quả.
