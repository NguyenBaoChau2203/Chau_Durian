# Kế hoạch khắc phục rủi ro cho dự án phân loại độ chín sầu riêng

## Mục tiêu

Mục tiêu của giai đoạn cải tiến là xây lại pipeline dữ liệu và đánh giá mô hình theo hướng đáng tin cậy hơn về mặt nghiên cứu. Trọng tâm không phải tăng accuracy bằng mọi giá, mà là đảm bảo mô hình học tín hiệu liên quan đến trạng thái sầu riêng, không học nhầm điều kiện thu âm, cách chia dữ liệu hoặc lỗi tiền xử lý.

## Rủi ro 1: Script hiện tại chỉ đọc cột đầu tiên của CSV

### Dấu hiệu

Các file CSV thô có nhiều cột. Hàng thứ 3 chứa nhãn dạng `U`, `R`, `M`; các hàng sau là chuỗi số tín hiệu. Tuy nhiên script hiện tại đọc dữ liệu bằng `usecols=[0]`, nghĩa là chỉ lấy cột đầu tiên của mỗi file.

### Tác động

- Bỏ qua phần lớn dữ liệu thô.
- Feature file hiện tại chỉ phản ánh một phần rất nhỏ của bộ dữ liệu.
- Kết quả model có thể không đại diện cho toàn bộ dữ liệu.

### Cách khắc phục

1. Viết lại bước đọc CSV để dùng toàn bộ cột tín hiệu.
2. Bỏ 3 hàng đầu nếu chúng là metadata/nhãn.
3. Xem mỗi cột là một tín hiệu/mẫu riêng, trừ khi có bằng chứng khác.
4. Lưu metadata cho từng window:
   - `source_file`
   - `source_column`
   - `raw_label`
   - `label`
   - `window_id`
   - `start_sample`
   - `end_sample`

### Tiêu chí hoàn tất

- Feature file mới có thêm các cột truy vết nguồn.
- Số lượng tín hiệu được ghi nhận khớp với số cột trong dữ liệu thô.
- Số window kỳ vọng được tính và đối chiếu trước/sau trích xuất.

## Rủi ro 2: Data leakage do chia ngẫu nhiên theo window

### Dấu hiệu

Một tín hiệu dài được chia thành nhiều window 2048 mẫu. Nếu dùng `StratifiedKFold` trên từng window, các window cùng nguồn có thể xuất hiện đồng thời ở train và test.

### Tác động

- Accuracy bị cao giả.
- Mô hình có thể chỉ nhận ra đặc điểm riêng của file/cột, không khái quát sang trái sầu riêng mới.

### Cách khắc phục

1. Tạo `group_id = source_file + source_column`.
2. Dùng `StratifiedGroupKFold` nếu môi trường scikit-learn hỗ trợ.
3. Nếu không, dùng `GroupKFold` và kiểm tra phân bố nhãn thủ công.
4. Báo cáo song song hai kết quả:
   - window-level CV: chỉ để tham khảo
   - group-level CV: metric chính

### Tiêu chí hoàn tất

- Không có `group_id` nào xuất hiện đồng thời trong train và test.
- Báo cáo chính dùng group-level CV.
- Confusion matrix và classification report được tạo từ split chống leakage.

## Rủi ro 3: Mô hình học âm lượng/lực gõ thay vì độ chín

### Dấu hiệu

Các feature quan trọng nhất hiện liên quan mạnh đến năng lượng và biên độ như `Raw_RMS`, `Raw_Energy`, `L3_cA_RMS`, `L3_cA_Energy`.

### Tác động

Nếu lực gõ, khoảng cách cảm biến, gain hoặc clipping khác nhau giữa lớp, mô hình có thể học điều kiện thu âm thay vì độ chín.

### Cách khắc phục

1. Tạo hai bộ feature để so sánh:
   - bộ A: giữ nguyên biên độ
   - bộ B: chuẩn hóa từng tín hiệu/window trước khi trích feature
2. Thử các chuẩn hóa:
   - remove DC: trừ mean
   - RMS normalization
   - peak normalization
   - robust scaling theo median/IQR
3. Báo cáo ablation:
   - có energy/RMS
   - bỏ energy/RMS
   - chỉ dùng energy ratio và đặc trưng dạng phổ
4. Kiểm tra feature importance sau chuẩn hóa.

### Tiêu chí hoàn tất

- Có bảng so sánh model trước/sau chuẩn hóa.
- Nếu accuracy giảm mạnh sau khi bỏ feature biên độ, cần thảo luận rõ trong báo cáo.
- Feature quan trọng không chỉ tập trung vào năng lượng tuyệt đối.

## Rủi ro 4: Tín hiệu bị clipping ở biên số

### Dấu hiệu

Dữ liệu có nhiều giá trị chạm `-32768` và `32767`, đặc biệt ở một số lớp.

### Tác động

- Tín hiệu bị méo.
- Clipping khác nhau theo nhãn có thể trở thành dấu hiệu giả.
- Feature như max, min, peak-to-peak, energy có thể bị lệch.

### Cách khắc phục

1. Tính tỷ lệ clipping cho từng `source_file`, `source_column`, `window_id`.
2. Gắn thêm feature/chỉ báo `clip_ratio`.
3. Tạo ngưỡng loại bỏ hoặc đánh dấu window:
   - `clip_ratio <= 1%`: dùng bình thường
   - `1% < clip_ratio <= 5%`: dùng nhưng đánh dấu
   - `clip_ratio > 5%`: cân nhắc loại khỏi training chính
4. Chạy so sánh model:
   - dùng tất cả window
   - loại window clipping cao

### Tiêu chí hoàn tất

- Có bảng clipping theo lớp.
- Có quyết định rõ window nào bị loại hoặc giữ.
- Báo cáo nêu ảnh hưởng của clipping đến kết quả.

## Rủi ro 5: Metadata/model/result không đồng bộ

### Dấu hiệu

Feature hiện tại có 1056 dòng, nhưng metadata trong `models/training_metadata.json` ghi 1728 mẫu. Metadata trong `experiments/v2_advanced_xgboost` lại ghi 672 mẫu.

### Tác động

- Khó biết accuracy nào thuộc dữ liệu nào.
- Dễ đưa nhầm kết quả cũ vào báo cáo mới.
- Không tái lập được thí nghiệm.

### Cách khắc phục

1. Mỗi lần chạy thí nghiệm tạo một thư mục riêng trong `experiments/`.
2. Mỗi thí nghiệm lưu:
   - `snapshot.json`
   - `training_metadata.json`
   - `feature_schema.json`
   - `classification_report.csv`
   - `confusion_matrix.png`
   - `feature_importance.csv`
3. Metadata bắt buộc có:
   - ngày chạy
   - git commit hoặc trạng thái source
   - đường dẫn feature file
   - số dòng, số feature, phân bố nhãn
   - cách split
   - model params
   - metric chính/phụ

### Tiêu chí hoàn tất

- Kết quả v3 có thể tái lập từ script.
- Không dùng chung `models/training_metadata.json` làm nguồn kết luận duy nhất.
- Báo cáo chỉ trích dẫn kết quả có snapshot đầy đủ.

## Rủi ro 6: Thiếu bộ test độc lập theo trái/mẫu mới

### Dấu hiệu

Dữ liệu hiện được chia từ các tín hiệu dài. Chưa thấy thông tin định danh trái sầu riêng, lần thu, thiết bị, người gõ hoặc phiên thu.

### Tác động

Mô hình có thể tốt trên dữ liệu cùng phiên thu nhưng yếu khi gặp trái mới hoặc điều kiện thu mới.

### Cách khắc phục

1. Nếu còn dữ liệu gốc, bổ sung bảng metadata:
   - `fruit_id`
   - giống sầu riêng
   - trạng thái nhãn
   - ngày thu
   - thiết bị
   - vị trí gõ
   - số lần gõ
2. Nếu chưa có `fruit_id`, dùng `source_file + source_column` làm group tạm.
3. Khi thu dữ liệu mới, dành riêng một phần làm test set độc lập, không dùng trong tuning.

### Tiêu chí hoàn tất

- Có `group_id` tối thiểu cho từng tín hiệu.
- Có quy tắc chia train/validation/test rõ ràng.
- Có một bộ test độc lập cho kết quả cuối cùng nếu dữ liệu cho phép.

## Thứ tự ưu tiên

1. Sửa đọc dữ liệu toàn bộ cột và lưu metadata nguồn.
2. Tạo feature file v3 từ toàn bộ dữ liệu.
3. Đánh giá lại bằng group-level CV.
4. Phân tích clipping và chuẩn hóa tín hiệu.
5. Chạy ablation để kiểm tra mô hình có phụ thuộc quá nhiều vào năng lượng hay không.
6. Tạo snapshot thí nghiệm đầy đủ.
7. Chỉ sau đó mới cập nhật số liệu vào báo cáo/bài báo.
