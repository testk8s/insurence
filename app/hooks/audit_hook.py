import hashlib
import json
import logging
from datetime import datetime
from typing import Dict, Any

logger = logging.getLogger(__name__)


class AuditHook:
    """Creates immutable, signed audit log entries for every pipeline step."""

    AUDIT_SIGNING_KEY = "insurance-audit-v1"

    def _sign(self, data: dict) -> str:
        payload = json.dumps(data, sort_keys=True, default=str)
        return hashlib.sha256(f"{self.AUDIT_SIGNING_KEY}:{payload}".encode()).hexdigest()

    def run(self, context: Dict[str, Any], stage: str = "pipeline") -> Dict[str, Any]:
        entry = {
            "stage": stage,
            "claim_id": context.get("claim_id"),
            "policy_id": context.get("policy_id"),
            "timestamp": datetime.utcnow().isoformat(),
            "predicted_payout": context.get("predicted_payout"),
            "claim_status": context.get("claim_status"),
            "requires_human_review": context.get("requires_human_review"),
            "compliance_status": context.get("compliance_status"),
            "risk_score": context.get("risk_score"),
            "fraud_probability": context.get("fraud_probability"),
            "agents_run": list(context.get("_agent_timings", {}).keys()),
        }
        entry["signature"] = self._sign(entry)

        # Append to context's audit trail
        if "audit_trail" not in context:
            context["audit_trail"] = []
        context["audit_trail"].append(entry)

        logger.info(f"AUDIT [{stage}] claim={entry['claim_id']} sig={entry['signature'][:16]}...")
        return context
