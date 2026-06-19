from typing import Dict, Any


class FinancialAssessmentSkill:
    """Damage valuation, reserves calculation, and financial impact analysis."""

    LOSS_RATIOS = {
        "auto_collision": 0.72, "auto_theft": 0.68, "property_damage": 0.75,
        "medical": 0.85, "liability": 0.65, "life": 0.90, "travel": 0.55
    }

    def assess(self, context: Dict[str, Any], final_payout: float) -> Dict[str, Any]:
        claim_type = context.get("claim_type", "auto_collision")
        requested = context.get("claim_amount_requested", 0)
        coverage = context.get("coverage_amount", 50000)

        expected_loss_ratio = self.LOSS_RATIOS.get(claim_type, 0.70)
        reserve_amount = final_payout * 1.15  # 15% buffer reserve
        payout_ratio = round(final_payout / max(requested, 1), 4)
        loss_impact = round(final_payout / max(coverage, 1), 4)
        savings_vs_requested = round(requested - final_payout, 2)

        return {
            "final_payout": round(final_payout, 2),
            "requested_amount": requested,
            "coverage_limit": coverage,
            "payout_ratio": payout_ratio,
            "reserve_set": round(reserve_amount, 2),
            "expected_loss_ratio": expected_loss_ratio,
            "actual_loss_ratio": loss_impact,
            "savings_vs_requested": savings_vs_requested,
            "financial_impact": "HIGH" if final_payout > 25000 else ("MEDIUM" if final_payout > 5000 else "LOW"),
        }
