# 🍈 Durian Ripeness Classification Project

Dự án nghiên cứu phân loại độ chín sầu riêng dựa trên tín hiệu âm thanh gõ sử dụng Machine Learning (DWT + XGBoost).

## 📂 Cấu trúc thư mục mới
Dự án đã được tổ chức lại theo chuẩn khoa học:
- `data/`: Chứa dữ liệu thô (`raw`), dữ liệu đã xử lý (`processed`) và dữ liệu ngoại lai (`external`).
- `src/`: Mã nguồn chính phân chia theo Feature Extraction, Training và Inference.
- `models/`: Lưu trữ các file model (.pkl) đã huấn luyện thành công.
- `reports/`: Chứa các biểu đồ kết quả và file Đề án tốt nghiệp.
- `references/`: Chứa các bài báo khoa học và slide thuyết trình.

## 🚀 Cách bắt đầu
1. Cài đặt các thư viện cần thiết:
   ```bash
   pip install -r requirements.txt
   ```
2. Trích xuất feature v3 từ toàn bộ cột tín hiệu. Output chính là `data/processed/durian_features_v3_all_columns.csv`:
   ```bash
   python src/features/extract_features_v3_all_columns.py
   ```
3. Chạy ablation chất lượng/clipping bằng group-level CV:
   ```bash
   python src/utils/analyze_clipping_v3.py
   ```
4. Chạy ablation chuẩn hóa tín hiệu v4 bằng group-level CV:
   ```bash
   python experiments/v4_signal_normalization_ablation/run_signal_normalization_ablation.py
   ```

Các script `src/features/extract_features_advanced.py`, `src/models/train_model_advanced.py`, và `src/inference/predict_live_advanced.py` thuộc pipeline kế thừa/v2. Chỉ dùng chúng để tham khảo lịch sử, không xem là luồng mặc định hay kết quả kết luận chính.

Chi tiết xem tại [PROJECT.md](PROJECT.md).
