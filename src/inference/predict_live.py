import os
import random
import time
import numpy as np
import pandas as pd
import pywt
import joblib
from scipy.stats import entropy
from pathlib import Path

def calculate_shannon_entropy(signal):
    """Tính toán ngưỡng Entropy an toàn"""
    signal = np.nan_to_num(signal)
    sig_abs = np.abs(signal)
    sig_sum = np.sum(sig_abs)
    if sig_sum == 0:
        return 0.0
    probabilities = sig_abs / sig_sum
    ent = entropy(probabilities)
    return 0.0 if np.isnan(ent) else ent

def main():
    print("\n" + "="*65)
    print(" AI DEMO: HỆ THỐNG PHÂN LOẠI SẦU RIÊNG DỰA VÀO ÂM THANH GÕ")
    print("="*65)
    
    base_dir = Path(__file__).resolve().parents[2]
    model_path = base_dir / "models" / "rf_durian_model.pkl"
    raw_dir = base_dir / "data" / "raw"
    
    # 1. Tải Model đã được huấn luyện
    if not model_path.exists():
        print(f"[!] Lỗi: Không tìm thấy model tại {model_path}")
        return
        
    print("\n[+] Đang tải mô hình Random Forest (Pre-trained Model)...")
    time.sleep(1) # Chờ 1 chút tạo hiệu ứng hồi hộp
    model = joblib.load(model_path)
    
    # 2. Lấy danh sách toàn bộ các file .csv gốc
    labels_map = {"unripe": 0, "ripe": 1, "mid_ripe": 2}
    reverse_map = {0: "XANH (Unripe)", 1: "CHÍN (Ripe)", 2: "VỪA (Mid-ripe)"}
    
    all_files = []
    for folder, label in labels_map.items():
        folder_path = raw_dir / folder
        if folder_path.exists():
            for f in folder_path.glob("*.csv"):
                all_files.append((f, folder, label))
                
    if not all_files:
        print("[!] Không tìm thấy file CSV nào để chạy Demo.")
        return
        
    # Khách quan: Bốc đại 1 file ngẫu nhiên để Test thay vì chọn sẵn
    test_file, true_folder, true_label = random.choice(all_files)
    
    print(f"\n[+] Trích xuất ngẫu nhiên 1 file âm thanh: {test_file.name}")
    print(f"    -> Nhãn đúng trong thực tế: {true_folder.upper()}")
    time.sleep(1.5)

    # 3. Đọc dữ liệu và chia khung (Windowing)
    print("\n[+] Đang xử lý Windowing và trích xuất đặc trưng Wavelet DWT (db2)...")
    df = pd.read_csv(test_file, usecols=[0], header=None, low_memory=False)
    signal_data = pd.to_numeric(df.iloc[:, 0], errors='coerce').dropna().values.copy()
    
    window_size = 2048
    n_samples = len(signal_data)
    n_windows = n_samples // window_size
    
    if n_windows == 0:
        print("[!] File quá ngắn, không đủ 1 khung tín hiệu.")
        return
        
    features_list = []
    for i in range(n_windows):
        start_idx = i * window_size
        end_idx = start_idx + window_size
        windowed_signal = signal_data[start_idx:end_idx]
        
        # Biến đổi DWT Wavelet
        cA, cD = pywt.dwt(windowed_signal, 'db2')
        
        features_list.append([
            calculate_shannon_entropy(cA),
            np.mean(cA),
            np.var(cA, ddof=1) if len(cA)>1 else 0,
            np.std(cA, ddof=1) if len(cA)>1 else 0,
            np.max(cA),
            np.min(cA)
        ])
        
    # 4. Yêu cầu AI dự đoán (Voting)
    print(f"    -> Đã trích xuất được {n_windows} khung tín hiệu con.")
    print("    -> AI đang tiến hành chạy phân loại...")
    time.sleep(2)
    
    # Dự đoán trên từng khung một
    X_test = pd.DataFrame(features_list, columns=["Entropy", "Mean", "Variance", "StdDev", "Max", "Min"])
    predictions = model.predict(X_test)
    
    # Bầu chọn (Majority vote) -> Có khung đoán chín, có khung đoán xanh, xem số đông là gì
    pred_counts = pd.Series(predictions).value_counts()
    final_pred = pred_counts.idxmax()
    confidence = (pred_counts.max() / n_windows) * 100
    
    print("\n" + "="*65)
    print(" >>> KẾT QUẢ DỰ ĐOÁN TỪ HỆ THỐNG AI <<<")
    print("="*65)
    print(f" ▸ Trái sầu riêng này thuộc loại : {reverse_map[final_pred]}")
    print(f" ▸ Độ tự tin (Tỷ lệ đồng thuận)  : {confidence:.2f} %")
    
    if final_pred == true_label:
        print("\n => KẾT LUẬN: AI DỰ ĐOÁN TRÚNG PHÓC! (Hoạt động hoàn hảo)")
    else:
        print("\n => KẾT LUẬN: AI DỰ ĐOÁN SAI. (Cần học thêm)")
    print("="*65 + "\n")

if __name__ == "__main__":
    main()
