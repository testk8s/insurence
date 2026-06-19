from pydantic import BaseModel, Field, field_validator
from typing import Optional, Dict, Any, List
from datetime import date, datetime
from enum import Enum


class ClaimType(str, Enum):
    auto_collision = "auto_collision"
    auto_theft = "auto_theft"
    property_damage = "property_damage"
    liability = "liability"
    medical = "medical"
    life = "life"
    travel = "travel"


class ClaimStatus(str, Enum):
    submitted = "submitted"
    under_review = "under_review"
    approved = "approved"
    partially_approved = "partially_approved"
    denied = "denied"
    pending_human_review = "pending_human_review"


class ClaimSubmitRequest(BaseModel):
    policy_id: str = Field(..., min_length=3, max_length=50)
    claim_type: ClaimType
    incident_date: date
    claim_amount_requested: float = Field(..., gt=0, le=500000)
    description: str = Field(..., min_length=10, max_length=2000)
    claimant_age: int = Field(..., ge=18, le=100)
    vehicle_age_years: Optional[int] = Field(None, ge=0, le=50)
    previous_claims: int = Field(default=0, ge=0, le=50)
    location: str = Field(..., min_length=2, max_length=100)
    damage_severity: Optional[str] = Field(None, pattern="^(minor|moderate|severe|total_loss)$")
    police_report: Optional[bool] = Field(default=False)
    witnesses: Optional[int] = Field(default=0, ge=0)
    medical_expenses: Optional[float] = Field(default=0.0, ge=0)

    @field_validator("incident_date")
    @classmethod
    def incident_date_not_future(cls, v: date) -> date:
        if v > date.today():
            raise ValueError("Incident date cannot be in the future")
        return v


class PredictionResult(BaseModel):
    claim_id: str
    predicted_payout: float
    confidence_score: float
    risk_score: float
    fraud_probability: float
    requires_human_review: bool
    status: ClaimStatus
    feature_importance: Dict[str, float]
    compliance_status: str
    agent_insights: Dict[str, str]
    processing_time_ms: float


class FeedbackRequest(BaseModel):
    claim_id: str
    adjuster_id: str
    actual_payout: float = Field(..., ge=0)
    notes: Optional[str] = Field(None, max_length=1000)
    override_reason: Optional[str] = Field(None, max_length=500)


class ClaimResponse(BaseModel):
    claim_id: str
    status: ClaimStatus
    prediction: Optional[PredictionResult] = None
    message: str
    timestamp: datetime
