import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
import joblib
from pathlib import Path

def main():
    # Paths based on user instructions
    base_root = Path(r"d:\Hue")
    data_path = base_root / "data" / "processed" / "durian_features_windowed.csv"
    models_dir = base_root / "models"
    plots_dir = base_root / "reports" / "figures"
    
    # Create the folders if they don't exist
    models_dir.mkdir(parents=True, exist_ok=True)
    plots_dir.mkdir(parents=True, exist_ok=True)
    
    if not data_path.exists():
        print(f"Data file not found at: {data_path}")
        return
        
    print("Loading dataset...")
    df = pd.read_csv(data_path)
    print(f"Dataset shape: {df.shape}")
    
    # Separate features (X) and target (y)
    X = df.drop('Label', axis=1)
    y = df['Label']
    
    # Split the data into 80% training and 20% testing
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    
    print(f"Training set size: {X_train.shape[0]}")
    print(f"Testing set size: {X_test.shape[0]}")
    
    # Initialize and train the internal model
    print("\nTraining Random Forest model (n_estimators=100)...")
    model = RandomForestClassifier(n_estimators=100, random_state=42)
    model.fit(X_train, y_train)
    
    # Make predictions
    print("Evaluating model...")
    y_pred = model.predict(X_test)
    
    # Calculate and print metrics
    acc = accuracy_score(y_test, y_pred)
    print(f"\n======== RESULTS ========")
    print(f"Accuracy Score: {acc * 100:.2f}%\n")
    
    print("Classification Report:")
    # Using zero_division=0 safely because the dataset is tiny and some classes might not be in the test set.
    print(classification_report(y_test, y_pred, zero_division=0))
    
    # Generate Confusion Matrix visualization
    print("Generating confusion matrix plot...")
    plt.figure(figsize=(8, 6))
    cm = confusion_matrix(y_test, y_pred, labels=[0, 1, 2])
    
    sns.heatmap(cm, annot=True, fmt='d', cmap='Blues',
                xticklabels=['Xanh', 'Chin', 'Vua'], 
                yticklabels=['Xanh', 'Chin', 'Vua'])
    
    plt.title('Random Forest Confusion Matrix', fontsize=14)
    plt.xlabel('Predicted Label', fontsize=12)
    plt.ylabel('True Label', fontsize=12)
    plt.tight_layout()
    
    # Save the output plot
    plot_path = plots_dir / "confusion_matrix_results.png"
    plt.savefig(plot_path, dpi=300)
    print(f"Saved confusion matrix plot to: {plot_path}")
    
    # Save the trained model 
    model_filename = models_dir / "rf_durian_model.pkl"
    joblib.dump(model, model_filename)
    print(f"Saved model to: {model_filename}")

if __name__ == "__main__":
    main()
