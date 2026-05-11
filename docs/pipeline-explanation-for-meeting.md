# Giải thích pipeline và kết quả để họp nhóm

Tài liệu này tóm tắt những việc đã làm trong giai đoạn cải tiến v3/v4, giải thích các thuật ngữ tiếng Anh hay dùng, mô tả vai trò các file chính và hướng dẫn cách đọc kết quả sau khi chạy.

## 1. Mục tiêu cải tiến

Dự án phân loại độ chín sầu riêng từ tín hiệu gõ đã có pipeline kế thừa v1/v2. Tuy nhiên khi rà soát lại, pipeline cũ có vài rủi ro:

- CSV thô có nhiều cột tín hiệu, nhưng script cũ chỉ đọc cột đầu tiên bằng `usecols=[0]`.
- Dữ liệu được chia thành nhiều window 2048 mẫu. Nếu chia train/test ngẫu nhiên theo window thì các window cùng nguồn có thể xuất hiện ở cả train và test, gây `data leakage`.
- Kết quả cũ có accuracy cao nhưng chưa đủ chắc để làm kết luận cuối nếu chưa tái lập bằng pipeline chống leakage.
- Tín hiệu có clipping ở biên `-32768` và `32767`, đặc biệt không đều giữa các lớp.
- Chưa có `fruit_id`, nên hiện tại chưa thể kiểm thử độc lập thật sự theo từng trái sầu riêng.

Mục tiêu của v3/v4 là làm pipeline đáng tin hơn: đọc toàn bộ dữ liệu, lưu metadata truy vết, đánh giá bằng group-level CV, và chạy ablation để kiểm tra model có học nhầm tín hiệu phụ như biên độ/lực gõ/gain/clipping hay không.

## 2. Những việc đã làm

### Kiểm kê dữ liệu thô

- Kiểm tra toàn bộ CSV trong `data/raw/[unripe|ripe|mid_ripe]/`.
- Xác nhận mỗi CSV có 2 dòng metadata, dòng 3 là nhãn `U`/`R`/`M`, các dòng sau là tín hiệu số.
- Xác nhận mỗi cột là một tín hiệu/source riêng.
- Tạo báo cáo kiểm kê tại `data/processed/raw_inventory_v3.csv`.

Kết quả kiểm kê:

| Mục | Kết quả |
|---|---:|
| Số file CSV raw | 11 |
| Số tín hiệu/source | 545 |
| Window size | 2048 samples |
| Tổng số window tạo được | 52,320 |
| Tổng số feature mỗi window | 69 |
| Metadata mỗi window | 10 cột |

### Tạo feature dataset v3

Script mới:

```powershell
C:\Users\chau1\AppData\Local\Python\pythoncore-3.14-64\python.exe src\features\extract_features_v3_all_columns.py
```

Output chính:

```text
data/processed/durian_features_v3_all_columns.csv
```

Feature file này có:

- `52,320` dòng.
- `79` cột, gồm `10` metadata và `69` feature.
- `group_id` để chống leakage giữa các window cùng nguồn.
- `clip_count` và `clip_ratio` để phân tích clipping.

Phân bố nhãn:

| Lớp | Label | Số window |
|---|---:|---:|
| Xanh | 0 | 17,280 |
| Chin | 1 | 17,280 |
| Vua | 2 | 17,760 |

### Chạy lại thí nghiệm v4

Đã chạy lại 2 nhóm thí nghiệm chính:

1. `v4_signal_quality_ablation`: phân tích clipping và ảnh hưởng của clipping.
2. `v4_signal_normalization_ablation`: kiểm tra model có phụ thuộc vào biên độ/năng lượng/lực gõ/gain hay không.

Cả hai experiment đã chạy thành công bằng Python 3.14 và tái tạo artifact chính.

## 3. Luồng chạy hiện tại

Luồng pipeline hiện tại:

```text
Raw CSV nhiều cột
→ kiểm kê dữ liệu thô
→ đọc toàn bộ cột tín hiệu
→ chia mỗi tín hiệu thành window 2048 samples
→ trích 69 feature bằng DWT + thống kê
→ gắn metadata: source_file, source_column, window_id, group_id, clip_ratio
→ đánh giá bằng group-level 5-fold cross-validation
→ lưu metrics, confusion matrix, feature importance, snapshot
```

Điểm khác với pipeline cũ:

- Pipeline cũ chỉ đọc cột đầu tiên; pipeline v3 đọc toàn bộ cột.
- Pipeline cũ đánh giá theo window-level CV; pipeline mới dùng group-level CV.
- Pipeline mới không đưa metadata truy vết vào `X`.
- Pipeline mới có snapshot và metadata tái lập trong `experiments/`.

## 4. Giải thích thuật ngữ tiếng Anh

| Thuật ngữ | Giải thích dễ hiểu |
|---|---|
| `Pipeline` | Toàn bộ chuỗi xử lý từ dữ liệu thô đến kết quả model. |
| `Raw CSV` | File dữ liệu gốc chưa xử lý. |
| `Signal` | Một chuỗi tín hiệu âm thanh/rung thu được khi gõ sầu riêng. Trong dữ liệu này, mỗi cột CSV được xem là một signal/source. |
| `Source` | Nguồn tạo ra window, thường là một cột tín hiệu trong một file CSV. |
| `Window` | Một đoạn nhỏ cắt ra từ tín hiệu dài. Ở đây mỗi window có 2048 mẫu. |
| `Feature` | Đặc trưng số được tính từ window, dùng làm đầu vào cho model. Ví dụ năng lượng, RMS, entropy, skewness. |
| `Metadata` | Thông tin truy vết, không phải feature chính. Ví dụ `source_file`, `source_column`, `window_id`, `group_id`. |
| `Label` | Nhãn lớp cần dự đoán: Xanh, Chin, Vua. |
| `DWT` | Discrete Wavelet Transform, biến đổi wavelet rời rạc. Dùng để phân tích tín hiệu theo nhiều mức tần số. |
| `Wavelet db2` | Loại wavelet Daubechies-2 dùng để trích đặc trưng tín hiệu. |
| `Model` | Thuật toán học máy dùng để phân loại độ chín. |
| `Random Forest` | Mô hình gồm nhiều cây quyết định, kết hợp kết quả để phân loại. Đây là model chính trong các ablation v4. |
| `XGBoost` | Thuật toán boosting mạnh, từng dùng trong pipeline v2 kế thừa. |
| `SMOTE` | Kỹ thuật tạo mẫu giả để cân bằng dữ liệu. Có trong pipeline v2, nhưng v4 hiện không dùng SMOTE. |
| `Cross-validation` | Cách đánh giá model bằng cách chia dữ liệu thành nhiều fold train/test. |
| `StratifiedGroupKFold` | Cách chia cross-validation vừa giữ phân bố nhãn tương đối cân bằng, vừa đảm bảo cùng một group không nằm ở cả train và test. |
| `Group-level CV` | Đánh giá theo group, tránh để window cùng nguồn lọt vào cả train và test. |
| `Window-level CV` | Đánh giá theo từng window riêng lẻ. Cách này dễ bị leakage với dữ liệu hiện tại. |
| `Data leakage` | Rò rỉ dữ liệu, nghĩa là thông tin từ test vô tình xuất hiện trong train, làm kết quả đẹp giả. |
| `Ablation` | Thí nghiệm bỏ hoặc thay đổi một yếu tố để xem yếu tố đó ảnh hưởng thế nào đến kết quả. |
| `Normalization` | Chuẩn hóa tín hiệu, ví dụ chia theo RMS hoặc peak để giảm ảnh hưởng âm lượng/lực gõ. |
| `Remove DC` | Trừ giá trị trung bình của tín hiệu để loại bỏ độ lệch nền. |
| `RMS` | Root Mean Square, đại lượng thể hiện mức năng lượng/biên độ trung bình của tín hiệu. |
| `Peak` | Giá trị biên độ lớn nhất theo trị tuyệt đối. |
| `Clipping` | Tín hiệu bị chạm biên số, ví dụ `-32768` hoặc `32767`, làm méo tín hiệu. |
| `clip_ratio` | Tỷ lệ mẫu bị clipping trong một window hoặc nhóm dữ liệu. |
| `Accuracy` | Tỷ lệ dự đoán đúng tổng thể. |
| `F1-macro` | Trung bình F1 của từng lớp, coi các lớp quan trọng như nhau. Phù hợp hơn accuracy khi muốn cân bằng giữa các lớp. |
| `Precision` | Trong các mẫu model dự đoán là một lớp, có bao nhiêu mẫu thật sự đúng lớp đó. |
| `Recall` | Trong các mẫu thật sự thuộc một lớp, model tìm đúng được bao nhiêu. |
| `Balanced accuracy` | Accuracy đã cân bằng theo lớp, hữu ích khi dữ liệu lệch lớp. |
| `Confusion matrix` | Ma trận cho biết lớp nào bị dự đoán nhầm sang lớp nào. |
| `Feature importance` | Mức độ quan trọng tương đối của từng feature đối với model. |
| `Artifact` | File kết quả sinh ra sau khi chạy thí nghiệm, ví dụ CSV metric, ảnh confusion matrix, JSON metadata. |
| `Snapshot` | Bản ghi cấu hình và kết quả chính của một experiment để tái lập về sau. |

## 5. Vai trò các thư mục và file chính

| File/thư mục | Nhiệm vụ |
|---|---|
| `data/raw/` | Chứa dữ liệu CSV thô. Không sửa trực tiếp. |
| `data/processed/raw_inventory_v3.csv` | Báo cáo kiểm kê dữ liệu thô: số file, số cột, số window, clipping. |
| `data/processed/durian_features_v3_all_columns.csv` | Feature dataset chính của v3/v4, tạo từ toàn bộ cột tín hiệu. |
| `data/processed/source_metadata_template.csv` | Template để sau này điền `fruit_id` và metadata thu mẫu thật. |
| `src/features/extract_features_v3_all_columns.py` | Script trích feature v3 từ toàn bộ cột CSV. |
| `src/features/extract_features_advanced.py` | Script feature kế thừa/v2, chủ yếu dùng lại hàm trích 69 feature; không còn là luồng chạy chính. |
| `src/utils/analyze_clipping_v3.py` | Script phân tích clipping và chạy clipping ablation bằng group-level CV. |
| `experiments/v4_signal_quality_ablation/` | Thư mục chứa artifact của thí nghiệm clipping/quality. |
| `experiments/v4_signal_normalization_ablation/` | Thư mục chứa artifact của thí nghiệm normalization/scale-dependent features. |
| `experiments/*/metrics_summary.csv` | Bảng metric tổng hợp chính của experiment. |
| `experiments/*/classification_report.csv` | Precision, recall, F1 từng lớp. |
| `experiments/*/confusion_matrix_group_cv.png` | Confusion matrix chuẩn để đưa vào báo cáo. |
| `experiments/*/feature_importance.csv` | Bảng feature importance. |
| `experiments/*/fold_assignments.csv` | Group nào nằm trong fold nào; dùng để kiểm tra không overlap train/test. |
| `experiments/*/snapshot.json` | Mô tả experiment, dữ liệu, split, model, metric và artifact. |
| `experiments/*/training_metadata.json` | Metadata chi tiết để tái lập quá trình chạy. |
| `docs/risk-mitigation-plan.md` | Kế hoạch xử lý các rủi ro nghiên cứu. |
| `docs/v3-implementation-checklist.md` | Checklist theo dõi các hạng mục đã làm và còn mở. |
| `docs/experiment-protocol.md` | Quy ước đặt tên, lưu artifact và báo cáo thí nghiệm. |
| `docs/data-collection-protocol.md` | Quy trình thu metadata mới để có test độc lập theo `fruit_id`. |
| `.ai-context/journal/` | Nhật ký làm việc chi tiết theo ngày. |

## 6. Cách chạy thủ công

Mở PowerShell tại `D:\NguyenBaoChau_DurianSoundAI`:

```powershell
cd D:\NguyenBaoChau_DurianSoundAI
```

Máy hiện nên chạy bằng Python 3.14 explicit path:

```powershell
C:\Users\chau1\AppData\Local\Python\pythoncore-3.14-64\python.exe
```

Kiểm tra thư viện:

```powershell
C:\Users\chau1\AppData\Local\Python\pythoncore-3.14-64\python.exe -c "import numpy, pandas, pywt, scipy, sklearn, xgboost, imblearn, matplotlib, seaborn, joblib; print('OK')"
```

Trích feature v3:

```powershell
C:\Users\chau1\AppData\Local\Python\pythoncore-3.14-64\python.exe src\features\extract_features_v3_all_columns.py
```

Chạy clipping ablation:

```powershell
$env:MPLCONFIGDIR="D:\NguyenBaoChau_DurianSoundAI\.mplconfig"
C:\Users\chau1\AppData\Local\Python\pythoncore-3.14-64\python.exe src\utils\analyze_clipping_v3.py
```

Chạy normalization ablation, bước này lâu hơn:

```powershell
$env:MPLCONFIGDIR="D:\NguyenBaoChau_DurianSoundAI\.mplconfig"
C:\Users\chau1\AppData\Local\Python\pythoncore-3.14-64\python.exe experiments\v4_signal_normalization_ablation\run_signal_normalization_ablation.py
```

Xem nhanh kết quả:

```powershell
Import-Csv experiments\v4_signal_quality_ablation\metrics_summary.csv | Format-Table -AutoSize
Import-Csv experiments\v4_signal_normalization_ablation\metrics_summary.csv | Format-Table -AutoSize
```

## 7. Cách đọc kết quả clipping ablation

File chính:

```text
experiments/v4_signal_quality_ablation/metrics_summary.csv
```

Kết quả sau lần chạy lại:

| Cấu hình | Số window | Số feature | F1-macro | Accuracy | Ý nghĩa |
|---|---:|---:|---:|---:|---|
| All windows | 52,320 | 69 | 0.8409 | 0.8412 | Mốc chính, dùng toàn bộ window. |
| Drop clip_ratio > 5% | 48,063 | 69 | 0.8327 | 0.8324 | Loại window clipping cao làm giảm nhẹ kết quả. |
| Keep + high-clip flag | 52,320 | 70 | 0.8412 | 0.8415 | Thêm cờ clipping gần như không cải thiện đáng kể. |

Giải thích:

- Clipping phân bố không đều theo lớp:
  - Xanh: `0.2017%`.
  - Chin: `2.6092%`.
  - Vua: `1.6433%`.
- Lớp Chin và Vua bị clipping nhiều hơn Xanh, nên clipping vẫn là rủi ro chất lượng dữ liệu.
- Khi bỏ window có clipping cao, F1 giảm từ `0.8409` xuống `0.8327`. Điều này không chứng minh clipping là tín hiệu tốt; nó có thể cho thấy các window clipping cao đang chứa thông tin liên quan đến lớp hoặc việc loại bỏ làm thay đổi phân bố dữ liệu.
- Khi thêm cờ `high_clip_gt_5pct`, F1 chỉ tăng rất nhỏ từ `0.8409` lên `0.8412`, nên chưa thấy bằng chứng mạnh rằng model đang trực tiếp tận dụng cờ clipping.

Câu trình bày nên dùng:

```text
Clipping có tương quan với lớp nên là rủi ro chất lượng dữ liệu. Tuy nhiên trong thí nghiệm này, loại clipping cao không cải thiện metric và cờ high-clip gần như không giúp model. Vì vậy cần ghi clipping là hạn chế dữ liệu, nhưng chưa thể kết luận model chỉ học clipping.
```

## 8. Cách đọc kết quả normalization ablation

File chính:

```text
experiments/v4_signal_normalization_ablation/metrics_summary.csv
```

Kết quả sau lần chạy lại:

| Cấu hình | Số feature | F1-macro | Accuracy | Ý nghĩa |
|---|---:|---:|---:|---|
| Original full features | 69 | 0.8409 | 0.8412 | Mốc chính, giữ toàn bộ feature gốc. |
| Remove DC | 69 | 0.8401 | 0.8404 | Gần như không đổi, offset nền không phải yếu tố lớn. |
| RMS normalization | 69 | 0.8054 | 0.8035 | Chuẩn hóa theo RMS làm giảm kết quả. |
| Peak normalization | 69 | 0.7979 | 0.7959 | Chuẩn hóa theo peak làm giảm kết quả. |
| Drop scale-dependent features | 23 | 0.7796 | 0.7774 | Bỏ feature phụ thuộc biên độ/năng lượng làm giảm nhiều nhất. |

Giải thích:

- Nếu model chỉ học hình dạng tín hiệu liên quan đến độ chín, việc chuẩn hóa RMS/peak hoặc bỏ feature biên độ không nên làm giảm quá nhiều.
- Nhưng kết quả giảm rõ, nhất là khi bỏ feature phụ thuộc thang đo, từ F1 `0.8409` xuống `0.7796`.
- Điều này cho thấy model có thể đang dựa đáng kể vào biên độ, năng lượng, gain hoặc lực gõ.
- Đây không phải lỗi ngay lập tức, vì biên độ cũng có thể liên quan đến độ chín. Nhưng nếu biên độ bị ảnh hưởng bởi cách gõ hoặc thiết bị, model có thể kém khi gặp dữ liệu mới.

Câu trình bày nên dùng:

```text
Normalization ablation cho thấy hiệu năng giảm khi loại bỏ thông tin biên độ/năng lượng. Vì vậy mô hình hiện có thể đang dùng một phần tín hiệu liên quan đến lực gõ hoặc gain. Cần thu thêm metadata và test độc lập theo trái/phiên thu trước khi kết luận cuối cùng.
```

## 9. Vì sao kết quả hiện tại đáng tin hơn pipeline cũ

Kết quả hiện tại đáng tin hơn vì:

- Đọc toàn bộ cột tín hiệu thay vì chỉ cột đầu tiên.
- Có metadata truy vết từng window về file, cột và nguồn.
- Dùng `group_id` để giảm leakage giữa train và test.
- Có `fold_assignments.csv` để kiểm tra group nào nằm trong fold nào.
- Có `snapshot.json` và `training_metadata.json` để tái lập experiment.
- Có ablation để kiểm tra rủi ro clipping và biên độ/năng lượng.

Nhưng vẫn cần nói rõ hạn chế:

- Đây là group-level CV theo `source_file + source_column`, chưa phải independent fruit-level test.
- Dữ liệu cũ chưa có `fruit_id`, chưa có thông tin giống, thiết bị, người gõ, phiên thu.
- Kết luận cuối cùng cần dữ liệu mới có metadata thật và test độc lập theo trái sầu riêng.

## 10. Phần nói ngắn gọn trong buổi họp

Bạn có thể trình bày như sau:

```text
Em đã rà lại pipeline cũ và phát hiện dữ liệu CSV thực tế có nhiều cột tín hiệu, trong khi script cũ chỉ đọc cột đầu tiên. Vì vậy em tạo pipeline v3 để đọc toàn bộ cột, chia window 2048 mẫu, trích 69 feature bằng DWT db2 và lưu thêm metadata truy vết như source_file, source_column, window_id, group_id và clip_ratio.

Sau đó em đánh giá lại bằng group-level 5-fold CV để giảm data leakage giữa các window cùng nguồn. Kết quả baseline hiện đạt F1-macro khoảng 0.8409 và accuracy khoảng 0.8412.

Em cũng chạy hai nhóm ablation. Nhóm clipping cho thấy clipping phân bố không đều theo lớp, đặc biệt cao hơn ở Chin và Vua, nhưng việc thêm cờ clipping gần như không cải thiện model. Nhóm normalization cho thấy khi chuẩn hóa RMS/peak hoặc bỏ feature biên độ/năng lượng thì F1 giảm, nên model có thể đang dựa một phần vào thông tin biên độ hoặc lực gõ.

Kết luận hiện tại là pipeline mới đáng tin hơn pipeline cũ vì đọc đủ dữ liệu, chống leakage tốt hơn và có artifact tái lập. Tuy nhiên đây vẫn chưa phải test độc lập theo từng trái sầu riêng, vì dữ liệu cũ chưa có fruit_id. Bước tiếp theo là thu metadata thật theo trái/phiên thu để đánh giá independent fruit-level test.
```

## 11. Câu trả lời cho các câu hỏi dễ gặp

### Vì sao không dùng accuracy cũ 93.30% làm kết luận chính?

Vì kết quả đó thuộc pipeline v2 kế thừa. Pipeline đó có nguy cơ đọc thiếu dữ liệu và đánh giá theo window-level CV, dễ có data leakage. Kết quả mới dùng group-level CV nên thận trọng hơn.

### Vì sao F1-macro quan trọng?

F1-macro tính trung bình theo từng lớp, tránh việc một lớp nhiều mẫu lấn át kết quả. Với bài toán 3 lớp Xanh, Chin, Vua, F1-macro giúp nhìn công bằng hơn accuracy.

### Vì sao phải dùng group-level CV?

Vì một tín hiệu dài được cắt thành nhiều window. Các window cùng source rất giống nhau. Nếu cùng source xuất hiện ở cả train và test thì model có thể nhận ra source thay vì học độ chín.

### Vì sao cần `fruit_id`?

`group_id = source_file + source_column` chỉ là group tạm. Nếu một trái sầu riêng có nhiều lần gõ hoặc nhiều cột/source khác nhau, group tạm chưa chắc gom hết cùng một trái. `fruit_id` giúp tạo test độc lập thật sự theo trái.

### Kết quả 0.8409 có thấp hơn v2 không?

Có thể thấp hơn số cũ, nhưng đáng tin hơn vì đánh giá chặt hơn. Khi chống leakage và đọc đủ dữ liệu, metric thường giảm so với pipeline lỏng hơn. Đây là điều bình thường trong nghiên cứu.

### Model hiện có dùng được chưa?

Dùng được để báo cáo tiến độ kỹ thuật và làm baseline nghiên cứu. Chưa nên tuyên bố là hệ thống phân loại cuối cùng ngoài thực tế nếu chưa có test độc lập theo trái/phiên thu.
