
from pathlib import Path

import pandas as pd


# Locate the dataset from the project directory
PROJECT_ROOT = Path(__file__).resolve().parents[3]

DATASET_PATH = (
    PROJECT_ROOT / "datasets" / "ticket_training_data.csv"
)


def validate_dataset():

    print("\n========== ResolveIQ Dataset Validation ==========\n")

    # Check whether the dataset exists
    if not DATASET_PATH.exists():
        print("ERROR: Dataset file not found!")
        print(f"Expected location: {DATASET_PATH}")
        return

    # Load the CSV file
    df = pd.read_csv(DATASET_PATH)

    # Expected dataset columns
    required_columns = [
        "ticket_id",
        "customer_message",
        "category",
        "intent",
        "sentiment",
        "priority"
    ]

    print("1. DATASET INFORMATION")
    print("-----------------------------------")
    print(f"Total tickets: {len(df)}")
    print(f"Total columns: {len(df.columns)}")
    print(f"Dataset shape: {df.shape}")

    # Check missing columns
    missing_columns = [
        col for col in required_columns
        if col not in df.columns
    ]

    if missing_columns:
        print("\nERROR: Missing required columns:")
        print(missing_columns)
        return

    print("\n2. MISSING VALUE CHECK")
    print("-----------------------------------")
    print(df[required_columns].isnull().sum())

    # Check duplicate ticket IDs
    print("\n3. DUPLICATE CHECK")
    print("-----------------------------------")
    duplicates = df["ticket_id"].duplicated().sum()
    print(f"Duplicate ticket IDs: {duplicates}")

    # Check empty customer messages
    empty_messages = (
        df["customer_message"]
        .astype(str)
        .str.strip()
        .eq("")
        .sum()
    )

    print(f"Empty customer messages: {empty_messages}")

    # Display category distribution
    print("\n4. CATEGORY DISTRIBUTION")
    print("-----------------------------------")
    print(df["category"].value_counts())

    # Display intent distribution
    print("\n5. INTENT DISTRIBUTION")
    print("-----------------------------------")
    print(df["intent"].value_counts())

    # Display sentiment distribution
    print("\n6. SENTIMENT DISTRIBUTION")
    print("-----------------------------------")
    print(df["sentiment"].value_counts())

    # Display priority distribution
    print("\n7. PRIORITY DISTRIBUTION")
    print("-----------------------------------")
    print(df["priority"].value_counts())

    # Basic readiness check
    has_missing = df[required_columns].isnull().any().any()
    has_duplicates = duplicates > 0
    has_empty_messages = empty_messages > 0

    print("\n8. VALIDATION RESULT")
    print("-----------------------------------")

    if has_missing or has_duplicates or has_empty_messages:
        print("Dataset needs cleaning before training.")
    else:
        print("No basic data-quality issues detected.")
        print("Dataset is ready for the next preparation step.")

    print("\n=================================================\n")


if __name__ == "__main__":
    validate_dataset()
