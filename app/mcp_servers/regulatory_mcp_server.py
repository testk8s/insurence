"""MCP Server 3: Regulatory Knowledge Base"""
from typing import Dict, Any, List


REGULATORY_KB = {
    "GDPR_ART22": {
        "title": "Automated Decision Making",
        "requirement": "Individuals must be notified of automated decisions affecting them and have right to human review.",
        "applicable_to": ["all_claim_types"],
        "action": "Include GDPR notification in all automated claim decisions"
    },
    "IFRS17": {
        "title": "IFRS 17 Insurance Contracts",
        "requirement": "Insurance liabilities measured at fulfillment cash flows plus contractual service margin.",
        "applicable_to": ["all_claim_types"],
        "action": "Set reserves at 115% of predicted payout"
    },
    "SOC2_CC6": {
        "title": "SOC2 Logical Access Controls",
        "requirement": "Authentication, authorization, and audit logging required for all system access.",
        "applicable_to": ["system_access"],
        "action": "Enforce JWT auth + immutable audit logs"
    },
    "STATE_AUTO_CA": {
        "title": "California Auto Insurance Regulation",
        "requirement": "Claims must be acknowledged within 10 days; settled within 40 days.",
        "applicable_to": ["auto_collision", "auto_theft"],
        "action": "California auto claims: 40-day settlement SLA"
    },
    "ANTI_FRAUD_US": {
        "title": "US Insurance Fraud Act",
        "requirement": "Insurers must report suspected fraud to state fraud bureaus.",
        "applicable_to": ["all_claim_types"],
        "action": "Flag fraud score > 0.6 for bureau report"
    }
}


class RegulatoryMCPServer:
    """MCP Server for accessing the regulatory and compliance knowledge base."""

    SERVER_NAME = "regulatory-knowledge-base"
    VERSION = "1.0.0"

    def get_regulation(self, regulation_id: str) -> Dict[str, Any]:
        reg = REGULATORY_KB.get(regulation_id)
        if not reg:
            return {"error": f"Regulation {regulation_id} not found"}
        return {**reg, "regulation_id": regulation_id}

    def get_applicable_regulations(self, claim_type: str) -> List[Dict[str, Any]]:
        applicable = []
        for reg_id, reg in REGULATORY_KB.items():
            if "all_claim_types" in reg["applicable_to"] or claim_type in reg["applicable_to"]:
                applicable.append({**reg, "regulation_id": reg_id})
        return applicable

    def search_regulations(self, keyword: str) -> List[Dict[str, Any]]:
        keyword_lower = keyword.lower()
        results = []
        for reg_id, reg in REGULATORY_KB.items():
            if keyword_lower in reg["title"].lower() or keyword_lower in reg["requirement"].lower():
                results.append({**reg, "regulation_id": reg_id})
        return results

    def list_capabilities(self) -> list:
        return ["get_regulation", "get_applicable_regulations", "search_regulations"]
