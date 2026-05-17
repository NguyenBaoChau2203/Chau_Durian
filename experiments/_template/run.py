"""Safe skeleton for a Durian ripeness experiment.

This script intentionally does not run the full training pipeline yet. Copy this
folder to a new experiment directory, then add experiment-specific glue code
while keeping leakage checks and group-level evaluation enabled.
"""

from pathlib import Path

REQUIRED_OUTPUTS = (
    "config.yaml",
    "results.csv",
    "classification_report.csv",
    "figures/confusion_matrix.png",
    "notes.md",
)


def main() -> None:
    experiment_dir = Path(__file__).resolve().parent
    config_path = experiment_dir / "config.yaml"
    print(f"Experiment skeleton: {experiment_dir}")
    print(f"Config path: {config_path}")
    print("Recommended existing training entrypoint: src/models/train_model_advanced.py")
    print("Before training: exclude metadata columns from X and use group-level CV.")
    print("Expected report artifacts:")
    for output in REQUIRED_OUTPUTS:
        print(f"  - {output}")


if __name__ == "__main__":
    main()
