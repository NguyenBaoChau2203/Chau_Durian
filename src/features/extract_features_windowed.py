import numpy as np
import pandas as pd
import pywt
from scipy.stats import entropy
from pathlib import Path

def calculate_shannon_entropy(signal):
    """
    Calculate Shannon Entropy safely, avoiding NaNs.
    Uses probability distribution of the absolute values of the signal.
    """
    signal = np.nan_to_num(signal)
    sig_abs = np.abs(signal)
    sig_sum = np.sum(sig_abs)
    
    if sig_sum == 0:
        return 0.0
        
    probabilities = sig_abs / sig_sum
    ent = entropy(probabilities)
    
    if np.isnan(ent):
        return 0.0
        
    return ent

def main():
    base_data_dir = Path(__file__).resolve().parents[2] / "data"
    raw_dir = base_data_dir / "raw"
    processed_dir = base_data_dir / "processed"
    
    processed_dir.mkdir(parents=True, exist_ok=True)
    
    labels_map = {"unripe": 0, "ripe": 1, "mid_ripe": 2}
    window_size = 2048
    
    features_list = []
    total_files_processed = 0
    total_windows_extracted = 0
    
    print(f"Starting windowed feature extraction (window_size={window_size})...")
    
    for folder_name, label in labels_map.items():
        folder_path = raw_dir / folder_name
        
        if not folder_path.exists():
            print(f"Warning: Directory {folder_path} not found. Skipping...")
            continue
            
        csv_files = list(folder_path.glob('*.csv'))
        
        for file_path in csv_files:
            try:
                df = pd.read_csv(file_path, usecols=[0], header=None, low_memory=False)
                signal_data = pd.to_numeric(df.iloc[:, 0], errors='coerce').dropna().values.copy()
                
                n_samples = len(signal_data)
                if n_samples < window_size:
                    print(f"File {file_path.name} is smaller than window_size. Skipping.")
                    continue
                
                total_files_processed += 1
                n_windows = n_samples // window_size
                
                for i in range(n_windows):
                    start_idx = i * window_size
                    end_idx = start_idx + window_size
                    windowed_signal = signal_data[start_idx:end_idx]
                    
                    # Apply Level-1 DWT using 'db2' wavelet
                    cA, cD = pywt.dwt(windowed_signal, 'db2')
                    
                    ent_val = calculate_shannon_entropy(cA)
                    mean_val = np.mean(cA)
                    var_val = np.var(cA, ddof=1) if len(cA) > 1 else 0
                    std_val = np.std(cA, ddof=1) if len(cA) > 1 else 0
                    max_val = np.max(cA)
                    min_val = np.min(cA)
                    
                    features_list.append({
                        "Entropy": ent_val,
                        "Mean": mean_val,
                        "Variance": var_val,
                        "StdDev": std_val,
                        "Max": max_val,
                        "Min": min_val,
                        "Label": label
                    })
                    
                    total_windows_extracted += 1
                    
            except Exception as e:
                print(f"Error processing {file_path.name}: {e}")
                
    if not features_list:
        print("No valid data could be processed. Exiting.")
        return
        
    df_features = pd.DataFrame(features_list)
    output_path = processed_dir / "durian_features_windowed.csv"
    df_features.to_csv(output_path, index=False)
    
    print("\n======== EXTRACTION SUMMARY ========")
    print(f"Total CSV Files Processed: {total_files_processed}")
    print(f"Total Rows Extracted:      {total_windows_extracted}")
    print(f"Final dataset saved to:    {output_path}")

if __name__ == "__main__":
    main()
