
from pathlib import Path

import joblib
import pandas as pd

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline


# Locate project folders
PROJECT_ROOT = Path(__file__).resolve().parents[3]

DATASET_PATH = (
    PROJECT_ROOT / "datasets" / "ticket_training_data.csv"
)

MODEL_DIR = PROJECT_ROOT / "backend" / "app" / "models"


def train_model(target_column, model_name):

    print(f"\n========== Training {target_column.upper()} Model ==========\n")

    # Load dataset
    df = pd.read_csv(DATASET_PATH)

    # Remove missing values
    df = df.dropna(
        subset=["customer_message", target_column]
    )

    X = df["customer_message"].astype(str)
    y = df[target_column].astype(str)

    print(f"Training examples: {len(df)}")
    print(f"Classes: {sorted(y.unique())}")

    # Split dataset
    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=0.25,
        random_state=42,
        stratify=y
    )

    # Create ML pipeline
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

    # Train
    model.fit(X_train, y_train)

    # Evaluate
    predictions = model.predict(X_test)

    print("\nModel evaluation:")
    print(
        classification_report(
            y_test,
            predictions,
            zero_division=0
        )
    )

    # Save model
    MODEL_DIR.mkdir(parents=True, exist_ok=True)

    model_path = MODEL_DIR / model_name

    joblib.dump(model, model_path)

    print(f"Model saved: {model_path}")

    return model


def train_sentiment_and_priority():

    sentiment_model = train_model(
        target_column="sentiment",
        model_name="sentiment_classifier.joblib"
    )

    priority_model = train_model(
        target_column="priority",
        model_name="priority_classifier.joblib"
    )

    # Test both models
    sample_message = (
        "Someone accessed my account without permission!"
    )

    sentiment = sentiment_model.predict([sample_message])[0]

    priority = priority_model.predict([sample_message])[0]

    print("\n========== SAMPLE PREDICTION ==========")

    print(f"Customer message: {sample_message}")
    print(f"Predicted sentiment: {sentiment}")
    print(f"Predicted priority: {priority}")

    print("\n=======================================")


if __name__ == "__main__":
    train_sentiment_and_priority()
