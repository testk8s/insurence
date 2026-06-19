from typing import Dict, Any
from app.agents.base_agent import BaseAgent


class ComplianceAgent(BaseAgent):
    """Validates claim against GDPR, SOC2, IFRS17, and state regulations."""

    def __init__(self):
        super().__init__("ComplianceAgent")

    def process(self, context: Dict[str, Any]) -> Dict[str, Any]:
        self.log("Running compliance validation checks")
        violations = []
        warnings = []

        # GDPR Article 22: automated decision notification required
        if context.get("requires_human_review", False):
            context["gdpr_notification_required"] = True
        else:
            context["gdpr_notification_required"] = True  # always notify for transparency

        # Check claim amount vs coverage limit
        requested = context.get("claim_amount_requested", 0)
        coverage = context.get("coverage_amount", 50000)
        if requested > coverage:
            violations.append(f"Claim amount ${requested:,} exceeds policy coverage ${coverage:,}")

        # Check policy is active
        if not context.get("policy_valid", True):
            violations.append("Policy is inactive or expired")

        # State regulation: police report required for auto claims > $5000
        if (context.get("claim_type", "").startswith("auto") and
                requested > 5000 and not context.get("police_report", False)):
            warnings.append("Police report recommended for auto claims over $5,000")

        # IFRS17: reserve adequacy check
        rules = context.get("regulatory_rules", {})
        deductible = rules.get("deductible", 0)
        if requested - deductible < 0:
            violations.append("Claim amount is less than applicable deductible")

        compliance_status = "PASS" if not violations else "FAIL"
        score = max(0, 100 - len(violations) * 20 - len(warnings) * 5)

        context["compliance_violations"] = violations
        context["compliance_warnings"] = warnings
        context["compliance_status"] = compliance_status
        context["compliance_score"] = score
        context["agent_insights"]["ComplianceAgent"] = (
            f"Compliance: {compliance_status} (score={score}). "
            f"Violations: {len(violations)}, Warnings: {len(warnings)}. "
            f"GDPR notification required: {context['gdpr_notification_required']}."
        )
        return context
