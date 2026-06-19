import hashlib
import json
from typing import Dict, Any
from datetime import datetime
from app.agents.base_agent import BaseAgent


class AuditAgent(BaseAgent):
    """Creates immutable, cryptographically-hashed audit trails for every decision."""

    def __init__(self):
        super().__init__("AuditAgent")

    def _hash_log(self, data: dict) -> str:
        serialized = json.dumps(data, sort_keys=True, default=str)
        return hashlib.sha256(serialized.encode()).hexdigest()

    def process(self, context: Dict[str, Any]) -> Dict[str, Any]:
        self.log("Creating immutable audit record")
        audit_record = {
            "claim_id": context.get("claim_id"),
            "policy_id": context.get("policy_id"),
            "timestamp": datetime.utcnow().isoformat(),
            "predicted_payout": context.get("predicted_payout"),
            "confidence_score": context.get("confidence_score"),
            "risk_score": context.get("risk_score"),
            "fraud_probability": context.get("fraud_probability"),
            "compliance_status": context.get("compliance_status"),
            "compliance_score": context.get("compliance_score"),
            "requires_human_review": context.get("requires_human_review"),
            "claim_status": context.get("claim_status"),
            "agent_insights_summary": {
                k: v[:100] for k, v in context.get("agent_insights", {}).items()
            },
            "feature_importance_top3": dict(
                list(context.get("feature_importance", {}).items())[:3]
            ),
            "agent_timings": context.get("_agent_timings", {}),
        }

        audit_record["log_hash"] = self._hash_log(audit_record)
        context["audit_record"] = audit_record
        context["agent_insights"]["AuditAgent"] = (
            f"Audit record created. Hash: {audit_record['log_hash'][:16]}... "
            f"All {len(context.get('_agent_timings', {}))} agent steps logged."
        )
        return context
