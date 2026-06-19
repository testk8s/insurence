from typing import Dict, Any
from app.agents.base_agent import BaseAgent


REGULATORY_RULES = {
    "auto_collision": {"max_payout_pct": 0.95, "depreciation_applies": True, "deductible": 500},
    "auto_theft": {"max_payout_pct": 0.90, "depreciation_applies": True, "deductible": 1000},
    "property_damage": {"max_payout_pct": 1.0, "depreciation_applies": False, "deductible": 250},
    "medical": {"max_payout_pct": 1.0, "depreciation_applies": False, "deductible": 0},
    "liability": {"max_payout_pct": 1.0, "depreciation_applies": False, "deductible": 0},
    "life": {"max_payout_pct": 1.0, "depreciation_applies": False, "deductible": 0},
    "travel": {"max_payout_pct": 0.85, "depreciation_applies": False, "deductible": 100},
}

PRECEDENT_ADJUSTMENTS = {
    "minor": 0.4, "moderate": 0.7, "severe": 0.9, "total_loss": 1.0
}


class KnowledgeAgent(BaseAgent):
    """Retrieves regulatory rules, policy terms, and case precedents."""

    def __init__(self):
        super().__init__("KnowledgeAgent")

    def process(self, context: Dict[str, Any]) -> Dict[str, Any]:
        claim_type = context.get("claim_type", "auto_collision")
        severity = context.get("damage_severity", "moderate")
        self.log(f"Fetching rules for claim_type={claim_type}, severity={severity}")

        rules = REGULATORY_RULES.get(claim_type, REGULATORY_RULES["auto_collision"])
        precedent_factor = PRECEDENT_ADJUSTMENTS.get(severity, 0.7)

        context["regulatory_rules"] = rules
        context["precedent_factor"] = precedent_factor
        context["max_eligible_payout"] = (
            min(context.get("claim_amount_requested", 0), context.get("coverage_amount", 50000))
            * rules["max_payout_pct"]
        )
        context["agent_insights"]["KnowledgeAgent"] = (
            f"Applicable rules: max_payout={rules['max_payout_pct']*100:.0f}% of claim, "
            f"deductible=${rules['deductible']:,}. "
            f"Precedent factor for '{severity}' severity: {precedent_factor:.0%}."
        )
        return context
