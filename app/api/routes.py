from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from datetime import datetime
from typing import List
import uuid

from app.schemas.claim import ClaimSubmitRequest, ClaimResponse, FeedbackRequest, ClaimStatus
from app.db.database import get_db, Claim, Prediction, Feedback, AuditLog
from app.utils.pipeline import get_pipeline
from app.mcp_servers.report_mcp_server import ReportMCPServer

router = APIRouter(prefix="/api/v1", tags=["claims"])


@router.post("/claims/submit", response_model=ClaimResponse)
async def submit_claim(request: ClaimSubmitRequest, db: Session = Depends(get_db)):
    """Submit a claim for AI-powered assessment and payout prediction."""
    claim_data = request.model_dump()

    # Run the full agentic pipeline
    pipeline = get_pipeline()
    result = pipeline.run(claim_data)

    if "error" in result:
        raise HTTPException(status_code=422, detail=result)

    claim_id = result["claim_id"]

    # Persist claim to DB
    claim_record = Claim(
        id=claim_id,
        policy_id=request.policy_id,
        claim_type=request.claim_type.value,
        incident_date=str(request.incident_date),
        claim_amount_requested=request.claim_amount_requested,
        description_hash=str(hash(request.description)),
        claimant_age=request.claimant_age,
        vehicle_age_years=request.vehicle_age_years,
        previous_claims=request.previous_claims,
        location=request.location,
        damage_severity=request.damage_severity,
        police_report=request.police_report,
        witnesses=request.witnesses,
        medical_expenses=request.medical_expenses,
        status=result.get("claim_status", "submitted"),
    )
    db.add(claim_record)

    # Persist prediction
    prediction_record = Prediction(
        id=str(uuid.uuid4()),
        claim_id=claim_id,
        predicted_payout=result.get("predicted_payout", 0),
        confidence_score=result.get("confidence_score", 0),
        risk_score=result.get("risk_score", 0),
        fraud_probability=result.get("fraud_probability", 0),
        requires_human_review=result.get("requires_human_review", False),
        feature_importance=result.get("feature_importance", {}),
        compliance_status=result.get("compliance_status", "PASS"),
        agent_insights=result.get("agent_insights", {}),
        model_version="1.0.0",
        processing_time_ms=result.get("processing_time_ms", 0),
    )
    db.add(prediction_record)

    # Persist audit log
    audit_record = result.get("audit_record", {})
    if audit_record:
        log = AuditLog(
            id=str(uuid.uuid4()),
            claim_id=claim_id,
            action="claim_assessed",
            agent_name="pipeline",
            details=result.get("agent_insights", {}),
            log_hash=audit_record.get("log_hash", ""),
        )
        db.add(log)

    db.commit()

    from app.schemas.claim import PredictionResult
    prediction_result = PredictionResult(
        claim_id=claim_id,
        predicted_payout=result.get("predicted_payout", 0),
        confidence_score=result.get("confidence_score", 0),
        risk_score=result.get("risk_score", 0),
        fraud_probability=result.get("fraud_probability", 0),
        requires_human_review=result.get("requires_human_review", False),
        status=ClaimStatus(result.get("claim_status", "submitted")),
        feature_importance=result.get("feature_importance", {}),
        compliance_status=result.get("compliance_status", "PASS"),
        agent_insights=result.get("agent_insights", {}),
        processing_time_ms=result.get("processing_time_ms", 0),
    )

    return ClaimResponse(
        claim_id=claim_id,
        status=ClaimStatus(result.get("claim_status", "submitted")),
        prediction=prediction_result,
        message="Claim assessed successfully",
        timestamp=datetime.utcnow(),
    )


@router.get("/claims/{claim_id}")
async def get_claim(claim_id: str, db: Session = Depends(get_db)):
    """Retrieve claim details and its prediction."""
    claim = db.query(Claim).filter(Claim.id == claim_id).first()
    if not claim:
        raise HTTPException(status_code=404, detail="Claim not found")
    prediction = db.query(Prediction).filter(Prediction.claim_id == claim_id).first()
    return {"claim": claim.__dict__, "prediction": prediction.__dict__ if prediction else None}


@router.post("/claims/{claim_id}/feedback")
async def submit_feedback(claim_id: str, request: FeedbackRequest, db: Session = Depends(get_db)):
    """Submit adjuster feedback for model retraining loop."""
    claim = db.query(Claim).filter(Claim.id == claim_id).first()
    if not claim:
        raise HTTPException(status_code=404, detail="Claim not found")

    feedback = Feedback(
        id=str(uuid.uuid4()),
        claim_id=claim_id,
        adjuster_id=request.adjuster_id,
        actual_payout=request.actual_payout,
        notes=request.notes,
        override_reason=request.override_reason,
    )
    db.add(feedback)
    db.commit()
    return {"message": "Feedback recorded for model retraining", "feedback_id": feedback.id}


@router.get("/predictions/{claim_id}/explain")
async def explain_prediction(claim_id: str, db: Session = Depends(get_db)):
    """Return SHAP-style feature importance for a prediction."""
    prediction = db.query(Prediction).filter(Prediction.claim_id == claim_id).first()
    if not prediction:
        raise HTTPException(status_code=404, detail="Prediction not found")
    return {
        "claim_id": claim_id,
        "feature_importance": prediction.feature_importance,
        "confidence_score": prediction.confidence_score,
        "explanation": "Feature values show relative contribution to predicted payout. Higher = more influential.",
    }


@router.get("/audit/logs")
async def get_audit_logs(limit: int = 50, db: Session = Depends(get_db)):
    """Retrieve immutable audit logs."""
    logs = db.query(AuditLog).order_by(AuditLog.timestamp.desc()).limit(limit).all()
    return {"logs": [l.__dict__ for l in logs], "count": len(logs)}


@router.get("/metrics")
async def get_metrics(db: Session = Depends(get_db)):
    """Return system performance and model metrics."""
    total_claims = db.query(Claim).count()
    total_predictions = db.query(Prediction).count()
    total_feedback = db.query(Feedback).count()

    predictions = db.query(Prediction).all()
    avg_confidence = sum(p.confidence_score for p in predictions) / max(len(predictions), 1)
    human_review_count = sum(1 for p in predictions if p.requires_human_review)

    return {
        "total_claims": total_claims,
        "total_predictions": total_predictions,
        "total_feedback": total_feedback,
        "avg_confidence_score": round(avg_confidence, 4),
        "human_review_rate": round(human_review_count / max(total_predictions, 1), 4),
        "model_version": "1.0.0",
    }


@router.get("/claims")
async def list_claims(limit: int = 20, db: Session = Depends(get_db)):
    """List recent claims."""
    claims = db.query(Claim).order_by(Claim.submitted_at.desc()).limit(limit).all()
    result = []
    for claim in claims:
        pred = db.query(Prediction).filter(Prediction.claim_id == claim.id).first()
        result.append({
            "claim_id": claim.id,
            "policy_id": claim.policy_id,
            "claim_type": claim.claim_type,
            "claim_amount_requested": claim.claim_amount_requested,
            "status": claim.status,
            "predicted_payout": pred.predicted_payout if pred else None,
            "confidence_score": pred.confidence_score if pred else None,
            "submitted_at": str(claim.submitted_at),
        })
    return {"claims": result, "count": len(result)}


@router.get("/health")
async def health_check():
    return {"status": "healthy", "service": "Insurance Claim Assessment AI", "version": "1.0.0"}
