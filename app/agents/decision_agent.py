from typing import Dict, Any
from app.agents.base_agent import BaseAgent
from app.models.ai_model import get_model
from app.skills.financial_assessment import FinancialAssessmentSkill


class DecisionAgent(BaseAgent):
    """Synthesizes all agent outputs into a final payout recommendation."""

    def __init__(self):
        super().__init__("DecisionAgent")
        self.model = get_model()
        self.financial_skill = FinancialAssessmentSkill()

    def process(self, context: Dict[str, Any]) -> Dict[str, Any]:
        self.log("Running final payout decision synthesis")

        # Get ML prediction
        predicted_payout, confidence = self.model.predict(context)
        feature_importance = self.model.get_feature_importance(context)

        # Apply business rules on top of ML prediction
        max_eligible = context.get("max_eligible_payout", predicted_payout)
        rules = context.get("regulatory_rules", {})
        deductible = rules.get("deductible", 0)
        precedent_factor = context.get("precedent_factor", 0.8)

        # Blend ML prediction with rule-based cap
        final_payout = min(predicted_payout, max_eligible)
        final_payout = max(0, final_payout - deductible)
        final_payout = round(final_payout * precedent_factor, 2)

        # Financial assessment
        financial = self.financial_skill.assess(context, final_payout)

        # Determine status
        if context.get("compliance_status") == "FAIL":
            status = "denied"
        elif context.get("requires_human_review", False):
            status = "pending_human_review"
        elif confidence < 0.65:
            status = "pending_human_review"
        elif final_payout >= context.get("claim_amount_requested", 0) * 0.8:
            status = "approved"
        else:
            status = "partially_approved"

        context["predicted_payout"] = final_payout
        context["confidence_score"] = confidence
        context["feature_importance"] = feature_importance
        context["claim_status"] = status
        context["financial_summary"] = financial
        context["agent_insights"]["DecisionAgent"] = (
            f"Final payout recommendation: ${final_payout:,.2f} "
            f"(confidence={confidence:.1%}, status={status}). "
            f"Applied deductible=${deductible:,}, precedent_factor={precedent_factor:.0%}."
        )
        return context
