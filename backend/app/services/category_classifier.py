
from pathlib import Path

import joblib
import pandas as pd

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline


# Locate the main ResolveIQ project directory
PROJECT_ROOT = Path(__file__).resolve().parents[3]

DATASET_PATH = (
    PROJECT_ROOT / "datasets" / "ticket_training_data.csv"
)

MODEL_DIR = PROJECT_ROOT / "backend" / "app" / "models"

MODEL_PATH = MODEL_DIR / "category_classifier.joblib"


def train_category_classifier():

    print("\n========== ResolveIQ Category Classifier ==========\n")

    # Load dataset
    df = pd.read_csv(DATASET_PATH)

    # Keep the required columns and remove incomplete rows
    df = df.dropna(subset=["customer_message", "category"])

    X = df["customer_message"].astype(str)
    y = df["category"]

    print(f"Total training examples: {len(df)}")
    print(f"Categories: {sorted(y.unique())}")

    # Split the data into training and testing sets
    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=0.25,
        random_state=42,
        stratify=y
    )

    # Build the ML pipeline
    model = Pipeline([
        (
            "tfidf",
            TfidfVectorizer(
                lowercase=True,
                ngram_range=(1, 2),
                stop_words="english"
            )
        ),
        (
            "classifier",
            LogisticRegression(
                max_iter=1000,
                class_weight="balanced",
                random_state=42
            )
        )
    ])

    # Train the model
    print("\nTraining category classifier...")
    model.fit(X_train, y_train)

    # Evaluate on unseen test examples
    predictions = model.predict(X_test)

    print("\n========== MODEL EVALUATION ==========\n")

    print(
        classification_report(
            y_test,
            predictions,
            zero_division=0
        )
    )

    # Save the trained model
    MODEL_DIR.mkdir(parents=True, exist_ok=True)

    joblib.dump(model, MODEL_PATH)

    print(f"\nModel saved successfully at:\n{MODEL_PATH}")

    # Test a new customer message
    sample_message = (
        "My payment was deducted but my order is not confirmed."
    )

    predicted_category = model.predict([sample_message])[0]

    print("\n========== SAMPLE PREDICTION ==========")
    print(f"Customer message: {sample_message}")
    print(f"Predicted category: {predicted_category}")

    print("\n=================================================\n")


if __name__ == "__main__":
    train_category_classifier()
