"""Main FastAPI application for fraud detection."""
from fastapi import FastAPI, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database import Base, engine, get_db
from app.fraud_engine import FraudDetectionEngine
from app.schemas import (
    TransactionCreateRequest,
    TransactionResponse,
    FraudDecisionResponse,
)
from app.models import Transaction, FraudDecision
import json

# Create database tables
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Fraud Detector API", version="1.0.0")

# Initialize fraud detection engine
fraud_engine = FraudDetectionEngine()


@app.get("/")
async def root():
    return {"message": "Fraud Detector API is running", "version": "1.0.0"}


@app.get("/health")
async def health_check():
    return {"status": "healthy"}


@app.post("/transactions", response_model=FraudDecisionResponse, status_code=status.HTTP_201_CREATED)
async def create_transaction(
    transaction_request: TransactionCreateRequest,
    db: Session = Depends(get_db),
):
    """
    Process a transaction and return fraud detection decision.
    
    Scoring Rules:
    - Amount > ₦200,000 → +40 risk points
    - More than 3 transactions in 5 minutes → +30 points
    - New device → +20 points
    - New location → +20 points
    
    Decision Thresholds:
    - 0–30: ALLOW
    - 31–60: FLAG
    - 61+: BLOCK
    
    Example Request:
    ```json
    {
      "user_id": 1023,
      "amount": 250000,
      "currency": "NGN",
      "channel": "MOBILE",
      "location": "Lagos",
      "device_id": "abc-123"
    }
    ```
    """
    try:
        # Process transaction through fraud detection engine
        result = fraud_engine.process_transaction(
            db=db,
            user_id=transaction_request.user_id,
            amount=transaction_request.amount,
            currency=transaction_request.currency,
            channel=transaction_request.channel,
            location=transaction_request.location,
            device_id=transaction_request.device_id,
        )

        return FraudDecisionResponse(**result)

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error processing transaction: {str(e)}",
        )


@app.get("/transactions/{transaction_id}", response_model=FraudDecisionResponse)
async def get_transaction_decision(
    transaction_id: str,
    db: Session = Depends(get_db),
):
    """Retrieve fraud decision for a specific transaction."""
    decision = db.query(FraudDecision).filter(
        FraudDecision.transaction_id == transaction_id
    ).first()

    if not decision:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Transaction {transaction_id} not found",
        )

    # Parse rules_triggered from JSON
    rules = json.loads(decision.rules_triggered) if decision.rules_triggered else []

    return FraudDecisionResponse(
        transaction_id=decision.transaction_id,
        user_id=decision.user_id,
        risk_score=decision.risk_score,
        decision=decision.decision,
        rules_triggered=rules,
        amount=decision.amount,
        currency=decision.currency,
        channel=decision.channel,
        location=decision.location,
        device_id=decision.device_id,
        timestamp=decision.timestamp,
    )


@app.get("/users/{user_id}/transactions", response_model=list)
async def get_user_transactions(
    user_id: str,
    skip: int = 0,
    limit: int = 10,
    db: Session = Depends(get_db),
):
    """Get all transactions for a user with their fraud decisions."""
    transactions = db.query(Transaction).filter(
        Transaction.user_id == user_id
    ).offset(skip).limit(limit).all()

    if not transactions:
        return []

    # Get decisions for these transactions
    results = []
    for tx in transactions:
        decision = db.query(FraudDecision).filter(
            FraudDecision.transaction_id == tx.transaction_id
        ).first()

        if decision:
            rules = json.loads(decision.rules_triggered) if decision.rules_triggered else []
            results.append({
                "transaction_id": decision.transaction_id,
                "user_id": decision.user_id,
                "risk_score": decision.risk_score,
                "decision": decision.decision,
                "rules_triggered": rules,
                "amount": decision.amount,
                "currency": decision.currency,
                "channel": decision.channel,
                "location": decision.location,
                "device_id": decision.device_id,
                "timestamp": decision.timestamp,
            })

    return results


@app.get("/statistics")
async def get_statistics(db: Session = Depends(get_db)):
    """Get fraud detection statistics."""
    total_transactions = db.query(Transaction).count()
    total_decisions = db.query(FraudDecision).count()

    allowed = db.query(FraudDecision).filter(FraudDecision.decision == "ALLOW").count()
    flagged = db.query(FraudDecision).filter(FraudDecision.decision == "FLAG").count()
    blocked = db.query(FraudDecision).filter(FraudDecision.decision == "BLOCK").count()

    return {
        "total_transactions": total_transactions,
        "total_decisions": total_decisions,
        "decisions": {
            "allow": allowed,
            "flag": flagged,
            "block": blocked,
        },
        "allow_percentage": round((allowed / total_decisions * 100) if total_decisions > 0 else 0, 2),
        "flag_percentage": round((flagged / total_decisions * 100) if total_decisions > 0 else 0, 2),
        "block_percentage": round((blocked / total_decisions * 100) if total_decisions > 0 else 0, 2),
    }
