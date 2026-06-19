"""MCP Server 1: Insurance Policy Document Reader"""
from typing import Dict, Any, Optional


POLICY_DATABASE = {
    "POL-2024-001": {
        "type": "auto_comprehensive", "coverage": 50000, "deductible": 500,
        "terms": "Standard auto coverage. Collision, theft, liability included.",
        "exclusions": ["Racing", "Intentional damage", "War"],
        "premium": 1200, "active": True
    },
    "POL-2024-002": {
        "type": "auto_premium", "coverage": 100000, "deductible": 250,
        "terms": "Premium auto coverage with rental reimbursement.",
        "exclusions": ["Racing", "Commercial use"],
        "premium": 2400, "active": True
    },
    "POL-2024-003": {
        "type": "auto_basic", "coverage": 25000, "deductible": 1000,
        "terms": "Basic coverage for liability and collision.",
        "exclusions": ["Theft", "Weather damage", "Racing"],
        "premium": 600, "active": True
    },
}


class PolicyMCPServer:
    """MCP Server for reading insurance policy documents and terms."""

    SERVER_NAME = "insurance-policy-reader"
    VERSION = "1.0.0"

    def get_policy(self, policy_id: str) -> Dict[str, Any]:
        policy = POLICY_DATABASE.get(policy_id)
        if not policy:
            return {"error": f"Policy {policy_id} not found", "found": False}
        return {**policy, "policy_id": policy_id, "found": True}

    def get_policy_terms(self, policy_id: str) -> str:
        policy = POLICY_DATABASE.get(policy_id, {})
        return policy.get("terms", "Policy terms not available.")

    def get_exclusions(self, policy_id: str) -> list:
        policy = POLICY_DATABASE.get(policy_id, {})
        return policy.get("exclusions", [])

    def check_coverage_applies(self, policy_id: str, claim_type: str) -> bool:
        policy = POLICY_DATABASE.get(policy_id, {})
        if not policy.get("active", False):
            return False
        exclusions = [e.lower() for e in policy.get("exclusions", [])]
        return claim_type.lower() not in exclusions

    def list_capabilities(self) -> list:
        return ["get_policy", "get_policy_terms", "get_exclusions", "check_coverage_applies"]
