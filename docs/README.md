# Docs cải tiến dự án sầu riêng

Thư mục này là nguồn tài liệu làm việc mới cho giai đoạn cải tiến dự án. Các file `docx` và `pptx` trong `reports/` và `references/` được xem là tài liệu kế thừa/tham khảo từ người làm trước; kết quả mới nên dựa trên dữ liệu, script và thí nghiệm được kiểm chứng lại trong giai đoạn v3.

## Tài liệu trong thư mục

- `risk-mitigation-plan.md`: kế hoạch khắc phục các rủi ro chính đã phát hiện trong dữ liệu, pipeline và đánh giá mô hình.
- `v3-implementation-checklist.md`: checklist triển khai cụ thể theo từng bước, dùng để theo dõi tiến độ cải tiến.
- `experiment-protocol.md`: quy ước thí nghiệm mới để tránh nhầm lẫn giữa kết quả cũ và kết quả đang cải tiến.
- `data-collection-protocol.md`: schema metadata và quy trình thu dữ liệu mới để tạo train/validation/test độc lập theo `fruit_id`.
- `pipeline-explanation-for-meeting.md`: tài liệu giải thích dễ hiểu cho họp nhóm, gồm việc đã làm, thuật ngữ tiếng Anh, vai trò file, cách chạy và cách đọc kết quả.
- `local-demo-webapp.md`: hướng dẫn dùng website local để bấm `Demo nhanh`/`Demo full`, theo dõi log giải thích và đọc kết quả v4.

## Nguyên tắc làm việc

1. Không lấy accuracy cũ làm kết luận cuối cùng nếu chưa tái lập được bằng pipeline mới.
2. Mọi feature phải truy vết được về `source_file`, `source_column`, `window_id`.
3. Mọi đánh giá mô hình phải tránh rò rỉ dữ liệu giữa các window cùng nguồn.
4. Kết quả đưa vào báo cáo/bài báo phải đi kèm cấu hình dữ liệu, split, model, metric và ngày chạy.

## Bo sung quan ly du lieu va run history

- `data-artifact-storage.md`: ke hoach dua du lieu/model/archive lon ra artifact storage, giu GitHub nhe bang catalog va restore guide.
- `experiment-run-history.md`: cau truc `experiments/run_history/` de ghi quick/full runs, index, metadata va AI/comparison summaries.
- `data/artifacts/artifact_catalog.csv`: catalog hien tai cho cac file lon hon 25 MB, gom size, checksum, GitHub status va huong xu ly.