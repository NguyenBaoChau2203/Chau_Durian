# Quy ước thí nghiệm mới

## Mục đích

File này quy định cách đặt tên, chạy và lưu kết quả thí nghiệm từ giai đoạn cải tiến v3 trở đi. Mục tiêu là tránh nhầm lẫn giữa kết quả kế thừa từ tài liệu cũ và kết quả mới có thể tái lập.

## Quy tắc đặt tên experiment

Tên thư mục nên có dạng:

```text
experiments/v{number}_{short_description}/
```

Ví dụ:

```text
experiments/v3_all_columns_group_cv/
experiments/v4_signal_normalization_ablation/
experiments/v5_feature_selection/
```

## File bắt buộc trong mỗi experiment

- `snapshot.json`: mô tả thí nghiệm ở mức cao.
- `training_metadata.json`: cấu hình model, metric, số mẫu, số feature.
- `feature_schema.json`: danh sách feature và cột metadata.
- `classification_report.csv`: precision/recall/F1 từng lớp.
- `confusion_matrix_group_cv.png`: confusion matrix của đánh giá chính bằng group-level CV.
- `fold_assignments.csv`: group nào nằm trong fold nào.
- `notes.md`: nhận xét nhanh sau khi chạy.

Ghi chú: nếu experiment cũ còn file `confusion_matrix.png`, xem đó là alias kế thừa. Từ v3/v4 trở đi, artifact chuẩn để đưa vào báo cáo là `confusion_matrix_group_cv.png` để tránh nhầm với confusion matrix của các cấu hình ablation phụ.

## Metric chính

Metric chính nên là:

```text
F1-macro trên group-level cross-validation
```

Lý do: dữ liệu có nhiều window từ cùng một tín hiệu nguồn. F1-macro phù hợp hơn accuracy khi số lượng mẫu giữa các lớp không hoàn toàn cân bằng.

## Metric phụ

- Accuracy.
- Balanced accuracy.
- Precision từng lớp.
- Recall từng lớp.
- Confusion matrix.
- Feature importance hoặc SHAP nếu có.

## Quy tắc split dữ liệu

Không chia ngẫu nhiên theo từng window cho kết quả chính. Phải chia theo group:

```text
group_id = source_file + source_column
```

Nếu sau này có `fruit_id`, dùng:

```text
group_id = fruit_id
```

## Quy tắc báo cáo kết quả

Một kết quả chỉ được đưa vào báo cáo chính nếu có đủ:

1. Feature file tạo ra từ script cụ thể.
2. Metadata ghi số mẫu và phân bố nhãn.
3. Cách split rõ ràng.
4. Metric chính/phụ.
5. Confusion matrix.
6. Ngày chạy thí nghiệm.

## Cách ghi kết luận

Kết luận nên dùng ngôn ngữ thận trọng:

- Nên viết: "Trong thiết lập group-level cross-validation, mô hình đạt..."
- Tránh viết: "Mô hình nhận diện chính xác..." nếu chưa có test set độc lập.
- Nếu kết quả window-level cao hơn group-level, phải giải thích nguy cơ data leakage.

## Quan hệ với tài liệu cũ

Các file `docx` và `pptx` từ người làm trước được dùng để:

- tham khảo cách trình bày;
- tham khảo tổng quan nghiên cứu;
- đối chiếu phương pháp cũ;
- kế thừa phần lý thuyết nếu còn phù hợp.

Không dùng các số liệu cũ làm kết quả cuối cùng nếu chưa tái lập bằng pipeline mới.
