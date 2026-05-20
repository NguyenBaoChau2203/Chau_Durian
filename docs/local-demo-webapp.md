# Web demo local cho pipeline ML sầu riêng

## Mục đích

Web demo local giúp trình bày pipeline ML phân loại độ chín sầu riêng theo cách dễ bấm và dễ giải thích. Thay vì mở PowerShell rồi chạy từng lệnh riêng lẻ, người dùng chỉ cần mở trang web trên máy local, bấm `Quick run` hoặc `Full run`, rồi theo dõi tiến trình, ý nghĩa từng bước và phần diễn giải kết quả cuối.

Ứng dụng này phù hợp để demo trong buổi họp, báo cáo tiến độ hoặc giải thích cho người không cần xem chi tiết lệnh terminal. Web app không thay thế pipeline nghiên cứu; nó là lớp giao diện local để chạy và diễn giải các script/artifact đã có trong repo. Nó cũng cần nói rõ rằng đây **không phải** production app, mà là công cụ minh họa và audit trail cho báo cáo.

## Cách mở app

Từ thư mục gốc repo `D:\NguyenBaoChau_DurianSoundAI`, chạy:

```powershell
python tools/local_demo_app.py --port 8765
```

App sẽ ưu tiên dùng Python 3.14 tại `C:\Users\chau1\AppData\Local\Python\pythoncore-3.14-64\python.exe` để chạy pipeline ML nếu path này tồn tại. Nếu cần chỉ định Python khác, đặt biến môi trường `DURIAN_DEMO_PYTHON` trước khi mở app.

Sau đó mở trình duyệt tại:

```text
http://127.0.0.1:8765
```

Nếu muốn đổi cổng, thay `8765` bằng cổng khác, ví dụ `--port 8770`.

## Quick run

`Quick run` nên được dùng khi cần cho người xem hiểu pipeline và đọc kết quả trong thời gian ngắn.

Chế độ này nên ưu tiên:

- Kiểm tra môi trường và file/artifact cần thiết.
- Đọc các kết quả đã có trong `experiments/v4_signal_quality_ablation/` và `experiments/v4_signal_normalization_ablation/`.
- Hiển thị tóm tắt metric, bảng so sánh và diễn giải: baseline, clipping ablation, normalization ablation.
- Hiển thị khu vực `Recent run comparison` để đối chiếu 2 run gần nhất khi dữ liệu phù hợp.
- Có link mở summary/export của run hiện tại nếu summary đã được tạo.
- Không chạy lại các experiment dài nếu artifact đã tồn tại.
- Gắn nhãn rõ rằng đây là chế độ exploration/demo, **không phải kết luận cuối**.
- Hiển thị warning rõ ràng rằng quick run không phải report-grade và không dùng để chốt số liệu trước giảng viên.

Dùng `Quick run` khi demo trên lớp, trong buổi họp, hoặc khi muốn tránh việc chờ máy tính chạy lâu. Thông điệp cần truyền đạt là: pipeline đã có artifact nghiên cứu, app đang đọc lại và giải thích chúng theo thứ tự logic, nhưng kết luận báo cáo vẫn cần full/report-grade run.

### Cách đọc phần so sánh run

Khu vực `Recent run comparison` ưu tiên lấy 2 run completed gần nhất, nhưng chỉ coi là comparable khi cùng dataset signature, mode, run tier, best model và split protocol. Nếu khác dataset, mode, split, model hoặc protocol thì UI phải báo rõ thay vì ngầm coi chúng tương đương.

Trong trường hợp hiện tại, cặp minh họa là 2 quick GPU run gần nhất:

- `20260511T191014_quick_be1cba0_web-quick-cuda`
- `20260511T192113_quick_be1cba0_web-quick-cuda`

Đây là ví dụ minh họa để audit và so sánh chứ không phải report-grade.

### Cách export summary

Khi đã có summary, bấm link `Open summary/export` trong web local để mở file summary markdown sinh từ run history. Nội dung summary dùng dữ liệu có cấu trúc từ `experiments/run_history/index.csv` và `run.json`, nên phù hợp để trích vào báo cáo hoặc slide nhanh mà không phải đọc raw CSV lớn.

Summary nên được hiểu như một bản tóm tắt audit-friendly, không phải báo cáo đầy đủ. Nếu run là quick thì summary phải nói rõ metric đó đến từ quick GPU run và chưa đủ chuẩn report-grade. Câu cảnh báo trọng tâm cần trích được là: `87.67% hiện tại đến từ quick GPU runs, chưa phải report-grade`.

## Full run

`Full run` nên được dùng khi cần tái tạo pipeline từ đầu hoặc muốn cho thấy artifact có thể được sinh lại.

Chế độ này có thể chạy các bước:

- Kiểm tra dependency.
- Trích xuất feature v3 từ dữ liệu thô.
- Chạy clipping ablation.
- Chạy normalization ablation.
- Đọc lại artifact và giải thích kết quả cuối.

Cần cảnh báo rõ trên UI: `Full run` có thể lâu, đặc biệt ở bước normalization ablation. Các file trong `data/processed/` và `experiments/v4_*` có thể được tạo lại hoặc ghi đè theo logic của script hiện có. Nếu đang giữ artifact cũ để đối chiếu, nên sao lưu riêng trước khi bấm `Full run`. Chỉ full run có thể là ứng viên report-grade khi audit trail đầy đủ.

## Luồng pipeline nên giải thích trên app

### 1. Kiểm tra dependency

Mục tiêu của bước này là xác nhận máy local có thể chạy pipeline Python. App nên kiểm tra các gói cần thiết theo `requirements.txt` và thông báo sớm nếu thiếu dependency.

Ý nghĩa khi giải thích:

- Nếu dependency đầy đủ, pipeline có thể tiếp tục.
- Nếu thiếu dependency, app nên báo tên gói thiếu và gợi ý cài đặt trước khi chạy lại.
- Đây là lỗi môi trường, chưa phải lỗi của model hay dữ liệu.

### 2. Extract feature v3

Script chính:

```powershell
python src/features/extract_features_v3_all_columns.py
```

Bước này đọc dữ liệu tín hiệu, cắt thành các window và trích xuất feature v3 từ toàn bộ cột tín hiệu hợp lệ. Output chính là:

```text
data/processed/durian_features_v3_all_columns.csv
```

Ý nghĩa khi giải thích:

- Đây là bước biến tín hiệu thô thành bảng feature để model có thể học.
- Metadata như `source_file`, `source_column`, `group_id`, `clip_count`, `clip_ratio` dùng để truy vết, chia group hoặc phân tích chất lượng.
- Khi train/evaluate, metadata không nên bị đưa nhầm vào feature matrix `X`.

### 3. Clipping ablation

Script chính:

```powershell
python src/utils/analyze_clipping_v3.py
```

Bước này kiểm tra tín hiệu có bị chạm biên số tại `-32768` hoặc `32767` hay không, sau đó so sánh các cấu hình:

- Dùng toàn bộ window.
- Bỏ các window có clipping cao.
- Giữ toàn bộ window nhưng thêm cờ chẩn đoán high-clip.

Artifact chính nằm trong:

```text
experiments/v4_signal_quality_ablation/
```

Ý nghĩa khi giải thích:

- Clipping là rủi ro chất lượng dữ liệu vì có thể liên quan đến thiết bị, lực gõ, gain hoặc cách thu.
- Nếu clipping phân bố không đều giữa các lớp, model có nguy cơ học dấu vết thu âm thay vì chỉ học độ chín.
- Kết quả hiện tại cho thấy thêm cờ clipping gần như không cải thiện đáng kể, còn bỏ high-clipping window làm F1 giảm nhẹ.

### 4. Normalization ablation

Script chính:

```powershell
python experiments/v4_signal_normalization_ablation/run_signal_normalization_ablation.py
```

Bước này kiểm tra model có phụ thuộc vào thông tin biên độ/năng lượng/lực gõ/gain hay không bằng cách so sánh:

- Feature gốc đầy đủ.
- Remove DC.
- RMS normalization.
- Peak normalization.
- Drop các feature scale-dependent.

Artifact chính nằm trong:

```text
experiments/v4_signal_normalization_ablation/
```

Ý nghĩa khi giải thích:

- `Remove DC` kiểm tra việc bỏ thành phần lệch nền của tín hiệu.
- `RMS normalization` và `Peak normalization` làm giảm ảnh hưởng biên độ tuyệt đối.
- `Drop scale-dependent features` bỏ các feature phụ thuộc mạnh vào scale/năng lượng.
- Nếu các cấu hình chuẩn hóa hoặc bỏ feature scale-dependent làm metric giảm, đó là dấu hiệu model đang dùng một phần thông tin biên độ/lực gõ/gain.

### 5. Đọc kết quả

Sau khi có artifact, app nên đọc các file tổng hợp như:

```text
experiments/v4_signal_quality_ablation/metrics_summary.csv
experiments/v4_signal_quality_ablation/notes.md
experiments/v4_signal_normalization_ablation/metrics_summary.csv
experiments/v4_signal_normalization_ablation/notes.md
```

App nên giải thích kết quả theo ba mức:

- Metric chính là gì: F1-macro và accuracy trên group-level CV / holdout.
- Cấu hình nào là baseline: original full/all windows.
- Kết luận thực dụng: kết quả nào ổn định, kết quả nào cần xem là rủi ro dữ liệu.
- Holdout là kiểm tra cuối trên nhóm chưa thấy; CV là kiểm tra độ ổn định trong phần train, không nên dùng CV một mình để chốt kết luận.

## Cách giải thích kết quả chính

Kết quả cần truyền đạt ngắn gọn:

- Baseline `original full` đạt F1-macro khoảng `0.841` và accuracy khoảng `0.841`.
- `Remove DC` gần như giữ nguyên kết quả, nên thành phần DC offset không phải yếu tố quyết định trong kết quả hiện tại.
- `RMS normalization`, `Peak normalization` và `Drop scale-dependent features` đều làm giảm metric, nên model có thể đang dựa một phần vào thông tin scale-dependent như biên độ, năng lượng, lực gõ hoặc gain.
- Trong clipping ablation, `Keep + high-clip flag` gần như giữ nguyên hoặc nhỉnh hơn rất nhẹ so với dùng toàn bộ window.
- `Drop high clip` làm F1 giảm nhẹ, nên việc loại window clipping cao không cải thiện kết quả trong tập hiện tại.
- Holdout score là kết quả cuối cần nhắc trong báo cáo; CV chỉ cho thấy độ ổn định trên train partition.
- Kết luận nên thận trọng: clipping và scale-dependent features là rủi ro cần kiểm soát, nhưng không nên nói model "chỉ học clipping" nếu chưa có test độc lập theo trái/phiên thu.
- Khi trình bày trước giảng viên, cần nói rõ run nào tạo ra số 87.67%, run đó có phải report-grade không, và vì sao quick run chỉ là minh họa.
- Câu chữ nên dùng là: `pipeline có guardrails chống leakage trong code path`, không nên tuyên bố tuyệt đối zero-risk.

Một cách nói để demo:

```text
Mô hình hiện đạt F1-macro khoảng 0.841 với feature gốc đầy đủ. Khi bỏ DC thì kết quả gần như không đổi, nhưng khi chuẩn hóa RMS/peak hoặc bỏ feature phụ thuộc biên độ thì F1 giảm. Điều này cho thấy tín hiệu biên độ/lực gõ/gain có thể đang đóng góp vào kết quả. Riêng clipping là rủi ro chất lượng dữ liệu vì phân bố không đều, nhưng thêm cờ clipping không giúp nhiều và loại high-clipping window lại làm giảm nhẹ metric. Quan trọng là phải tách quick run với report-grade run trước khi dùng số liệu trong báo cáo.
```

## Lỗi thường gặp

### Thiếu dependency

Dấu hiệu:

- App báo lỗi import module.
- Một bước pipeline dừng ngay khi bắt đầu.

Cách hiểu:

- Đây là lỗi môi trường Python.
- Cần cài các gói trong `requirements.txt`, sau đó chạy lại app.

### Port bị chiếm

Dấu hiệu:

- App không khởi động được trên `8765`.
- Có thông báo cổng đã được sử dụng.

Cách xử lý:

```powershell
python tools/local_demo_app.py --port 8770
```

Sau đó mở:

```text
http://127.0.0.1:8770
```

### Full demo lâu

Dấu hiệu:

- UI dừng ở bước extract feature, clipping ablation hoặc normalization ablation trong thời gian dài.

Cách hiểu:

- `Demo full` có thể đang chạy lại experiment và tạo lại artifact.
- Normalization ablation thường lâu hơn vì phải re-extract/evaluate nhiều cấu hình.
- Khi chỉ cần trình bày, nên dùng `Demo nhanh`.

### Artifact bị ghi đè

Dấu hiệu:

- Timestamp file trong `data/processed/` hoặc `experiments/v4_*` thay đổi.
- Biểu đồ, CSV hoặc `snapshot.json` được tạo lại.

Cách hiểu:

- Đây là hành vi có thể xảy ra khi bấm `Demo full`.
- Các artifact có thể tái tạo được, nhưng nếu cần giữ một bản kết quả cũ để so sánh thì nên lưu bản sao riêng trước khi chạy full.

## Checklist nội dung UI nên có

- Nút `Demo nhanh` cho luồng đọc artifact và giải thích nhanh.
- Nút `Demo full` cho luồng tái tạo artifact, kèm cảnh báo thời gian và ghi đè.
- Thanh tiến trình theo các bước: dependency, feature v3, clipping, normalization, đọc kết quả.
- Log thân thiện: mỗi dòng nên nói app đang làm gì và vì sao bước đó quan trọng.
- Khung kết quả cuối gồm metric chính, bảng so sánh ablation và kết luận bằng ngôn ngữ dễ hiểu.

## P2 run history dashboard and export

The local web app now includes a lightweight run-history dashboard after the recent-run comparison panel. It is intended for demo and audit use, not production analytics.

Dashboard behavior:

- Shows recent run-history rows loaded from `experiments/run_history/index.csv`.
- Allows a simple filter for all runs, quick runs, full runs, or report-grade runs.
- Shows run id, mode, best model, primary metric, runtime, report-grade status, and a summary link when available.
- Keeps non-report-grade runs visible so the presenter can explain why quick/demo runs are not final report evidence.

A Markdown report can also be exported from run history:

```powershell
python tools/export_run_history_report.py --output reports/run_history_report.md
```

Optional filters:

```powershell
python tools/export_run_history_report.py --mode quick --output reports/run_history_quick_report.md
python tools/export_run_history_report.py --report-grade false --output reports/run_history_non_report_grade.md
```

The export uses structured run-history metadata only. It does not read raw signal samples or raw CSV rows.

## Recommended teacher/demo workflow

Use the local web dashboard as the recommended presentation workflow:

```bat
Demo_Durian\CHAY_DEMO.bat
```

Then choose option `[1] Open local web dashboard`. The browser UI is easier to
show to teachers because it keeps the run buttons, status, run history,
explanations, and report links visible in one place.

The four main web training buttons now map explicitly to Phase 1 train profiles:

| Web button | Train profile | Models |
| --- | --- | --- |
| Quick run CPU | `quick_cpu` | `rf,xgb` |
| Quick run GPU | `quick_gpu` | `rf,xgb` |
| Full run CPU | `full_cpu` | `rf,svm,xgb` |
| Full run GPU | `full_gpu` | `rf,svm,xgb` |

Each button calls `src/models/train_model_advanced.py` with `--train-profile`,
`--models`, `--experiment-slug`, and `--run-note`. The demo no longer relies on
legacy implicit inference from `--run-mode` plus `--xgb-device` for these four
buttons.

Quick CPU/GPU runs are fast exploration/demo runs, not final report evidence.
Full CPU/GPU runs are stronger report-grade candidates only when metadata,
warnings, and the run-history audit trail are complete. GPU profiles only affect
XGBoost; Random Forest, SVM, preprocessing, file loading, and reporting still run
on CPU.

After a web training run succeeds, the dashboard runs the Phase 2 comparison
report script:

```bash
python src/evaluation/compare_train_profiles.py
```

The generated Markdown report compares `quick_cpu`, `quick_gpu`, `full_cpu`, and
`full_gpu`. If available, the web UI shows a link to the latest Phase 2 report;
otherwise the path is printed in the run log.

The main training buttons do not automatically rebuild feature or ablation
artifacts. They do not run:

- `src/features/extract_features_v3_all_columns.py`
- `src/utils/analyze_clipping_v3.py`
- `experiments/v4_signal_normalization_ablation/run_signal_normalization_ablation.py`

Treat feature extraction, clipping analysis, and normalization ablation rebuilds
as separate advanced/internal maintenance steps when needed. Do not present
contextual Phase 2 comparisons as confirmed improvements; they are descriptive
checks only.
