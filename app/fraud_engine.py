"""Fraud detection engine."""
import pickle
from typing import Dict, Any
from app.schemas import FraudPrediction


class FraudDetectionEngine:
    """Engine for detecting fraudulent transactions."""

    def __init__(self, model_path: str = "model.pkl"):
        """Initialize the fraud detection engine.
        
        Args:
            model_path: Path to the trained model file.
        """
        self.model_path = model_path
        self.model = None
        self.load_model()

    def load_model(self):
        """Load the trained model from disk."""
        try:
            with open(self.model_path, "rb") as f:
                self.model = pickle.load(f)
        except FileNotFoundError:
            print(f"Warning: Model file not found at {self.model_path}")

    def predict(self, transaction_data: Dict[str, Any]) -> FraudPrediction:
        """Predict if a transaction is fraudulent.
        
        Args:
            transaction_data: Transaction features for prediction.
            
        Returns:
            FraudPrediction with is_fraud and confidence score.
        """
        if self.model is None:
            return FraudPrediction(
                transaction_id=transaction_data.get("transaction_id"),
                is_fraud=False,
                confidence=0.5
            )

        # Extract features and make prediction
        # This is a placeholder - adapt based on your model
        try:
            prediction = self.model.predict([transaction_data])
            confidence = self.model.predict_proba([transaction_data])[0][1]
            
            return FraudPrediction(
                transaction_id=transaction_data.get("transaction_id"),
                is_fraud=bool(prediction[0]),
                confidence=float(confidence)
            )
        except Exception as e:
            print(f"Prediction error: {e}")
            return FraudPrediction(
                transaction_id=transaction_data.get("transaction_id"),
                is_fraud=False,
                confidence=0.5
            )
