from sqlalchemy import create_engine, Column, String, Float, Integer, Boolean, DateTime, Text, JSON
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime
import uuid
import os

from app.config import settings

os.makedirs(os.path.dirname(settings.DATABASE_URL.replace("sqlite:///", "")), exist_ok=True)

engine = create_engine(
    settings.DATABASE_URL,
    connect_args={"check_same_thread": False} if "sqlite" in settings.DATABASE_URL else {}
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


class Policyholder(Base):
    __tablename__ = "policyholders"
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    policy_id = Column(String, unique=True, index=True, nullable=False)
    name_encrypted = Column(String)
    email_hash = Column(String)
    phone_masked = Column(String)
    date_of_birth_year = Column(Integer)
    location = Column(String)
    policy_type = Column(String)
    policy_start_date = Column(String)
    policy_end_date = Column(String)
    coverage_amount = Column(Float)
    risk_tier = Column(String)
    created_at = Column(DateTime, default=datetime.utcnow)


class Claim(Base):
    __tablename__ = "claims"
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    policy_id = Column(String, index=True, nullable=False)
    claim_type = Column(String, nullable=False)
    incident_date = Column(String)
    claim_amount_requested = Column(Float)
    description_hash = Column(String)
    claimant_age = Column(Integer)
    vehicle_age_years = Column(Integer)
    previous_claims = Column(Integer, default=0)
    location = Column(String)
    damage_severity = Column(String)
    police_report = Column(Boolean, default=False)
    witnesses = Column(Integer, default=0)
    medical_expenses = Column(Float, default=0.0)
    status = Column(String, default="submitted")
    submitted_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class Prediction(Base):
    __tablename__ = "predictions"
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    claim_id = Column(String, index=True, nullable=False)
    predicted_payout = Column(Float)
    confidence_score = Column(Float)
    risk_score = Column(Float)
    fraud_probability = Column(Float)
    requires_human_review = Column(Boolean, default=False)
    feature_importance = Column(JSON)
    compliance_status = Column(String)
    agent_insights = Column(JSON)
    model_version = Column(String)
    processing_time_ms = Column(Float)
    created_at = Column(DateTime, default=datetime.utcnow)


class Feedback(Base):
    __tablename__ = "feedback"
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    claim_id = Column(String, index=True, nullable=False)
    adjuster_id = Column(String)
    actual_payout = Column(Float)
    notes = Column(Text)
    override_reason = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)


class AuditLog(Base):
    __tablename__ = "audit_logs"
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    claim_id = Column(String, index=True)
    action = Column(String, nullable=False)
    agent_name = Column(String)
    details = Column(JSON)
    user_id = Column(String)
    ip_address = Column(String)
    log_hash = Column(String)
    timestamp = Column(DateTime, default=datetime.utcnow)


class ModelMetadata(Base):
    __tablename__ = "model_metadata"
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    version = Column(String, unique=True)
    model_type = Column(String)
    accuracy = Column(Float)
    precision = Column(Float)
    recall = Column(Float)
    f1_score = Column(Float)
    mae = Column(Float)
    training_samples = Column(Integer)
    is_active = Column(Boolean, default=True)
    trained_at = Column(DateTime, default=datetime.utcnow)


def init_db():
    Base.metadata.create_all(bind=engine)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
