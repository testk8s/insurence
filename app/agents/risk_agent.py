from typing import Dict, Any
from app.agents.base_agent import BaseAgent
from app.skills.fraud_detection import FraudDetectionSkill
from app.skills.risk_analysis import RiskAnalysisSkill


class RiskAgent(BaseAgent):
    """Scores claim risk and fraud probability using ML and rule-based signals."""

    def __init__(self):
        super().__init__("RiskAgent")
        self.fraud_skill = FraudDetectionSkill()
        self.risk_skill = RiskAnalysisSkill()

    def process(self, context: Dict[str, Any]) -> Dict[str, Any]:
        self.log("Running risk and fraud analysis")

        risk_result = self.risk_skill.assess(context)
        fraud_result = self.fraud_skill.detect(context)

        risk_score = risk_result["risk_score"]
        fraud_prob = fraud_result["fraud_probability"]

        requires_review = (
            risk_score > 0.85 or
            fraud_prob > 0.6 or
            context.get("claim_amount_requested", 0) > 50000
        )

        context["risk_score"] = risk_score
        context["risk_factors"] = risk_result["risk_factors"]
        context["fraud_probability"] = fraud_prob
        context["fraud_signals"] = fraud_result["fraud_signals"]
        context["requires_human_review"] = requires_review
        context["agent_insights"]["RiskAgent"] = (
            f"Risk score: {risk_score:.2f} ({risk_result['risk_level']}). "
            f"Fraud probability: {fraud_prob:.1%}. "
            f"Key risk factors: {', '.join(risk_result['risk_factors'][:2]) or 'none'}. "
            f"Human review required: {requires_review}."
        )
        return context
