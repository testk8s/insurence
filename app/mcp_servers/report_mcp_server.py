"""MCP Server 4: Report Generation (CSV/JSON — lightweight for local demo)"""
import json
import csv
import io
from typing import Dict, Any, List
from datetime import datetime


class ReportMCPServer:
    """MCP Server for generating claim assessment reports in CSV and JSON formats."""

    SERVER_NAME = "report-generator"
    VERSION = "1.0.0"

    def generate_claim_report(self, claim_data: Dict[str, Any], prediction: Dict[str, Any]) -> str:
        """Generate a structured claim assessment report as JSON string."""
        report = {
            "report_type": "CLAIM_ASSESSMENT",
            "generated_at": datetime.utcnow().isoformat(),
            "claim_summary": {
                "claim_id": claim_data.get("claim_id"),
                "policy_id": claim_data.get("policy_id"),
                "claim_type": claim_data.get("claim_type"),
                "requested_amount": claim_data.get("claim_amount_requested"),
            },
            "assessment_result": {
                "predicted_payout": prediction.get("predicted_payout"),
                "confidence_score": prediction.get("confidence_score"),
                "risk_score": prediction.get("risk_score"),
                "fraud_probability": prediction.get("fraud_probability"),
                "status": prediction.get("claim_status"),
                "requires_human_review": prediction.get("requires_human_review"),
            },
            "compliance": {
                "status": prediction.get("compliance_status"),
                "score": prediction.get("compliance_score"),
                "gdpr_notification": prediction.get("gdpr_notification_required", True),
            },
            "top_features": dict(list(prediction.get("feature_importance", {}).items())[:5]),
            "agent_insights": prediction.get("agent_insights", {}),
        }
        return json.dumps(report, indent=2, default=str)

    def generate_csv_report(self, claims: List[Dict[str, Any]]) -> str:
        """Generate a CSV report for a list of claims."""
        if not claims:
            return "claim_id,policy_id,predicted_payout,status\n"
        output = io.StringIO()
        fieldnames = ["claim_id", "policy_id", "claim_type", "predicted_payout",
                      "confidence_score", "risk_score", "fraud_probability", "status"]
        writer = csv.DictWriter(output, fieldnames=fieldnames, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(claims)
        return output.getvalue()

    def list_capabilities(self) -> list:
        return ["generate_claim_report", "generate_csv_report"]
