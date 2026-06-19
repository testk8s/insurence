from typing import Dict, Any, List


REGULATORY_FRAMEWORKS = {
    "GDPR": {
        "article_22": "Automated decision-making notification required",
        "article_17": "Right to erasure supported",
    },
    "SOC2": {
        "CC6.1": "Logical access controls enforced",
        "CC7.2": "Anomaly detection active",
    },
    "IFRS17": {
        "PAA": "Premium allocation approach for short-duration contracts",
        "reserve": "Reserve adequacy check required",
    },
    "STATE_REGS": {
        "police_report_threshold": 5000,
        "max_processing_days": 30,
    }
}


class ComplianceValidationSkill:
    """Rule engine for regulatory compliance validation."""

    def validate(self, context: Dict[str, Any]) -> Dict[str, Any]:
        results = {"frameworks_checked": [], "violations": [], "warnings": [], "score": 100}

        # GDPR checks
        results["frameworks_checked"].append("GDPR")
        results["gdpr_notification"] = True  # Always notify per Art. 22

        # IFRS17 reserve check
        results["frameworks_checked"].append("IFRS17")
        requested = context.get("claim_amount_requested", 0)
        coverage = context.get("coverage_amount", 50000)
        if requested > coverage:
            results["violations"].append(f"IFRS17: Claim ${requested:,} > coverage ${coverage:,}")
            results["score"] -= 30

        # State regs: police report
        results["frameworks_checked"].append("STATE_REGS")
        threshold = REGULATORY_FRAMEWORKS["STATE_REGS"]["police_report_threshold"]
        if requested > threshold and not context.get("police_report", False):
            results["warnings"].append(f"STATE_REGS: Police report recommended for claims > ${threshold:,}")
            results["score"] -= 5

        # SOC2 logging compliance
        results["frameworks_checked"].append("SOC2")
        if not context.get("claim_id"):
            results["violations"].append("SOC2: Missing claim ID for audit trail")
            results["score"] -= 20

        results["score"] = max(0, results["score"])
        results["status"] = "PASS" if not results["violations"] else "FAIL"
        return results
