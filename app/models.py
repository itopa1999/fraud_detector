"""SQLAlchemy models for database tables."""
from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime
from sqlalchemy.sql import func
from app.database import Base
from datetime import datetime

class Transaction(Base):
    """Transaction model for fraud detection."""
    __tablename__ = "transactions"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(String, index=True, nullable=False)
    transaction_id = Column(String, unique=True, index=True, nullable=False)
    amount = Column(Float, nullable=False)
    currency = Column(String, default="NGN")
    channel = Column(String, nullable=False)  # MOBILE, WEB, ATM, etc.
    location = Column(String, nullable=False)
    device_id = Column(String, index=True, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())


class FraudDecision(Base):
    """Stores fraud detection decisions and audit logs."""
    __tablename__ = "fraud_decisions"

    id = Column(Integer, primary_key=True, index=True)
    transaction_id = Column(String, index=True, nullable=False)  # References Transaction.transaction_id
    user_id = Column(String, index=True, nullable=False)
    risk_score = Column(Integer, nullable=False)  # 0-100
    decision = Column(String, nullable=False)  # ALLOW, FLAG, BLOCK
    rules_triggered = Column(String)  # JSON string of triggered rules
    amount = Column(Float, nullable=False)
    currency = Column(String, default="NGN")
    channel = Column(String, nullable=False)
    location = Column(String, nullable=False)
    device_id = Column(String, nullable=False)
    timestamp = Column(DateTime(timezone=True), server_default=func.now(), index=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())