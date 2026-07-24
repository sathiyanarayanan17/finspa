"""
Pydantic models for request/response schemas.
"""

from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
from enum import Enum


class RiskLevel(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class TransactionRequest(BaseModel):
    """Incoming UPI transaction for fraud analysis."""
    transaction_id: str = Field(..., description="Unique transaction identifier")
    user_id: str = Field(..., description="UPI user identifier")
    amount: float = Field(..., gt=0, description="Transaction amount in INR")
    merchant_category: str = Field(..., description="Merchant category code")
    device_type: str = Field(default="android", description="Device type")
    device_fingerprint: str = Field(..., description="Device fingerprint hash")
    city: str = Field(..., description="Transaction city")
    upi_app: str = Field(default="GooglePay", description="UPI app used")
    is_new_device: bool = Field(default=False, description="Is this a new device")
    beneficiary_is_new: bool = Field(default=False, description="Is beneficiary new")
    is_international: bool = Field(default=False, description="International transaction")
    latitude: Optional[float] = None
    longitude: Optional[float] = None


class RiskExplanation(BaseModel):
    """SHAP-based explanation for risk decision."""
    factor: str
    contribution: float
    description: str


class FraudDecision(BaseModel):
    """Fraud detection decision response."""
    transaction_id: str
    risk_score: float = Field(..., ge=0, le=1, description="Risk score 0-1")
    risk_level: RiskLevel
    is_blocked: bool
    decision: str  # "APPROVE", "BLOCK", "CHALLENGE"
    processing_time_ms: float
    explanations: List[RiskExplanation]
    model_version: str = "v1.0.0"
    timestamp: str


class TransactionHistory(BaseModel):
    """Transaction with fraud analysis result."""
    transaction_id: str
    user_id: str
    amount: float
    merchant_category: str
    city: str
    risk_score: float
    risk_level: RiskLevel
    decision: str
    timestamp: str
    is_fraud: bool


class DashboardStats(BaseModel):
    """Dashboard summary statistics."""
    total_transactions: int
    blocked_transactions: int
    total_amount_processed: float
    total_amount_blocked: float
    avg_risk_score: float
    fraud_detection_rate: float
    false_positive_rate: float
    avg_processing_time_ms: float
    transactions_per_minute: float


class HealthResponse(BaseModel):
    """Health check response."""
    status: str
    model_loaded: bool
    version: str
    uptime_seconds: float
