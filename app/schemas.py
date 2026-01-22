"""Pydantic schemas for request/response validation."""
from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


class TransactionBase(BaseModel):
    """Base schema for transaction data."""
    transaction_id: str
    amount: float = Field(gt=0)
    merchant_id: str
    customer_id: str


class TransactionCreate(TransactionBase):
    """Schema for creating a transaction."""
    pass


class Transaction(TransactionBase):
    """Schema for transaction response."""
    id: int
    is_fraud: bool
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class FraudPrediction(BaseModel):
    """Schema for fraud prediction response."""
    transaction_id: str
    is_fraud: bool
    confidence: float = Field(ge=0, le=1)
