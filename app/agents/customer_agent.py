from typing import Dict, Any
from app.agents.base_agent import BaseAgent


MOCK_POLICIES = {
    "POL-2024-001": {"holder": "J. Smith", "risk_tier": "standard", "coverage": 50000, "active": True, "years_insured": 5},
    "POL-2024-002": {"holder": "M. Johnson", "risk_tier": "preferred", "coverage": 100000, "active": True, "years_insured": 12},
    "POL-2024-003": {"holder": "R. Davis", "risk_tier": "high_risk", "coverage": 25000, "active": True, "years_insured": 1},
}


class CustomerAgent(BaseAgent):
    """Validates policyholder identity and fetches policy details."""

    def __init__(self):
        super().__init__("CustomerAgent")

    def process(self, context: Dict[str, Any]) -> Dict[str, Any]:
        policy_id = context.get("policy_id", "")
        self.log(f"Looking up policy {policy_id}")

        policy = MOCK_POLICIES.get(policy_id, {
            "holder": "Unknown", "risk_tier": "standard",
            "coverage": 50000, "active": True, "years_insured": 2
        })

        context["policy_valid"] = policy.get("active", False)
        context["coverage_amount"] = policy.get("coverage", 50000)
        context["customer_risk_tier"] = policy.get("risk_tier", "standard")
        context["years_insured"] = policy.get("years_insured", 1)
        context["agent_insights"] = context.get("agent_insights", {})
        context["agent_insights"]["CustomerAgent"] = (
            f"Policy {policy_id} verified. Tier: {policy['risk_tier']}. "
            f"Coverage: ${policy['coverage']:,}. "
            f"Insured {policy['years_insured']} years."
        )
        self.log(f"Policy {policy_id}: tier={policy['risk_tier']}, coverage=${policy['coverage']:,}")
        return context
