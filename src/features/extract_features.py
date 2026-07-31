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
    # Remove NaNs and Infs if any exist
    signal = np.nan_to_num(signal)
    
    # Calculate probability distribution
    sig_abs = np.abs(signal)
    sig_sum = np.sum(sig_abs)
    
    # Handle zero signal case safely
    if sig_sum == 0:
        return 0.0
        
    probabilities = sig_abs / sig_sum
    # scipy.stats.entropy inherently handles zero probabilities safely
    ent = entropy(probabilities)
    
    if np.isnan(ent):
        return 0.0
        
    return ent

def main():
    # Define directories
    base_data_dir = Path(__file__).resolve().parents[2] / "data"
    raw_dir = base_data_dir / "raw"
    processed_dir = base_data_dir / "processed"
    
    # Create processed directory if it doesn't exist
    processed_dir.mkdir(parents=True, exist_ok=True)
    
    # Define label mapping
    labels_map = {"unripe": 0, "ripe": 1, "mid_ripe": 2}
    
    features_list = []
    
    # Loop over the three folders
    for folder_name, label in labels_map.items():
        folder_path = raw_dir / folder_name
        
        if not folder_path.exists():
            print(f"Warning: Directory {folder_path} not found. Skipping...")
            continue
            
        # Find all .csv files in the subfolder
        csv_files = list(folder_path.glob('*.csv'))
        
        for file_path in csv_files:
            try:
                # Read the first column (1D signal) 
                df = pd.read_csv(file_path, usecols=[0], header=None, low_memory=False)
                signal_data = pd.to_numeric(df.iloc[:, 0], errors='coerce').dropna().values.copy()
                
                if len(signal_data) == 0:
                    continue
                
                # Apply Level-1 DWT using 'db2' wavelet
                cA, cD = pywt.dwt(signal_data, 'db2')
                
                # Calculate features from approximation coefficients (cA)
                ent_val = calculate_shannon_entropy(cA)
                mean_val = np.mean(cA)
                var_val = np.var(cA, ddof=1) if len(cA) > 1 else 0
                std_val = np.std(cA, ddof=1) if len(cA) > 1 else 0
                max_val = np.max(cA)
                min_val = np.min(cA)
                
                # Combine into a single row
                features_list.append({
                    "Entropy": ent_val,
                    "Mean": mean_val,
                    "Variance": var_val,
                    "StdDev": std_val,
                    "Max": max_val,
                    "Min": min_val,
                    "Label": label
                })
                
            except Exception as e:
                print(f"Error processing {file_path.name}: {e}")
                
    if not features_list:
        print("No valid data could be processed. Exiting.")
        return
        
    # Append the rows to a main DataFrame
    df_features = pd.DataFrame(features_list)
    
    # Save the final dataset
    output_path = processed_dir / "durian_advanced_features.csv"
    df_features.to_csv(output_path, index=False)
    
    print("\n--- DataFrame Head ---")
    print(df_features.head())
    print("\n--- DataFrame Shape ---")
    print(df_features.shape)
    print(f"\nFinal dataset saved successfully to:\n{output_path}")

if __name__ == "__main__":
    main()
