"""
extract_features_advanced.py
=============================
N ng c p Feature Engineering cho b i to n ph n lo i s u ri ng.

Thay  i so v i extract_features_windowed.py (b n g c):
  - Multi-level DWT (Level 1   3) thay v  ch  Level 1
  - Tr ch xu t  c tr ng t  C  Approximation (cA) V  Detail (cD) coefficients
  - Th m nhi u  c tr ng th ng k : Energy, ZCR, RMS, Skewness, Kurtosis, ...
  - T ng: ~6 features/g c     ~50+ features

T c gi : Auto-generated   Nghi n c u khoa h c ph n lo i s u ri ng b ng  m thanh g .
"""

import numpy as np
import pandas as pd
import pywt
from scipy.stats import entropy, skew, kurtosis
from pathlib import Path


# ==============================================================================
# H m tr ch xu t  c tr ng cho M T m ng h  s  (cA ho c cD)
# ==============================================================================
def extract_coeff_features(coeffs, prefix):
    """
    Tr ch xu t b   c tr ng th ng k   y   t  m t m ng h  s  DWT.
    
    Parameters
    ----------
    coeffs : np.ndarray
        M ng h  s  Wavelet (Approximation ho c Detail).
    prefix : str
        Ti n t  t n c t (VD: 'L1_cA', 'L2_cD')   ph n bi t ngu n g c feature.
        
    Returns
    -------
    dict
        T   i n {t n_feature: gi _tr }
    """
    coeffs = np.nan_to_num(coeffs)
    n = len(coeffs)
    
    # --- Th ng k  c  b n ---
    mean_val  = np.mean(coeffs)
    var_val   = np.var(coeffs, ddof=1) if n > 1 else 0.0
    std_val   = np.std(coeffs, ddof=1) if n > 1 else 0.0
    max_val   = np.max(coeffs)
    min_val   = np.min(coeffs)
    median_val = np.median(coeffs)
    
    # ---  c tr ng n ng cao ---
    # Shannon Entropy    o   h n lo n/ph c t p c a t n hi u
    sig_abs = np.abs(coeffs)
    sig_sum = np.sum(sig_abs)
    if sig_sum == 0:
        ent_val = 0.0
    else:
        probabilities = sig_abs / sig_sum
        ent_val = entropy(probabilities)
        if np.isnan(ent_val):
            ent_val = 0.0
    
    # Energy   t ng n ng l ng t n hi u
    energy_val = np.sum(coeffs ** 2)
    
    # RMS (Root Mean Square)   c ng   trung b nh
    rms_val = np.sqrt(np.mean(coeffs ** 2))
    
    # Peak-to-Peak   bi n   dao  ng
    ptp_val = max_val - min_val
    
    # Zero Crossing Rate   t c    i d u, li n quan  n t n s 
    if n > 1:
        zero_crossings = np.sum(np.diff(np.sign(coeffs)) != 0)
        zcr_val = zero_crossings / (n - 1)
    else:
        zcr_val = 0.0
    
    # Skewness     l ch ph n ph i (tr i/ph i so v i trung b nh)
    skew_val = skew(coeffs) if n > 2 else 0.0
    if np.isnan(skew_val):
        skew_val = 0.0
    
    # Kurtosis     nh n ph n ph i ( nh nh n vs ph ng)
    kurt_val = kurtosis(coeffs) if n > 3 else 0.0
    if np.isnan(kurt_val):
        kurt_val = 0.0
    
    # MAD (Median Absolute Deviation)    o ph n t n b n v ng h n Variance
    mad_val = np.median(np.abs(coeffs - median_val))
    
    # IQR (Interquartile Range)   ph m vi t  ph n v 
    q75, q25 = np.percentile(coeffs, [75, 25])
    iqr_val = q75 - q25
    
    return {
        f"{prefix}_Entropy":   ent_val,
        f"{prefix}_Mean":      mean_val,
        f"{prefix}_Variance":  var_val,
        f"{prefix}_StdDev":    std_val,
        f"{prefix}_Max":       max_val,
        f"{prefix}_Min":       min_val,
        f"{prefix}_Median":    median_val,
        f"{prefix}_Energy":    energy_val,
        f"{prefix}_RMS":       rms_val,
        f"{prefix}_PeakToPeak": ptp_val,
        f"{prefix}_ZCR":       zcr_val,
        f"{prefix}_Skewness":  skew_val,
        f"{prefix}_Kurtosis":  kurt_val,
        f"{prefix}_MAD":       mad_val,
        f"{prefix}_IQR":       iqr_val,
    }


# ==============================================================================
# H m tr ch xu t  c tr ng cho M T khung t n hi u (window)
# ==============================================================================
def extract_window_features(windowed_signal, wavelet='db2', max_level=3):
    """
    Tr ch xu t  c tr ng  a m c DWT t  m t khung t n hi u.
    
    Th c hi n DWT ph n r  nhi u m c (multi-level decomposition):
      - Level 1: signal   cA1, cD1
      - Level 2: cA1     cA2, cD2
      - Level 3: cA2     cA3, cD3
    
    T i m i level, tr ch 15 features t  cA v  15 features t  cD.
    Th m 5 features t  t n hi u g c (raw signal).
    
    Parameters
    ----------
    windowed_signal : np.ndarray
        Khung t n hi u 1D.
    wavelet : str
        T n wavelet, m c  nh 'db2'.
    max_level : int
        S  m c ph n r  DWT, m c  nh 3.
        
    Returns
    -------
    dict
        T   i n ch a t t c  features.
    """
    features = {}
    
    # --- Features t  t n hi u G C (raw signal) ---
    sig = np.nan_to_num(windowed_signal)
    features['Raw_Energy']    = np.sum(sig ** 2)
    features['Raw_RMS']       = np.sqrt(np.mean(sig ** 2))
    features['Raw_ZCR']       = np.sum(np.diff(np.sign(sig)) != 0) / (len(sig) - 1) if len(sig) > 1 else 0.0
    raw_skew = skew(sig) if len(sig) > 2 else 0.0
    features['Raw_Skewness']  = 0.0 if np.isnan(raw_skew) else raw_skew
    raw_kurt = kurtosis(sig) if len(sig) > 3 else 0.0
    features['Raw_Kurtosis']  = 0.0 if np.isnan(raw_kurt) else raw_kurt
    
    # --- Multi-level DWT Decomposition ---
    # pywt.wavedec tr  v : [cA_n, cD_n, cD_n-1, ..., cD_1]
    coeffs_list = pywt.wavedec(windowed_signal, wavelet, level=max_level)
    
    # coeffs_list[0]  = cA3 (Approximation cu i c ng)
    # coeffs_list[1]  = cD3 (Detail level 3)
    # coeffs_list[2]  = cD2 (Detail level 2)
    # coeffs_list[3]  = cD1 (Detail level 1)
    
    # Tr ch features t  Approximation cu i c ng (cA   level cao nh t)
    cA_final = coeffs_list[0]
    features.update(extract_coeff_features(cA_final, f"L{max_level}_cA"))
    
    # Tr ch features t  Detail coefficients   m i level
    for level_idx in range(1, len(coeffs_list)):
        # level_idx=1   cD_max_level, level_idx=2   cD_(max_level-1), ...
        actual_level = max_level - level_idx + 1
        cD = coeffs_list[level_idx]
        features.update(extract_coeff_features(cD, f"L{actual_level}_cD"))
    
    # --- T  l  n ng l ng gi a c c level (Energy Ratio) ---
    #  y l  feature r t quan tr ng: cho bi t n ng l ng t p trung   t n s  n o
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
# MAIN   Tr ch xu t  c tr ng t  to n b  dataset
# ==============================================================================
def main():
    base_data_dir = Path(__file__).resolve().parents[2] / "data"
    raw_dir = base_data_dir / "raw"
    processed_dir = base_data_dir / "processed"
    
    processed_dir.mkdir(parents=True, exist_ok=True)
    
    labels_map = {"unripe": 0, "ripe": 1, "mid_ripe": 2}
    window_size = 2048
    wavelet = 'db2'
    max_level = 3
    
    features_list = []
    total_files_processed = 0
    total_windows_extracted = 0
    
    print("=" * 65)
    print(" ADVANCED FEATURE EXTRACTION - FEATURE ENGINEERING")
    print("=" * 65)
    print(f"  Wavelet     : {wavelet}")
    print(f"  DWT Levels  : {max_level}")
    print(f"  Window Size : {window_size}")
    print(f"  Data Path   : {raw_dir}")
    print("=" * 65)
    
    for folder_name, label in labels_map.items():
        folder_path = raw_dir / folder_name
        
        if not folder_path.exists():
            print(f"\n   Warning: Directory {folder_path} not found. Skipping...")
            continue
            
        csv_files = list(folder_path.glob('*.csv'))
        folder_windows = 0
        
        print(f"\n  Processing [{folder_name}]   {len(csv_files)} file(s)...")
        
        for file_path in csv_files:
            try:
                df = pd.read_csv(file_path, usecols=[0], header=None, low_memory=False)
                signal_data = pd.to_numeric(df.iloc[:, 0], errors='coerce').dropna().values.copy()
                
                n_samples = len(signal_data)
                if n_samples < window_size:
                    print(f"      {file_path.name}: qu  ng n ({n_samples} samples). B  qua.")
                    continue
                
                total_files_processed += 1
                n_windows = n_samples // window_size
                
                for i in range(n_windows):
                    start_idx = i * window_size
                    end_idx = start_idx + window_size
                    windowed_signal = signal_data[start_idx:end_idx]
                    
                    # Tr ch xu t to n b  features n ng cao
                    row = extract_window_features(windowed_signal, wavelet, max_level)
                    row["Label"] = label
                    features_list.append(row)
                    
                    folder_windows += 1
                    total_windows_extracted += 1
                
                print(f"     {file_path.name}: {n_windows} windows extracted")
                    
            except Exception as e:
                print(f"     Error processing {file_path.name}: {e}")
        
        print(f"   Subtotal [{folder_name}]: {folder_windows} windows")
                
    if not features_list:
        print("\n  No valid data could be processed. Exiting.")
        return
        
    df_features = pd.DataFrame(features_list)
    
    #  m b o c t Label   cu i c ng
    cols = [c for c in df_features.columns if c != "Label"] + ["Label"]
    df_features = df_features[cols]
    
    output_path = processed_dir / "durian_features_advanced.csv"
    df_features.to_csv(output_path, index=False)
    
    print("\n" + "=" * 65)
    print(" ======== EXTRACTION SUMMARY ========")
    print("=" * 65)
    print(f"  Total CSV Files Processed : {total_files_processed}")
    print(f"  Total Windows Extracted   : {total_windows_extracted}")
    print(f"  Total Features per Window : {len(df_features.columns) - 1}")  # -1 for Label
    print(f"  Final Dataset Shape       : {df_features.shape}")
    print(f"  Output saved to           : {output_path}")
    
    # In ph n b  nh n   th y r  s  m t c n b ng
    print("\n  Label Distribution:")
    label_reverse = {0: "unripe", 1: "ripe", 2: "mid_ripe"}
    for label_val, count in df_features["Label"].value_counts().sort_index().items():
        pct = count / len(df_features) * 100
        print(f"     Label {label_val} ({label_reverse[label_val]:>8}): {count:>5} windows ({pct:.1f}%)")
    
    print("\n    Feature Names:")
    feature_names = [c for c in df_features.columns if c != "Label"]
    for i, name in enumerate(feature_names, 1):
        print(f"     {i:>2}. {name}")
    
    print("=" * 65)


if __name__ == "__main__":
    main()
