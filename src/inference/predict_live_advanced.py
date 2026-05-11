"""
predict_live_advanced.py
=========================
Demo d   o n n ng cao   D ng model XGBoost + SMOTE + 69 features.

N ng c p so v i predict_live.py (b n g c):
  - D ng multi-level DWT (Level 1-3) + features t  c  cA v  cD
  - Hi n th  predict_proba()   x c su t t ng l p thay v  ch  voting
  - D ng model t t nh t    c ch n t   ng (t  train_model_advanced.py)
  - Hi n th  r  r ng Before/After so v i b n g c
"""

import os
import random
import sys
import time
import json
import numpy as np
import pandas as pd
import pywt
import joblib
from scipy.stats import entropy, skew, kurtosis
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.features.extract_features_advanced import (  # noqa: E402
    extract_window_features as canonical_extract_window_features,
)
from src.features.extract_features_v3_all_columns import (  # noqa: E402
    MAX_LEVEL,
    RAW_LABEL_TO_LABEL,
    WAVELET,
    WINDOW_SIZE,
    clean_feature_values,
    detect_csv_structure,
    get_column_raw_label,
    read_signal_frame,
)


def count_csv_rows(path: Path) -> int:
    if not path.exists():
        return 0
    with path.open("r", encoding="utf-8-sig", errors="replace") as handle:
        return max(sum(1 for _ in handle) - 1, 0)


# ==============================================================================
# H m tr ch xu t features (copy t  extract_features_advanced.py)
# ==============================================================================
def extract_coeff_features(coeffs, prefix):
    """Tr ch xu t 15  c tr ng th ng k  t  m t m ng h  s  DWT."""
    coeffs = np.nan_to_num(coeffs)
    n = len(coeffs)
    
    mean_val   = np.mean(coeffs)
    var_val    = np.var(coeffs, ddof=1) if n > 1 else 0.0
    std_val    = np.std(coeffs, ddof=1) if n > 1 else 0.0
    max_val    = np.max(coeffs)
    min_val    = np.min(coeffs)
    median_val = np.median(coeffs)
    
    sig_abs = np.abs(coeffs)
    sig_sum = np.sum(sig_abs)
    if sig_sum == 0:
        ent_val = 0.0
    else:
        probabilities = sig_abs / sig_sum
        ent_val = entropy(probabilities)
        if np.isnan(ent_val):
            ent_val = 0.0
    
    energy_val = np.sum(coeffs ** 2)
    rms_val    = np.sqrt(np.mean(coeffs ** 2))
    ptp_val    = max_val - min_val
    
    if n > 1:
        zero_crossings = np.sum(np.diff(np.sign(coeffs)) != 0)
        zcr_val = zero_crossings / (n - 1)
    else:
        zcr_val = 0.0
    
    skew_val = skew(coeffs) if n > 2 else 0.0
    if np.isnan(skew_val):
        skew_val = 0.0
    
    kurt_val = kurtosis(coeffs) if n > 3 else 0.0
    if np.isnan(kurt_val):
        kurt_val = 0.0
    
    mad_val = np.median(np.abs(coeffs - median_val))
    q75, q25 = np.percentile(coeffs, [75, 25])
    iqr_val = q75 - q25
    
    return {
        f"{prefix}_Entropy":    ent_val,
        f"{prefix}_Mean":       mean_val,
        f"{prefix}_Variance":   var_val,
        f"{prefix}_StdDev":     std_val,
        f"{prefix}_Max":        max_val,
        f"{prefix}_Min":        min_val,
        f"{prefix}_Median":     median_val,
        f"{prefix}_Energy":     energy_val,
        f"{prefix}_RMS":        rms_val,
        f"{prefix}_PeakToPeak": ptp_val,
        f"{prefix}_ZCR":        zcr_val,
        f"{prefix}_Skewness":   skew_val,
        f"{prefix}_Kurtosis":   kurt_val,
        f"{prefix}_MAD":        mad_val,
        f"{prefix}_IQR":        iqr_val,
    }


def extract_window_features(windowed_signal, wavelet='db2', max_level=3):
    """Tr ch xu t to n b  features n ng cao t  m t khung t n hi u."""
    features = {}
    
    sig = np.nan_to_num(windowed_signal)
    features['Raw_Energy']   = np.sum(sig ** 2)
    features['Raw_RMS']      = np.sqrt(np.mean(sig ** 2))
    features['Raw_ZCR']      = np.sum(np.diff(np.sign(sig)) != 0) / (len(sig) - 1) if len(sig) > 1 else 0.0
    raw_skew = skew(sig) if len(sig) > 2 else 0.0
    features['Raw_Skewness'] = 0.0 if np.isnan(raw_skew) else raw_skew
    raw_kurt = kurtosis(sig) if len(sig) > 3 else 0.0
    features['Raw_Kurtosis'] = 0.0 if np.isnan(raw_kurt) else raw_kurt
    
    coeffs_list = pywt.wavedec(windowed_signal, wavelet, level=max_level)
    
    cA_final = coeffs_list[0]
    features.update(extract_coeff_features(cA_final, f"L{max_level}_cA"))
    
    for level_idx in range(1, len(coeffs_list)):
        actual_level = max_level - level_idx + 1
        cD = coeffs_list[level_idx]
        features.update(extract_coeff_features(cD, f"L{actual_level}_cD"))
    
    total_energy = sum(np.sum(c ** 2) for c in coeffs_list)
    if total_energy > 0:
        for idx, c in enumerate(coeffs_list):
            if idx == 0:
                name = f"L{max_level}_cA_EnergyRatio"
            else:
                actual_level = max_level - idx + 1
                name = f"L{actual_level}_cD_EnergyRatio"
            features[name] = np.sum(c ** 2) / total_energy
    else:
        for idx in range(len(coeffs_list)):
            if idx == 0:
                features[f"L{max_level}_cA_EnergyRatio"] = 0.0
            else:
                actual_level = max_level - idx + 1
                features[f"L{actual_level}_cD_EnergyRatio"] = 0.0
    
    return features


# ==============================================================================
# MAIN
# ==============================================================================
def main():
    print("\n" + "=" * 70)
    print(" AI DEMO NANG CAO: PHAN LOAI SAU RIENG   XGBoost + Multi-level DWT")
    print("=" * 70)
    
    base_dir = PROJECT_ROOT
    model_path = base_dir / "models" / "best_durian_model_advanced.pkl"
    metadata_path = base_dir / "models" / "training_metadata.json"
    feature_path = base_dir / "data" / "processed" / "durian_features_v3_all_columns.csv"
    raw_dir = base_dir / "data" / "raw"
    
    # 1. Tai Model
    if not model_path.exists():
        print(f"[!] Loi: Khong tim thay model tai {model_path}")
        print("    Hay chay train_model_advanced.py truoc.")
        return
        
    print("\n[+] Dang tai mo hinh nang cao (Pre-trained Pipeline)...")
    time.sleep(1)
    model = joblib.load(model_path)
    
    # Doc metadata
    model_info = "Unknown"
    if metadata_path.exists():
        with open(metadata_path, 'r', encoding='utf-8') as f:
            metadata = json.load(f)
        model_info = metadata.get('best_model', 'Unknown')
        cv_acc = metadata.get('accuracy_mean', 0)
        cv_f1 = metadata.get('f1_macro_mean', 0)
        print(f"    Model       : {model_info}")
        print(f"    CV Accuracy : {cv_acc}%")
        print(f"    CV F1-Macro : {cv_f1}%")

        metadata_samples = int(metadata.get("n_samples_total", metadata.get("n_samples", 0)) or 0)
        current_feature_rows = count_csv_rows(feature_path)
        if metadata_samples and current_feature_rows and metadata_samples != current_feature_rows:
            print(
                "[!] Metadata/model artifact khong khop voi feature v3 hien tai: "
                f"{metadata_samples} metadata rows vs {current_feature_rows} feature rows."
            )
            print("    Hay chay lai src/models/train_model_advanced.py truoc khi demo inference.")
            return
    
    # 2. Lay danh sach file CSV ngau nhien
    labels_map = {"unripe": 0, "ripe": 1, "mid_ripe": 2}
    reverse_map = {0: "XANH (Unripe)", 1: "CHIN (Ripe)", 2: "VUA (Mid-ripe)"}
    
    all_files = []
    for folder, label in labels_map.items():
        folder_path = raw_dir / folder
        if folder_path.exists():
            for f in folder_path.glob("*.csv"):
                all_files.append((f, folder, label))
                
    if not all_files:
        print("[!] Khong tim thay file CSV nao de chay Demo.")
        return
    
    # Boc dai 1 file ngau nhien
    test_file, true_folder, true_label = random.choice(all_files)
    
    print(f"\n[+] Trich xuat ngau nhien 1 file am thanh: {test_file.name}")
    print(f"    -> Nhan dung trong thuc te: {true_folder.upper()}")
    time.sleep(1.5)

    # 3. Doc du lieu va chia khung
    print("\n[+] Dang xu ly Multi-level DWT (db2, Level 1-3) + 69 features...")
    structure = detect_csv_structure(test_file)
    signal_df = read_signal_frame(test_file, structure)
    sample_counts = signal_df.notna().sum(axis=0)
    valid_columns = sample_counts[sample_counts >= WINDOW_SIZE].index.tolist()
    if not valid_columns:
        print("[!] File qua ngan, khong du 1 khung tin hieu.")
        return

    source_column = random.choice(valid_columns)
    raw_label = get_column_raw_label(true_folder, int(source_column), structure)
    true_label = RAW_LABEL_TO_LABEL.get(raw_label, true_label)
    signal_data = (
        signal_df.iloc[:, source_column]
        .dropna()
        .to_numpy(dtype=np.float64)
        .copy()
    )

    window_size = WINDOW_SIZE
    n_samples = len(signal_data)
    n_windows = n_samples // window_size
    
    if n_windows == 0:
        print("[!] File qua ngan, khong du 1 khung tin hieu.")
        return
        
    features_list = []
    for i in range(n_windows):
        start_idx = i * window_size
        end_idx = start_idx + window_size
        windowed_signal = signal_data[start_idx:end_idx]
        
        row = clean_feature_values(
            canonical_extract_window_features(windowed_signal, WAVELET, MAX_LEVEL)
        )
        features_list.append(row)
    
    # 4. Tao DataFrame voi dung thu tu cot
    # Doc feature names tu metadata de dam bao thu tu khop
    if metadata_path.exists():
        with open(metadata_path, 'r', encoding='utf-8') as f:
            metadata = json.load(f)
        feature_names = metadata.get('feature_names', list(features_list[0].keys()))
    else:
        feature_names = list(features_list[0].keys())
    
    missing_features = [name for name in feature_names if name not in features_list[0]]
    extra_features = [name for name in features_list[0] if name not in feature_names]
    if missing_features or extra_features:
        raise RuntimeError(
            "Feature schema mismatch between inference and training metadata. "
            f"Missing={missing_features[:5]}, extra={extra_features[:5]}"
        )

    X_test = pd.DataFrame(features_list, columns=feature_names)
    
    print(f"    -> Da trich xuat duoc {n_windows} khung tin hieu con.")
    print(f"    -> Cot tin hieu duoc chon: {int(source_column)}")
    print(f"    -> So features moi khung: {len(feature_names)}")
    print("    -> AI dang tien hanh chay phan loai...")
    time.sleep(2)
    
    # 5. Du doan voi predict_proba
    predictions = model.predict(X_test)
    
    # Lay xac suat tu predict_proba
    has_proba = hasattr(model, 'predict_proba')
    if has_proba:
        probas = model.predict_proba(X_test)
        # Trung binh xac suat qua tat ca cac khung
        mean_probas = probas.mean(axis=0)
    
    # Majority Vote
    pred_counts = pd.Series(predictions).value_counts()
    final_pred = pred_counts.idxmax()
    vote_confidence = (pred_counts.max() / n_windows) * 100
    
    # 6. Hien thi ket qua
    print("\n" + "=" * 70)
    print(" >>> KET QUA DU DOAN TU HE THONG AI NANG CAO <<<")
    print("=" * 70)
    print(f" Model su dung       : {model_info}")
    print(f" Trai sau rieng nay  : {reverse_map[final_pred]}")
    print(f" Voting (dong thuan) : {vote_confidence:.2f}% ({pred_counts.max()}/{n_windows} khung)")
    
    if has_proba:
        print(f"\n XAC SUAT DU DOAN (predict_proba, trung binh tat ca khung):")
        print(f" {'-' * 50}")
        # L y classes t  model
        if hasattr(model, 'classes_'):
            classes = model.classes_
        else:
            classes = [0, 1, 2]
        
        for i, cls in enumerate(classes):
            cls_int = int(cls)
            bar_len = int(mean_probas[i] * 40)
            bar = "#" * bar_len + "." * (40 - bar_len)
            marker = " <<<" if cls_int == final_pred else ""
            print(f"   {reverse_map[cls_int]:>18} : [{bar}] {mean_probas[i]*100:6.2f}%{marker}")
    
    print(f"\n {'-' * 50}")
    if final_pred == true_label:
        print(" => KET LUAN: AI DU DOAN DUNG! (Hoat dong hoan hao)")
    else:
        print(" => KET LUAN: AI DU DOAN SAI. (Can hoc them)")
    
    print("=" * 70 + "\n")


if __name__ == "__main__":
    main()
