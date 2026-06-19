"""Main agentic pipeline orchestrator."""
import uuid
import time
from typing import Dict, Any
from datetime import datetime

from app.agents.customer_agent import CustomerAgent
from app.agents.knowledge_agent import KnowledgeAgent
from app.agents.compliance_agent import ComplianceAgent
from app.agents.risk_agent import RiskAgent
from app.agents.decision_agent import DecisionAgent
from app.agents.audit_agent import AuditAgent
from app.hooks.input_validation_hook import InputValidationHook
from app.hooks.security_hook import SecurityHook
from app.hooks.governance_hook import GovernanceHook
from app.hooks.audit_hook import AuditHook
from app.hooks.output_validation_hook import OutputValidationHook


class ClaimAssessmentPipeline:
    """Orchestrates the full multi-agent claim assessment pipeline."""

    def __init__(self):
        # Agents
        self.customer_agent = CustomerAgent()
        self.knowledge_agent = KnowledgeAgent()
        self.compliance_agent = ComplianceAgent()
        self.risk_agent = RiskAgent()
        self.decision_agent = DecisionAgent()
        self.audit_agent = AuditAgent()
        # Hooks
        self.input_validation = InputValidationHook()
        self.security_hook = SecurityHook()
        self.governance_hook = GovernanceHook()
        self.audit_hook = AuditHook()
        self.output_validation = OutputValidationHook()

    def run(self, claim_data: dict) -> Dict[str, Any]:
        start_time = time.time()

        # === HOOK 1: Input Validation ===
        validation = self.input_validation.run(claim_data)
        if not validation["valid"]:
            return {"error": "Validation failed", "details": validation["errors"], "claim_id": None}

        # === HOOK 2: Security (PII masking, injection check) ===
        security = self.security_hook.run({
            k: v for k, v in claim_data.items() if isinstance(v, str)
        })
        if not security["security_passed"]:
            return {"error": "Security check failed", "details": security["pii_detected"], "claim_id": None}

        # Build context
        context = {**claim_data}
        context["claim_id"] = str(uuid.uuid4())
        context["agent_insights"] = {}
        context["submitted_at"] = datetime.utcnow().isoformat()

        # === AGENT PIPELINE ===
        context = self.customer_agent.run(context)
        context = self.knowledge_agent.run(context)
        context = self.risk_agent.run(context)
        context = self.compliance_agent.run(context)
        context = self.decision_agent.run(context)
        context = self.audit_agent.run(context)

        # === HOOK 3: Output Validation ===
        context = self.output_validation.run(context)

        # === HOOK 4: Governance ===
        context = self.governance_hook.run(context)

        # === HOOK 5: Audit trail ===
        context = self.audit_hook.run(context, stage="final")

        processing_time = round((time.time() - start_time) * 1000, 2)
        context["processing_time_ms"] = processing_time

        return context


_pipeline_instance = None


def get_pipeline() -> ClaimAssessmentPipeline:
    global _pipeline_instance
    if _pipeline_instance is None:
        _pipeline_instance = ClaimAssessmentPipeline()
    return _pipeline_instance
