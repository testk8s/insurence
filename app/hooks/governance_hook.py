from typing import Dict, Any


class GovernanceHook:
    """Bias detection, fairness metrics, and policy compliance enforcement."""

    # Protected attributes for bias monitoring
    PROTECTED_AGE_BANDS = {"young": (18, 25), "senior": (65, 100)}
    FAIRNESS_THRESHOLD = 0.15  # max allowed disparity

    def run(self, context: Dict[str, Any]) -> Dict[str, Any]:
        warnings = []
        bias_flags = []

        predicted_payout = context.get("predicted_payout", 0)
        requested = context.get("claim_amount_requested", 0)
        age = context.get("claimant_age", 35)
        confidence = context.get("confidence_score", 0.8)

        # Bias check: age-based disparity flag
        payout_ratio = predicted_payout / max(requested, 1)
        for band_name, (low, high) in self.PROTECTED_AGE_BANDS.items():
            if low <= age <= high and payout_ratio < 0.5:
                bias_flags.append(
                    f"Low payout ratio ({payout_ratio:.1%}) for {band_name} claimant (age {age}). Review for age bias."
                )

        # Confidence enforcement
        if confidence < 0.60:
            warnings.append(f"Prediction confidence {confidence:.1%} below 60% threshold — human review required")
            context["requires_human_review"] = True

        # High-value claims require human review
        if predicted_payout > 50000:
            warnings.append(f"Payout ${predicted_payout:,} exceeds $50K threshold — human-in-the-loop required")
            context["requires_human_review"] = True

        # Explainability: ensure feature importance is present
        if not context.get("feature_importance"):
            warnings.append("Feature importance missing — explainability requirement not met")

        governance_score = max(0, 100 - len(bias_flags) * 25 - len(warnings) * 5)

        context["governance_warnings"] = warnings
        context["bias_flags"] = bias_flags
        context["governance_score"] = governance_score
        context["governance_passed"] = len(bias_flags) == 0
        return context
