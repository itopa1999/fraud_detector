"""Fraud detection engine with scoring and decision logic."""
from typing import Dict, List, Tuple
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from app.models import Transaction, FraudDecision
import json
import uuid


class FraudDetectionEngine:
    """
    Enterprise-grade fraud detection engine.
    
    Scoring Rules:
    - Amount > ₦200,000 → +40 risk points
    - More than 3 transactions in 5 minutes → +30 points
    - New device → +20 points
    - New location → +20 points
    
    Decision Thresholds:
    - 0–30: ALLOW
    - 31–60: FLAG
    - 61+: BLOCK
    """

    # Risk thresholds
    THRESHOLD_ALLOW = 30
    THRESHOLD_BLOCK = 60

    # Scoring rules
    SCORE_HIGH_AMOUNT = 40  # Amount > ₦200,000
    SCORE_RAPID_TRANSACTIONS = 30  # More than 3 transactions in 5 minutes
    SCORE_NEW_DEVICE = 20  # Device not seen before
    SCORE_NEW_LOCATION = 20  # Location not seen before

    # Risk thresholds
    HIGH_AMOUNT_THRESHOLD = 200000

    def __init__(self):
        """Initialize the fraud detection engine."""
        pass

    def calculate_risk_score(
        self,
        db: Session,
        user_id: str,
        amount: float,
        channel: str,
        location: str,
        device_id: str,
    ) -> Tuple[int, List[str]]:
        """
        Calculate risk score and identify triggered rules.

        Args:
            db: Database session
            user_id: User ID
            amount: Transaction amount
            channel: Transaction channel
            location: Transaction location
            device_id: Device ID

        Returns:
            Tuple of (risk_score, triggered_rules)
        """
        risk_score = 0
        rules_triggered = []

        # Check if this is the user's first transaction
        user_transaction_count = db.query(Transaction).filter(
            Transaction.user_id == user_id
        ).count()
        is_first_transaction = user_transaction_count == 0

        # Rule 1: High Amount Check (> ₦200,000)
        if amount > self.HIGH_AMOUNT_THRESHOLD:
            risk_score += self.SCORE_HIGH_AMOUNT
            rules_triggered.append("HIGH_AMOUNT")

        # Rule 2: Rapid Transaction Check (3+ transactions in 5 minutes)
        five_minutes_ago = datetime.utcnow() - timedelta(minutes=5)
        recent_transactions = db.query(Transaction).filter(
            Transaction.user_id == user_id,
            Transaction.created_at >= five_minutes_ago,
        ).count()

        if recent_transactions >= 3:
            risk_score += self.SCORE_RAPID_TRANSACTIONS
            rules_triggered.append("RAPID_TRANSACTIONS")

        # Rule 3: New Device Check (skip for first transaction)
        if not is_first_transaction and not self.device_exists_for_user(db, user_id, device_id):
            risk_score += self.SCORE_NEW_DEVICE
            rules_triggered.append("NEW_DEVICE")

        # Rule 4: New Location Check (skip for first transaction)
        if not is_first_transaction and not self.location_exists_for_user(db, user_id, location):
            risk_score += self.SCORE_NEW_LOCATION
            rules_triggered.append("NEW_LOCATION")

        # Ensure score doesn't exceed 100
        risk_score = min(risk_score, 100)

        return risk_score, rules_triggered

    def device_exists_for_user(self, db: Session, user_id: str, device_id: str) -> bool:
        """Check if device has been used by user before."""
        existing = db.query(Transaction).filter(
            Transaction.user_id == user_id,
            Transaction.device_id == device_id,
        ).first()
        return existing is not None

    def location_exists_for_user(self, db: Session, user_id: str, location: str) -> bool:
        """Check if location has been used by user before."""
        existing = db.query(Transaction).filter(
            Transaction.user_id == user_id,
            Transaction.location == location,
        ).first()
        return existing is not None

    def make_decision(self, risk_score: int) -> str:
        """
        Make a fraud decision based on risk score.

        Args:
            risk_score: Risk score (0-100)

        Returns:
            Decision: "ALLOW", "FLAG", or "BLOCK"
        """
        if risk_score <= self.THRESHOLD_ALLOW:
            return "ALLOW"
        elif risk_score <= self.THRESHOLD_BLOCK:
            return "FLAG"
        else:
            return "BLOCK"

    def process_transaction(
        self,
        db: Session,
        user_id: str,
        amount: float,
        currency: str,
        channel: str,
        location: str,
        device_id: str,
    ) -> Dict:
        """
        Process a transaction and return fraud decision.

        Args:
            db: Database session
            user_id: User ID
            amount: Transaction amount
            currency: Currency code
            channel: Transaction channel
            location: Transaction location
            device_id: Device ID

        Returns:
            Dictionary with transaction_id, risk_score, decision, and rules_triggered
        """
        # Generate unique transaction ID
        transaction_id = f"TX{uuid.uuid4().hex[:12].upper()}"

        # Calculate risk score
        risk_score, rules_triggered = self.calculate_risk_score(
            db=db,
            user_id=str(user_id),
            amount=amount,
            channel=channel,
            location=location,
            device_id=device_id,
        )

        # Make decision
        decision = self.make_decision(risk_score)

        # Save transaction to database
        db_transaction = Transaction(
            user_id=str(user_id),
            transaction_id=transaction_id,
            amount=amount,
            currency=currency,
            channel=channel,
            location=location,
            device_id=device_id,
        )
        db.add(db_transaction)
        db.commit()

        # Save decision to database (audit log)
        db_decision = FraudDecision(
            transaction_id=transaction_id,
            user_id=str(user_id),
            risk_score=risk_score,
            decision=decision,
            rules_triggered=json.dumps(rules_triggered),
            amount=amount,
            currency=currency,
            channel=channel,
            location=location,
            device_id=device_id,
        )
        db.add(db_decision)
        db.commit()
        db.refresh(db_decision)

        return {
            "transaction_id": transaction_id,
            "user_id": str(user_id),
            "risk_score": risk_score,
            "decision": decision,
            "rules_triggered": rules_triggered,
            "amount": amount,
            "currency": currency,
            "channel": channel,
            "location": location,
            "device_id": device_id,
            "timestamp": db_decision.timestamp,
        }
