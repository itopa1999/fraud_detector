"""Pydantic schemas for request/response validation."""
from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime


class TransactionCreateRequest(BaseModel):
    """Schema for incoming transaction request."""
    user_id: int = Field(..., description="User ID")
    amount: float = Field(gt=0, description="Transaction amount in NGN")
    currency: str = Field(default="NGN", description="Currency code")
    channel: str = Field(..., description="Transaction channel (MOBILE, WEB, ATM, etc.)")
    location: str = Field(..., description="Transaction location")
    device_id: str = Field(..., description="Device ID")


class TransactionResponse(BaseModel):
    """Schema for transaction response."""
    id: int
    user_id: str
    transaction_id: str
    amount: float
    currency: str
    channel: str
    location: str
    device_id: str
    created_at: datetime

    class Config:
        from_attributes = True


class FraudDecisionResponse(BaseModel):
    """Schema for fraud detection decision response."""
    transaction_id: str
    user_id: str
    risk_score: int = Field(ge=0, le=100, description="Risk score from 0-100")
    decision: str = Field(..., description="ALLOW, FLAG, or BLOCK")
    rules_triggered: List[str] = Field(default_factory=list, description="List of rules that triggered")
    amount: float
    currency: str
    channel: str
    location: str
    device_id: str
    timestamp: datetime

    class Config:
        from_attributes = True


class FraudDecisionCreate(BaseModel):
    """Schema for creating fraud decision record."""
    transaction_id: str
    user_id: str
    risk_score: int
    decision: str
    rules_triggered: List[str]
    amount: float
    currency: str
    channel: str
    location: str
    device_id: str
