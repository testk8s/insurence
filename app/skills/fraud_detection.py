import math
from typing import Dict, Any


class FraudDetectionSkill:
    """Anomaly detection and behavioral analysis for fraud signals."""

    def detect(self, context: Dict[str, Any]) -> Dict[str, Any]:
        signals = []
        fraud_score = 0.0

        requested = context.get("claim_amount_requested", 0)
        coverage = context.get("coverage_amount", 50000)
        prev_claims = context.get("previous_claims", 0)
        police_report = context.get("police_report", False)
        witnesses = context.get("witnesses", 0)
        severity = context.get("damage_severity", "moderate")
        claim_type = context.get("claim_type", "")
        medical = context.get("medical_expenses", 0)

        # Signal 1: Claim suspiciously close to coverage limit
        if coverage > 0 and requested / coverage > 0.95:
            fraud_score += 0.25
            signals.append("Claim amount very close to policy limit (>95%)")

        # Signal 2: Multiple recent claims
        if prev_claims >= 3:
            fraud_score += 0.15 * min(prev_claims / 5, 1)
            signals.append(f"High previous claim frequency ({prev_claims} claims)")

        # Signal 3: Total loss with no police report and no witnesses
        if severity == "total_loss" and not police_report and witnesses == 0:
            fraud_score += 0.30
            signals.append("Total loss claimed without police report or witnesses")

        # Signal 4: Medical expenses disproportionate to damage severity
        if claim_type == "auto_collision" and severity == "minor" and medical > 10000:
            fraud_score += 0.20
            signals.append(f"Medical expenses (${medical:,}) high for minor collision")

        # Signal 5: Theft claim with no police report
        if claim_type == "auto_theft" and not police_report:
            fraud_score += 0.35
            signals.append("Auto theft claim without police report")

        # Signal 6: Round-number claim amounts are slightly suspicious
        if requested > 1000 and requested == round(requested, -3):
            fraud_score += 0.05
            signals.append("Claim amount is a suspiciously round number")

        fraud_probability = round(min(fraud_score, 0.99), 4)
        fraud_level = (
            "NONE" if fraud_probability < 0.15 else
            "LOW" if fraud_probability < 0.35 else
            "MEDIUM" if fraud_probability < 0.60 else "HIGH"
        )

        return {
            "fraud_probability": fraud_probability,
            "fraud_level": fraud_level,
            "fraud_signals": signals,
        }
