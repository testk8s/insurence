"""MCP Server 2: Customer Information Fetcher (CRM Integration)"""
from typing import Dict, Any


CUSTOMER_DATABASE = {
    "POL-2024-001": {
        "customer_id": "CUST-001", "name_hash": "a1b2c3d4", "age": 35,
        "years_as_customer": 5, "payment_history": "excellent",
        "previous_claims": 1, "risk_segment": "standard", "lifetime_value": 6000
    },
    "POL-2024-002": {
        "customer_id": "CUST-002", "name_hash": "e5f6g7h8", "age": 52,
        "years_as_customer": 12, "payment_history": "excellent",
        "previous_claims": 0, "risk_segment": "preferred", "lifetime_value": 28800
    },
    "POL-2024-003": {
        "customer_id": "CUST-003", "name_hash": "i9j0k1l2", "age": 23,
        "years_as_customer": 1, "payment_history": "good",
        "previous_claims": 2, "risk_segment": "high_risk", "lifetime_value": 600
    },
}


class CustomerMCPServer:
    """MCP Server for fetching anonymized customer information."""

    SERVER_NAME = "customer-info-service"
    VERSION = "1.0.0"

    def get_customer_profile(self, policy_id: str) -> Dict[str, Any]:
        customer = CUSTOMER_DATABASE.get(policy_id)
        if not customer:
            return {"error": "Customer not found", "found": False}
        return {**customer, "policy_id": policy_id, "found": True}

    def get_claim_history(self, policy_id: str) -> Dict[str, Any]:
        customer = CUSTOMER_DATABASE.get(policy_id, {})
        return {
            "previous_claims": customer.get("previous_claims", 0),
            "risk_segment": customer.get("risk_segment", "standard"),
            "years_as_customer": customer.get("years_as_customer", 1),
        }

    def get_customer_value(self, policy_id: str) -> float:
        customer = CUSTOMER_DATABASE.get(policy_id, {})
        return customer.get("lifetime_value", 0.0)

    def list_capabilities(self) -> list:
        return ["get_customer_profile", "get_claim_history", "get_customer_value"]
