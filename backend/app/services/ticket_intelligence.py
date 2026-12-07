
from pathlib import Path

import joblib


# Locate the trained models
PROJECT_ROOT = Path(__file__).resolve().parents[3]

MODEL_DIR = PROJECT_ROOT / "backend" / "app" / "models"


class TicketIntelligenceEngine:

    def __init__(self):

        # Load all three trained ML models
        self.category_model = joblib.load(
            MODEL_DIR / "category_classifier.joblib"
        )

        self.sentiment_model = joblib.load(
            MODEL_DIR / "sentiment_classifier.joblib"
        )

        self.priority_model = joblib.load(
            MODEL_DIR / "priority_classifier.joblib"
        )

        print("ResolveIQ Ticket Intelligence Engine loaded!")

    def analyze_ticket(self, customer_message: str):

        message = customer_message.strip()

        if not message:
            raise ValueError("Customer message cannot be empty.")

        # Predict category
        category = self.category_model.predict([message])[0]

        # Predict sentiment
        sentiment = self.sentiment_model.predict([message])[0]

        # Predict priority
        priority = self.priority_model.predict([message])[0]

        # Calculate model probability estimates
        category_confidence = max(
            self.category_model.predict_proba([message])[0]
        )

        sentiment_confidence = max(
            self.sentiment_model.predict_proba([message])[0]
        )

        priority_confidence = max(
            self.priority_model.predict_proba([message])[0]
        )

        # Return combined intelligence
        return {
            "customer_message": message,

            "category": category,
            "sentiment": sentiment,
            "priority": priority,

            "confidence": {
                "category": round(float(category_confidence), 4),
                "sentiment": round(float(sentiment_confidence), 4),
                "priority": round(float(priority_confidence), 4)
            }
        }


if __name__ == "__main__":

    # Initialize the engine
    engine = TicketIntelligenceEngine()

    # Test customer message
    message = (
        "My payment was deducted but my order "
        "is not confirmed. Please help me."
    )

    # Analyze the ticket
    result = engine.analyze_ticket(message)

    print("\n========== RESOLVEIQ TICKET ANALYSIS ==========\n")

    for key, value in result.items():
        print(f"{key}: {value}")

    print("\n===============================================\n")
