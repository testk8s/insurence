from typing import Dict, Any


class OutputValidationHook:
    """Validates prediction outputs: confidence thresholds, range checks, hallucination detection."""

    MAX_PAYOUT = 500000
    MIN_CONFIDENCE = 0.60
    VALID_STATUSES = {"submitted", "under_review", "approved", "partially_approved",
                      "denied", "pending_human_review"}

    def run(self, context: Dict[str, Any]) -> Dict[str, Any]:
        issues = []
        payout = context.get("predicted_payout", 0)
        confidence = context.get("confidence_score", 0)
        status = context.get("claim_status", "")

        # Range check
        if payout < 0:
            issues.append("Predicted payout cannot be negative")
            context["predicted_payout"] = 0
        if payout > self.MAX_PAYOUT:
            issues.append(f"Predicted payout ${payout:,} exceeds max ${self.MAX_PAYOUT:,}")
            context["predicted_payout"] = self.MAX_PAYOUT

        # Confidence threshold
        if confidence < self.MIN_CONFIDENCE:
            issues.append(f"Confidence {confidence:.1%} below minimum {self.MIN_CONFIDENCE:.0%}")
            context["requires_human_review"] = True

        # Status validity
        if status not in self.VALID_STATUSES:
            issues.append(f"Invalid claim status: {status}")
            context["claim_status"] = "under_review"

        # Hallucination detection: payout should not exceed requested amount by >10%
        requested = context.get("claim_amount_requested", 0)
        if payout > requested * 1.10:
            issues.append(
                f"Predicted payout ${payout:,} exceeds requested ${requested:,} by >10% — potential hallucination"
            )
            context["predicted_payout"] = min(payout, requested)

        # Feature importance completeness check
        fi = context.get("feature_importance", {})
        if len(fi) == 0:
            issues.append("No feature importance values returned — explainability missing")

        context["output_validation_issues"] = issues
        context["output_valid"] = len(issues) == 0
        return context
