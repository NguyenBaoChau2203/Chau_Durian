# Checklist triển khai v3

## 0. Quy ước hoàn thành từng hạng mục

- [x] Sau kiểm kê CSV thô v3, đã cập nhật `.ai-context/journal/2026-05-04.md` với quá trình làm, lý do, file tạo/sửa, cách xác minh, kết quả, tồn đọng và bước tiếp theo.
- [x] Sau kiểm kê CSV thô v3, đã cập nhật checklist này để phản ánh artifact `data/processed/raw_inventory_v3.csv` và trạng thái hạng mục chuẩn hóa dữ liệu đầu vào.
- [x] Bổ sung quy ước trong `.ai-context/CONVENTIONS.md`: một hạng mục cải tiến/khắc phục rủi ro chỉ được xem là hoàn thành khi đã cập nhật cả journal và checklist liên quan.
- [x] Sau khi tạo feature dataset v3 đọc toàn bộ cột, đã cập nhật `.ai-context/journal/2026-05-04.md` với quá trình làm thực tế: đọc tài liệu bắt buộc, rà script v2, kiểm tra CSV/raw inventory, xử lý dependency, sửa lỗi buffer `pywt`, chạy trích xuất, kiểm tra schema/missing/duplicate và ghi bước tiếp theo.
- [x] Sau khi tạo feature dataset v3 đọc toàn bộ cột, đã cập nhật checklist này để phản ánh script, output feature, metadata, `group_id`, `clip_ratio`, kiểm tra chất lượng và điều kiện hoàn thành journal/checklist.
- [x] Sau thí nghiệm v4 signal normalization ablation, đã cập nhật `.ai-context/journal/2026-05-04.md` với dòng thời gian thao tác chi tiết: đọc tài liệu, kiểm tra dependency, xử lý lỗi quyền khi chạy song song, chỉnh script, chạy lại, xác minh artifact và diễn giải kết quả.
- [x] Sau thí nghiệm v4 signal normalization ablation, đã cập nhật checklist này với artifact, metric, kết luận tạm thời và trạng thái hoàn tất của journal/checklist.
- [x] Sau bước nền tảng test độc lập theo trái/source, đã cập nhật `.ai-context/journal/2026-05-04.md` với quá trình làm: đọc tài liệu bắt buộc, kiểm tra dữ liệu hiện có không có `fruit_id`, thiết kế template metadata, cập nhật script v3, xác minh schema và ghi rõ hạn chế group tạm.
- [x] Sau bước nền tảng test độc lập theo trái/source, đã cập nhật checklist này với artifact `source_metadata_template.csv`, protocol thu dữ liệu mới, logic `fruit_id` trong script v3 và trạng thái journal/checklist.
- [x] Sau review toàn dự án ngày 2026-05-05, đã tạo `.ai-context/journal/2026-05-05.md` để ghi kế hoạch xử lý các finding về README, dependency, metadata v4, protocol artifact và AI conventions.
- [x] Sau khi triển khai các sửa đổi theo plan ngày 2026-05-05, đã cập nhật lại journal và checklist này với file đã sửa, lệnh xác minh, kết quả và tồn đọng.
- [x] Sau đợt Forensic Audit & Pipeline Hardening ngày 2026-05-10, đã cập nhật `.ai-context/journal/2026-05-10.md` với các lỗ hổng đã phát hiện và cách xử lý triệt để (whitelist, fail-fast, holdout test).
- [x] Sau đợt Audit & Hardening, đã cập nhật `.ai-context/CURRENT_STATUS.md` để phản ánh trạng thái rủi ro đã khắc phục và `.ai-context/PROJECT_BRIEF.md` để cập nhật tiêu chuẩn mô hình hiện tại.

## 0.1. Kế hoạch chỉnh sửa sau review ngày 2026-05-05

- [x] Sửa `requirements.txt`: đổi package pip `pywt` thành `PyWavelets` và kiểm tra dependency chính.
- [x] Cập nhật `README.md` để luồng mặc định trỏ về pipeline v3/v4, không còn hướng người đọc chạy script kế thừa như kết quả chính.
- [x] Rà và cập nhật `PROJECT.md` để bỏ mô tả lỗi thời như CSV một cột, `data/Raw/[Xanh|Chin|Vua]` và path `DataAnalyzer`.
- [x] Cập nhật `src/utils/analyze_clipping_v3.py` để loại metadata mở rộng khỏi `X`, đặc biệt khi feature CSV có thêm `fruit_id` hoặc metadata thu mẫu.
- [x] Rà `experiments/v4_signal_normalization_ablation/run_signal_normalization_ablation.py` để xử lý rõ trường hợp `group_id` dựa trên `fruit_id` thay vì hardcode lại `source_file::col_NNN`.
- [x] Đồng bộ `docs/experiment-protocol.md` với artifact chuẩn `confusion_matrix_group_cv.png`.
- [x] Cập nhật `.ai-context/CONVENTIONS.md` theo cấu trúc repo hiện tại: `data/raw`, `data/processed`, `src`, `experiments`, `models`, `reports`, `references`.
- [x] Cập nhật `.ai-context/CURRENT_STATUS.md` để sửa mâu thuẫn metadata cũ và thêm nhóm việc cần làm từ review ngày 2026-05-05.
- [x] Chạy kiểm tra sau sửa: `python -m compileall src experiments` pass; đã kiểm tra dependency/import và ghi rõ môi trường hiện tại chưa cài các dependency ML; đã rà `rg` để đảm bảo tài liệu không quảng bá pipeline cũ như luồng chính.

## 0.2. Khắc phục môi trường và chạy lại experiment ngày 2026-05-05

- [x] Cài dependency từ `requirements.txt` bằng Python 3.14; import được `numpy`, `pandas`, `pywt`, `scipy`, `sklearn`, `xgboost`, `imblearn`, `matplotlib`, `seaborn`, `joblib`.
- [x] Xác nhận không dùng `C:\tmp\hue_pydeps` bị lẫn wheel cũ; chạy experiment bằng Python 3.14 global.
- [x] Chạy lại `experiments/v4_signal_normalization_ablation/run_signal_normalization_ablation.py` thành công và tái tạo artifact chính.
- [x] Chạy lại `src/utils/analyze_clipping_v3.py` thành công và tái tạo artifact chính.
- [x] Xác nhận metric chính sau khi chạy lại khớp kết quả đã ghi: normalization baseline F1-macro `0.8409`, clipping all-windows F1-macro `0.8409`.
- [x] Thêm `.mplconfig/` và `experiments/*_rerun_check/` vào `.gitignore` để cache/check artifact phụ không lẫn vào commit.

## 0.3. Tài liệu giải thích cho họp nhóm

- [x] Tạo `docs/pipeline-explanation-for-meeting.md` để giải thích việc đã làm, thuật ngữ tiếng Anh, vai trò file, luồng chạy, kết quả và cách diễn giải.
- [x] Cập nhật `docs/README.md` để liệt kê tài liệu giải thích mới.
- [x] Cập nhật journal ngày 2026-05-05 sau khi tạo tài liệu giải thích.

## 0.4. Web demo local cho buổi họp

- [x] Tạo `tools/local_demo_app.py` để chạy website local bằng Python stdlib, có nút `Demo nhanh`, `Demo full`, `Dừng tác vụ`, log theo bước và bảng giải thích kết quả.
- [x] `Demo nhanh` kiểm tra dependency, compile nhanh script chính và đọc artifact v4 hiện có mà không train lại.
- [x] `Demo full` gọi lại pipeline chuẩn theo thứ tự: extract feature v3, clipping ablation, normalization ablation, sau đó đọc lại metric và giải thích kết quả.
- [x] Tạo `docs/local-demo-webapp.md` để hướng dẫn mở app, phân biệt hai chế độ demo, giải thích luồng chạy, metric chính và lỗi thường gặp.
- [x] Cập nhật `docs/README.md` và journal ngày 2026-05-05 cho hạng mục web demo local.

## 1. Chuẩn hóa dữ liệu đầu vào

- [x] Kiểm tra lại cấu trúc từng CSV: số cột, số hàng, hàng metadata, hàng nhãn.
- [x] Xác nhận cách hiểu: mỗi cột là một tín hiệu/mẫu riêng.
- [x] Tạo script đọc toàn bộ cột thay vì `usecols=[0]`.
- [x] Bỏ qua 3 hàng đầu nếu đúng là metadata/nhãn.
- [x] Lưu bảng inventory dữ liệu thô:
  - [x] `source_file`
  - [x] `n_columns`
  - [x] `n_samples_per_column`
  - [x] `raw_label`
  - [x] `expected_windows`
  - [x] `clip_count`
  - [x] `clip_ratio`
- [x] Lưu báo cáo kiểm kê raw v3 tại `data/processed/raw_inventory_v3.csv`, gồm số file, số cột, số hàng, hàng metadata, hàng nhãn `U/R/M`, số tín hiệu thực tế, số window 2048 có thể tạo và clipping tại `-32768`/`32767`.

## 2. Tạo feature dataset v3

- [x] Tạo `src/features/extract_features_v3_all_columns.py`.
- [x] Output đề xuất: `data/processed/durian_features_v3_all_columns.csv`.
- [x] Feature file phải có 69 feature hiện tại và các cột metadata.
- [x] Không đưa metadata vào `X` khi train model. Kiểm tra trong `experiments/v4_signal_normalization_ablation/`: `source_file`, `source_column`, `group_id`, `clip_count`, `clip_ratio` và các metadata khác chỉ dùng để split/truy vết, không đưa vào feature matrix.
- [x] Kiểm tra missing/infinite/duplicate.
- [x] Kiểm tra phân bố nhãn sau khi trích xuất.
- [x] Cập nhật journal cho hạng mục feature v3, ghi rõ quá trình làm chứ không chỉ ghi kết quả.
- [x] Cập nhật checklist sau khi tạo feature v3 để nhiệm vụ được xem là hoàn tất theo quy ước.

## 3. Chống data leakage

- [x] Tạo `group_id = source_file + source_column`.
- [x] Dùng `StratifiedGroupKFold` hoặc `GroupKFold`. Thí nghiệm v4 dùng `StratifiedGroupKFold(n_splits=5)`.
- [x] Kiểm tra không có group trùng giữa train và test.
- [x] Lưu danh sách group trong từng fold: `experiments/v4_signal_normalization_ablation/fold_assignments.csv`.
- [x] So sánh với window-level CV để thấy mức chênh lệch; hiện đã ghi nhận rủi ro leakage theo window-level và chuyển sang group-aware CV trong `src/models/train_model_advanced.py`.

### Bổ sung: khắc phục leakage trong `train_model_advanced.py`

- [x] Đọc lại `src/models/train_model_advanced.py` và xác định `StandardScaler`/`SMOTE` đã ở trong pipeline nên không fit trước khi split.
- [x] Tạo OpenSpec change `fix-cv-leakage-in-training` để mô tả thay đổi evaluation protocol.
- [x] Sửa script huấn luyện để dùng group-aware CV (`StratifiedGroupKFold` hoặc `GroupKFold`) thay cho `StratifiedKFold` thuần.
- [x] Truyền `groups` vào `cross_validate(...)` và `cross_val_predict(...)`.
- [x] Ghi nhật ký chi tiết tại `.ai-context/journal/2026-05-10.md` để phục vụ báo cáo nghiên cứu sau này.
- [x] Cập nhật checklist này để phản ánh trạng thái hoàn tất của hạng mục khắc phục leakage.
- [x] **Forensic Audit & Hardening (2026-05-10)**:
  - [x] Kiểm soát metadata leakage bằng Feature Whitelisting trong `get_expected_feature_columns`.
  - [x] Thêm validation đầu vào `validate_feature_matrix` để chặn `NaN`/`Inf`.
  - [x] Tách 20% Held-out Test Set độc lập theo group trước khi chạy CV.
  - [x] Tối ưu hóa phân phối lớp trong tập Test bằng thuật toán split cân bằng.
  - [x] Chuẩn hóa cột nhãn `label` cho toàn bộ script huấn luyện.

### Bổ sung: nền tảng test độc lập theo trái/source

- [x] Tạo `data/processed/source_metadata_template.csv` ở cấp `source_file + source_column`, gồm 545 source hiện tại; các cột `fruit_id` và metadata thu mới để trống vì dữ liệu hiện tại chưa có thông tin thật.
- [x] Tạo `docs/data-collection-protocol.md` mô tả metadata cần thu: `fruit_id`, giống sầu riêng, trạng thái nhãn, ngày thu, thiết bị, vị trí gõ, số lần gõ, người gõ và điều kiện thu.
- [x] Cập nhật `src/features/extract_features_v3_all_columns.py` để nhận `--source-metadata`; khi có `fruit_id` thì dùng `fruit_id` làm `group_id`, khi thiếu thì fallback về `source_file + source_column`.
- [x] Ghi rõ hạn chế: `group_id = source_file + source_column` hiện chỉ là group tạm, chưa thay thế được test độc lập thật sự theo trái sầu riêng.
- [x] Cập nhật journal và checklist cho hạng mục này, đúng điều kiện hoàn thành của repo.

## 4. Kiểm soát clipping và chuẩn hóa tín hiệu

- [x] Tính `clip_ratio` cho từng window.
- [x] Chạy thí nghiệm với toàn bộ window.
- [x] Chạy thí nghiệm loại window có clipping cao.
- [x] Chạy thí nghiệm remove DC.
- [x] Chạy thí nghiệm RMS normalization.
- [x] Chạy thí nghiệm peak normalization.
- [x] Chạy thí nghiệm bỏ feature năng lượng/biên độ tuyệt đối.

## 5. Huấn luyện và so sánh model

- [x] Baseline 1: Random Forest. Đã dùng Random Forest balanced cho ablation v4.
- [ ] Baseline 2: XGBoost.
- [ ] Baseline 3: Logistic Regression hoặc Linear SVM để kiểm tra tuyến tính.
- [x] Không dùng SMOTE ngoài pipeline. Thí nghiệm v4 không dùng SMOTE.
- [ ] Nếu dùng SMOTE, chỉ áp dụng trong fold training.
- [ ] Báo cáo metric:
  - [x] Accuracy
  - [x] F1-macro
  - [x] Precision/Recall từng lớp
  - [x] Confusion matrix
  - [x] Balanced accuracy

## 6. Tạo experiment snapshot

- [ ] Tạo thư mục `experiments/v3_all_columns_group_cv/`.
- [ ] Lưu `snapshot.json`.
- [ ] Lưu `training_metadata.json`.
- [ ] Lưu `classification_report.csv`.
- [ ] Lưu `confusion_matrix_group_cv.png`.
- [ ] Lưu `feature_importance.csv`.
- [ ] Lưu `fold_assignments.csv`.
- [ ] Ghi rõ dữ liệu nào được dùng và dữ liệu nào bị loại.

### Bổ sung v4: `experiments/v4_signal_normalization_ablation/`

- [x] Tạo script `run_signal_normalization_ablation.py`.
- [x] Lưu `snapshot.json`.
- [x] Lưu `training_metadata.json`.
- [x] Lưu `feature_schema.json`.
- [x] Lưu `metrics_summary.csv`.
- [x] Lưu `classification_report.csv`.
- [x] Lưu `confusion_matrices.csv` và các `confusion_matrix_*.png`.
- [x] Lưu `feature_importance.csv` và các `feature_importance_*.png`.
- [x] Lưu `fold_assignments.csv`.
- [x] Lưu `notes.md`.
- [x] Cập nhật journal `.ai-context/journal/2026-05-04.md` không chỉ ghi kết quả mà còn ghi rõ quá trình làm, lỗi gặp phải, quyết định kỹ thuật, lệnh xác minh và bước tiếp theo.
- [x] Cập nhật checklist này sau khi tạo artifact và có kết luận mới.
- [x] Cập nhật `.ai-context/CURRENT_STATUS.md` và `experiments/CHANGELOG.md` để người đọc sau này thấy được kết luận v4 mà không phải mở từng CSV.

Kết quả chính của v4 dùng group-level CV, không dùng window-level CV làm kết luận chính:

| Cấu hình | F1-macro mean | Accuracy mean | Ghi chú |
|---|---:|---:|---|
| Feature gốc đầy đủ | 0.8409 | 0.8412 | Mốc so sánh chính |
| Remove DC | 0.8401 | 0.8404 | Gần như không đổi |
| RMS normalization | 0.8054 | 0.8035 | Giảm 0.0355 F1 so với gốc |
| Peak normalization | 0.7979 | 0.7959 | Giảm 0.0430 F1 so với gốc |
| Bỏ feature phụ thuộc thang đo | 0.7796 | 0.7774 | Giảm 0.0613 F1 so với gốc |

Kết luận tạm thời: remove DC không ảnh hưởng đáng kể, nhưng chuẩn hóa RMS/peak và bỏ feature biên độ/năng lượng làm giảm F1-macro, nên còn rủi ro mô hình đang dựa đáng kể vào thông tin biên độ/gain/lực gõ. Cần test độc lập theo trái/phiên thu trước khi kết luận cuối cùng.

### Bổ sung v4: `experiments/v4_signal_quality_ablation/`

- [x] Tạo script `src/utils/analyze_clipping_v3.py`.
- [x] Lưu `clipping_by_label.csv`.
- [x] Lưu `clipping_by_source.csv`.
- [x] Lưu `clipping_by_window.csv`.
- [x] Lưu biểu đồ clipping: `clipping_by_label.png`, `clip_ratio_distribution_by_label.png`, `top_clipping_sources.png`.
- [x] Chạy group-level CV cho 3 cấu hình: toàn bộ window, loại `clip_ratio > 5%`, và giữ toàn bộ window kèm cờ high-clip.
- [x] Lưu `metrics_summary.csv`, `classification_report.csv`, `class_metric_delta.csv`, `confusion_matrices.csv`, `feature_importance.csv`, `fold_assignments.csv`, `feature_schema.json`, `snapshot.json`, `training_metadata.json`, `notes.md`.
- [x] Cập nhật `.ai-context/journal/2026-05-04.md` với quá trình làm chi tiết, gồm quyết định thiết kế, môi trường chạy, lệnh kiểm tra, kết quả và bước tiếp theo.
- [x] Cập nhật `.ai-context/CURRENT_STATUS.md` với kết quả clipping và artifact chính.

Kết quả clipping theo lớp:

| Lớp | Clip ratio | Window >5% | Ghi chú |
|---|---:|---:|---|
| Xanh | 0.2017% | 252 / 17,280 (1.46%) | Thấp nhất |
| Chin | 2.6092% | 2,266 / 17,280 (13.11%) | Cao nhất |
| Vua | 1.6433% | 1,739 / 17,760 (9.79%) | Cao thứ hai |

Kết quả metric chính group-level CV:

| Cấu hình | Số window | F1-macro mean | Accuracy mean | Chênh F1 so với toàn bộ |
|---|---:|---:|---:|---:|
| Toàn bộ window | 52,320 | 0.8409 | 0.8412 | +0.0000 |
| Loại `clip_ratio > 5%` | 48,063 | 0.8327 | 0.8324 | -0.0081 |
| Giữ window + cờ high-clip | 52,320 | 0.8412 | 0.8415 | +0.0003 |

Kết luận tạm thời: clipping phân bố không đều theo lớp, đặc biệt cao ở `Chin` và `Vua`. Loại window clipping cao làm giảm nhẹ F1-macro, trong đó lớp `Chin` giảm F1 nhiều nhất (-0.0222). Cờ high-clip không cải thiện đáng kể metric, nên chưa thấy bằng chứng mạnh rằng model được lợi trực tiếp từ cờ clipping. Tuy nhiên clipping vẫn là rủi ro chất lượng dữ liệu vì có tính tương quan theo lớp.

## 7. Cập nhật báo cáo nghiên cứu

- [ ] Tách rõ tài liệu kế thừa và kết quả cải tiến mới.
- [ ] Không trích accuracy cũ nếu chưa tái lập.
- [ ] Bổ sung mục hạn chế dữ liệu.
- [ ] Bổ sung mục chống data leakage.
- [ ] Bổ sung bảng ablation cho chuẩn hóa/clipping/feature năng lượng.
- [ ] Bổ sung kết luận dựa trên group-level CV.

## 8. Chuẩn hóa lưu kết quả thí nghiệm

- [x] Kiểm tra các thư mục `experiments/v3*` hiện có: chưa có thư mục `v3*` trong `experiments/` tại thời điểm rà soát 2026-05-04.
- [x] Kiểm tra các thư mục `experiments/v4*` hiện có: `v4_signal_normalization_ablation` và `v4_signal_quality_ablation`.
- [x] Bổ sung `confusion_matrix_group_cv.png` cho `experiments/v4_signal_normalization_ablation/` từ confusion matrix của cấu hình chính `01_original_full`.
- [x] Bổ sung `confusion_matrix_group_cv.png` cho `experiments/v4_signal_quality_ablation/` từ confusion matrix của cấu hình chính `01_all_windows`.
- [x] Chuẩn hóa `training_metadata.json` và `snapshot.json` của hai experiment v4 để ghi rõ feature file, số mẫu, số feature, phân bố nhãn, metadata loại khỏi `X`, cách split, group key, model params, metric chính/phụ, ngày chạy và script tạo kết quả.
- [x] Cập nhật script tạo artifact để các lần chạy lại cũng sinh `confusion_matrix_group_cv.png` và metadata chuẩn.
- [x] Cập nhật `notes.md` của hai experiment v4 để chỉ rõ confusion matrix chuẩn được lấy từ cấu hình chính nào.
- [x] Rà soát lại bằng audit script ngày 2026-05-04: chưa có thư mục `experiments/v3*`; hai thư mục `v4*` đều không thiếu file bắt buộc và không thiếu trường metadata tái lập theo protocol.
- [x] Xác nhận `confusion_matrix_group_cv.png` trùng nội dung với confusion matrix nguồn của cấu hình chính: `confusion_matrix_01_original_full.png` cho normalization ablation và `confusion_matrix_01_all_windows.png` cho quality/clipping ablation.
- [x] Ghi lại quá trình rà soát chuẩn hóa result vào `.ai-context/journal/2026-05-04.md` và cập nhật `.ai-context/CURRENT_STATUS.md`, vì hạng mục này chỉ được xem là hoàn thành khi journal và checklist đều được cập nhật.
