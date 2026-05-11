import os
import random
from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt

def main():
    # Path to the unripe folder based on the working directory
    project_root = Path(__file__).resolve().parents[2]
    folder_path = project_root / "data" / "raw" / "unripe"
    plots_dir = project_root / "reports" / "figures"
    
    if not os.path.exists(folder_path):
        print(f"Error: Directory {folder_path} does not exist.")
        return

    # List all .csv files in the specified folder
    csv_files = [f for f in os.listdir(folder_path) if f.endswith('.csv')]

    if not csv_files:
        print(f"No .csv files found in {folder_path}")
        return

    # Pick one random .csv file
    selected_file = random.choice(csv_files)
    file_path = os.path.join(folder_path, selected_file)
    
    print(f"Selected random file: {selected_file}")
    print(f"Reading data...")

    # Read only the first column
    try:
        df = pd.read_csv(file_path, usecols=[0], header=None, low_memory=False)
    except Exception as e:
        print(f"Failed to read {file_path}: {e}")
        return
    
    # Convert the first column to a 1D array/series, coerce errors to NaN
    signal = pd.to_numeric(df.iloc[:, 0], errors='coerce')
    
    # Drop NaNs just in case
    signal = signal.dropna()

    # Create the plot
    plt.figure(figsize=(12, 6))
    plt.plot(signal, color='b')
    
    # Add title and labels
    plt.title(f"Waveform Signal (First Column)\nSource: {selected_file}", fontsize=14)
    plt.xlabel("Sample Index", fontsize=12)
    plt.ylabel("Amplitude", fontsize=12)
    plt.grid(True, linestyle='--', alpha=0.7)
    
    # Save the plot to the reports/figures directory
    plots_dir.mkdir(parents=True, exist_ok=True)
    output_path = plots_dir / "test_signal.png"
    plt.tight_layout()
    plt.savefig(output_path, dpi=300)
    
    print(f"Successfully saved the plot as '{output_path}'.")

if __name__ == "__main__":
    main()
