# Technical Design Document (TDD)
## Insurance Claim Assessment Agentic AI System

---

| Field | Value |
|-------|-------|
| **Document** | Technical Design Document |
| **Version** | 1.0.0 |
| **Date** | 2026-06-19 |
| **Status** | APPROVED |
| **Classification** | INTERNAL |
| **Authors** | AI Engineering Team |

---

## Table of Contents
1. Purpose and Scope
2. System Overview
3. Module Design
4. API Specification
5. Data Schema Design
6. Agent Design Patterns
7. Hook Lifecycle
8. ML Model Design
9. MCP Server Contracts
10. Error Handling Strategy
11. Security Design
12. Performance Design
13. Configuration Reference

---

## 1. Purpose and Scope

### 1.1 Purpose
This document defines the technical design for the Insurance Claim Assessment Agentic AI system. It covers module responsibilities, interface contracts, data schemas, and design decisions to guide implementation, review, and future maintenance.

### 1.2 Scope
- FastAPI REST backend (`app/`)
- Multi-agent assessment pipeline (`app/agents/`, `app/utils/pipeline.py`)
- Domain skills (`app/skills/`)
- Lifecycle hooks (`app/hooks/`)
- MCP server integrations (`app/mcp_servers/`)
- ML model and preprocessing (`app/models/`)
- Streamlit dashboard (`ui/`)
- SQLite/PostgreSQL persistence (`app/db/`)

### 1.3 Out of Scope
- Network infrastructure provisioning
- CI/CD pipeline configuration
- Third-party LangFuse/OpenTelemetry server setup

---

## 2. System Overview

### 2.1 Design Principles
| Principle | Application |
|-----------|-------------|
| **Agent Autonomy** | Each agent owns one domain; no cross-agent dependencies |
| **Hook Transparency** | Every hook logs what it changed and why |
| **Immutable Audit** | Audit records are write-once, cryptographically signed |
| **Fail-Safe Defaults** | Unknown inputs escalate to human review rather than auto-deny |
| **Explainability First** | Every prediction must include feature importance |
| **PII Minimization** | Raw PII never stored; hashed/masked equivalents only |
| **Schema-First** | Pydantic schemas validated before any business logic runs |

### 2.2 Key Design Decisions

| Decision | Choice | Rationale |
|----------|--------|-----------|
| Pipeline execution model | Sequential (not parallel) | Agents build on prior context; order matters |
| ML model type | Heuristic ensemble → GBM in prod | Fast to deploy; interpretable for governance |
| Database | SQLite (dev) / PostgreSQL (prod) | Zero-config dev, production-grade in prod |
| Explainability | SHAP-style contribution weights | Regulatory requirement; human-readable |
| Audit signing | HMAC-SHA256 | Tamper-evident; no external dependency |
| Framework | FastAPI | Async, typed, auto-OpenAPI, fast |

---

## 3. Module Design

### 3.1 Module Responsibility Matrix

| Module | File(s) | Responsibility | Key Exports |
|--------|---------|---------------|-------------|
| EntryPoint | `app/main.py` | App startup, router mounting, CORS, DB init | `app` (FastAPI instance) |
| Config | `app/config.py` | All env-vars, constants, thresholds | `settings` |
| API Routes | `app/api/routes.py` | HTTP handlers, DB persistence, response assembly | `router` |
| Schemas | `app/schemas/claim.py` | Pydantic input/output contracts | `ClaimSubmitRequest`, `ClaimResponse`, `PredictionResult` |
| Database | `app/db/database.py` | ORM models, engine, session factory, init | `get_db`, `init_db`, all Table classes |
| Pipeline | `app/utils/pipeline.py` | Orchestrates all agents + hooks in order | `ClaimAssessmentPipeline`, `get_pipeline` |
| BaseAgent | `app/agents/base_agent.py` | Abstract agent contract, logging, timing | `BaseAgent` |
| CustomerAgent | `app/agents/customer_agent.py` | Policy & customer lookup via MCP | `CustomerAgent` |
| KnowledgeAgent | `app/agents/knowledge_agent.py` | Regulatory rules and precedent factors | `KnowledgeAgent` |
| RiskAgent | `app/agents/risk_agent.py` | Risk scoring + fraud detection orchestration | `RiskAgent` |
| ComplianceAgent | `app/agents/compliance_agent.py` | Multi-framework compliance validation | `ComplianceAgent` |
| DecisionAgent | `app/agents/decision_agent.py` | ML prediction + business rule application | `DecisionAgent` |
| AuditAgent | `app/agents/audit_agent.py` | Hash-signed audit record creation | `AuditAgent` |
| RiskSkill | `app/skills/risk_analysis.py` | Multi-factor weighted risk scoring | `RiskAnalysisSkill` |
| FraudSkill | `app/skills/fraud_detection.py` | Anomaly & behavioral fraud detection | `FraudDetectionSkill` |
| ComplianceSkill | `app/skills/compliance_validation.py` | Regulatory rule engine | `ComplianceValidationSkill` |
| FinancialSkill | `app/skills/financial_assessment.py` | Reserves calculation, payout ratios | `FinancialAssessmentSkill` |
| InputHook | `app/hooks/input_validation_hook.py` | Schema + range + format validation | `InputValidationHook` |
| SecurityHook | `app/hooks/security_hook.py` | PII masking, injection prevention | `SecurityHook` |
| GovernanceHook | `app/hooks/governance_hook.py` | Bias detection, confidence gate | `GovernanceHook` |
| AuditHook | `app/hooks/audit_hook.py` | HMAC-signed log entry to DB | `AuditHook` |
| OutputHook | `app/hooks/output_validation_hook.py` | Hallucination/range/status checks | `OutputValidationHook` |
| AI Model | `app/models/ai_model.py` | Predict payout + feature importance | `InsuranceClaimModel`, `get_model` |
| Preprocessor | `app/models/preprocessor.py` | Feature engineering from raw claim | `preprocess_claim`, `get_feature_names` |
| Trainer | `app/models/trainer.py` | Model training / retraining script | `train_model` |
| PolicyMCP | `app/mcp_servers/policy_mcp_server.py` | Policy document reader | `PolicyMCPServer` |
| CustomerMCP | `app/mcp_servers/customer_mcp_server.py` | Customer info fetcher | `CustomerMCPServer` |
| RegulatoryMCP | `app/mcp_servers/regulatory_mcp_server.py` | Regulatory KB access | `RegulatoryMCPServer` |
| ReportMCP | `app/mcp_servers/report_mcp_server.py` | JSON/CSV report generation | `ReportMCPServer` |
| Plugins | `app/utils/plugins.py` | WebSearch, DB, CRM, DocProcessing | `WebSearchPlugin`, `DatabasePlugin`, `CRMPlugin`, `DocumentProcessingPlugin` |

---

## 4. API Specification

### 4.1 Base URL
```
Development: http://localhost:8000
Production:  https://api.insurance-ai.internal
```

### 4.2 Endpoints

#### `POST /api/v1/claims/submit`
Submit a claim for AI assessment.

**Request Body:**
```json
{
  "policy_id": "POL-2024-001",
  "claim_type": "auto_collision",
  "incident_date": "2024-01-15",
  "claim_amount_requested": 15000.00,
  "description": "Rear-end collision at traffic light...",
  "claimant_age": 35,
  "vehicle_age_years": 3,
  "previous_claims": 0,
  "location": "New York, NY",
  "damage_severity": "moderate",
  "police_report": true,
  "witnesses": 2,
  "medical_expenses": 500.00
}
```

**Validation Rules:**
| Field | Type | Required | Constraints |
|-------|------|----------|-------------|
| policy_id | string | Yes | 3-50 chars |
| claim_type | enum | Yes | See ClaimType enum |
| incident_date | date | Yes | Not future |
| claim_amount_requested | float | Yes | 0 < x ≤ 500000 |
| description | string | Yes | 10-2000 chars |
| claimant_age | int | Yes | 18-100 |
| vehicle_age_years | int | No | 0-50 |
| previous_claims | int | No | Default 0, 0-50 |
| location | string | Yes | 2-100 chars |
| damage_severity | enum | No | minor/moderate/severe/total_loss |
| police_report | bool | No | Default false |
| witnesses | int | No | Default 0, 0-10 |
| medical_expenses | float | No | Default 0.0, ≥ 0 |

**Response (200):**
```json
{
  "claim_id": "uuid-v4",
  "status": "partially_approved",
  "prediction": {
    "claim_id": "uuid-v4",
    "predicted_payout": 9625.00,
    "confidence_score": 0.794,
    "risk_score": 0.21,
    "fraud_probability": 0.05,
    "requires_human_review": false,
    "status": "partially_approved",
    "feature_importance": { "amount_requested_log": 0.387, ... },
    "compliance_status": "PASS",
    "agent_insights": { "CustomerAgent": "...", ... },
    "processing_time_ms": 2.32
  },
  "message": "Claim assessed successfully",
  "timestamp": "2026-06-19T07:26:52Z"
}
```

**Error Responses:**
| Code | Condition |
|------|-----------|
| 422 | Input validation failed |
| 500 | Security hook blocked (injection detected) |

---

#### `GET /api/v1/claims/{claim_id}`
Retrieve claim and prediction by ID.

#### `POST /api/v1/claims/{claim_id}/feedback`
Submit adjuster feedback.

**Request:**
```json
{
  "claim_id": "uuid",
  "adjuster_id": "ADJ-001",
  "actual_payout": 10000.00,
  "notes": "Vehicle inspection confirmed moderate damage",
  "override_reason": "Underestimated repair parts cost"
}
```

#### `GET /api/v1/predictions/{claim_id}/explain`
Returns SHAP feature importance.

#### `GET /api/v1/audit/logs?limit=50`
Returns paginated audit trail.

#### `GET /api/v1/metrics`
Returns system-level metrics.

#### `GET /api/v1/health`
Returns `{"status": "healthy"}`.

---

## 5. Data Schema Design

### 5.1 Claims Table
```sql
CREATE TABLE claims (
    id               TEXT PRIMARY KEY,      -- UUID v4
    policy_id        TEXT NOT NULL,         -- FK to policyholders
    claim_type       TEXT NOT NULL,         -- enum value
    incident_date    TEXT,                  -- ISO date string
    claim_amount_requested REAL,            -- USD float
    description_hash TEXT,                  -- SHA-256 of raw text
    claimant_age     INTEGER,
    vehicle_age_years INTEGER,
    previous_claims  INTEGER DEFAULT 0,
    location         TEXT,                  -- City, State format
    damage_severity  TEXT,
    police_report    BOOLEAN DEFAULT FALSE,
    witnesses        INTEGER DEFAULT 0,
    medical_expenses REAL DEFAULT 0.0,
    status           TEXT DEFAULT 'submitted',
    submitted_at     DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at       DATETIME DEFAULT CURRENT_TIMESTAMP
);
```

### 5.2 Predictions Table
```sql
CREATE TABLE predictions (
    id                   TEXT PRIMARY KEY,
    claim_id             TEXT NOT NULL,      -- FK to claims
    predicted_payout     REAL,
    confidence_score     REAL,               -- 0.0 - 1.0
    risk_score           REAL,               -- 0.0 - 1.0
    fraud_probability    REAL,               -- 0.0 - 1.0
    requires_human_review BOOLEAN DEFAULT FALSE,
    feature_importance   JSON,               -- {feature: weight}
    compliance_status    TEXT,               -- PASS/FAIL
    agent_insights       JSON,               -- {AgentName: text}
    model_version        TEXT,
    processing_time_ms   REAL,
    created_at           DATETIME DEFAULT CURRENT_TIMESTAMP
);
```

### 5.3 Feedback Table
```sql
CREATE TABLE feedback (
    id              TEXT PRIMARY KEY,
    claim_id        TEXT NOT NULL,
    adjuster_id     TEXT,
    actual_payout   REAL,
    notes           TEXT,
    override_reason TEXT,
    created_at      DATETIME DEFAULT CURRENT_TIMESTAMP
);
```

### 5.4 Audit Logs Table
```sql
CREATE TABLE audit_logs (
    id          TEXT PRIMARY KEY,
    claim_id    TEXT,                    -- Indexed
    action      TEXT NOT NULL,
    agent_name  TEXT,
    details     JSON,
    user_id     TEXT,
    ip_address  TEXT,
    log_hash    TEXT,                    -- HMAC-SHA256
    timestamp   DATETIME DEFAULT CURRENT_TIMESTAMP
    -- NO UPDATE allowed on this table
);
```

### 5.5 Context Object (In-Memory Pipeline State)

The pipeline passes a mutable `context: dict` through all agents and hooks:

```python
context = {
    # Input (from request)
    "claim_id": str,
    "policy_id": str,
    "claim_type": str,
    "incident_date": date,
    "claim_amount_requested": float,
    "claimant_age": int,
    "damage_severity": str,
    "police_report": bool,
    "witnesses": int,
    "medical_expenses": float,
    "location": str,
    "previous_claims": int,

    # CustomerAgent additions
    "policy_valid": bool,
    "coverage_amount": float,
    "customer_risk_tier": str,
    "years_insured": int,

    # KnowledgeAgent additions
    "regulatory_rules": dict,
    "precedent_factor": float,
    "max_eligible_payout": float,

    # RiskAgent additions
    "risk_score": float,
    "risk_factors": list,
    "fraud_probability": float,
    "fraud_signals": list,
    "requires_human_review": bool,

    # ComplianceAgent additions
    "compliance_violations": list,
    "compliance_warnings": list,
    "compliance_status": str,
    "compliance_score": int,
    "gdpr_notification_required": bool,

    # DecisionAgent additions
    "predicted_payout": float,
    "confidence_score": float,
    "feature_importance": dict,
    "claim_status": str,
    "financial_summary": dict,

    # AuditAgent additions
    "audit_record": dict,

    # Hook additions
    "output_validation_issues": list,
    "output_valid": bool,
    "governance_warnings": list,
    "bias_flags": list,
    "governance_score": int,
    "audit_trail": list,

    # Metadata
    "agent_insights": dict,
    "_agent_timings": dict,
    "processing_time_ms": float,
}
```

---

## 6. Agent Design Pattern

### 6.1 BaseAgent Interface
```python
class BaseAgent(ABC):
    name: str
    execution_log: list

    def run(context: dict) -> dict:
        # Wraps process() with timing and logging
        ...

    @abstractmethod
    def process(context: dict) -> dict:
        # Override in each agent subclass
        ...
```

### 6.2 Agent Contract
Each agent **must**:
1. Read only from `context` keys set by earlier agents
2. Write its own keys into `context` (never overwrite other agents' keys)
3. Set `context["agent_insights"][self.name]` with a human-readable summary
4. Return the enriched `context` dict

### 6.3 Agent Execution Order and Dependencies

```
Order  Agent              Reads From          Adds to Context
──────────────────────────────────────────────────────────────────
  1    CustomerAgent      policy_id           policy_valid,
                                              coverage_amount,
                                              customer_risk_tier

  2    KnowledgeAgent     claim_type,         regulatory_rules,
                          damage_severity,    precedent_factor,
                          coverage_amount     max_eligible_payout

  3    RiskAgent          previous_claims,    risk_score,
                          claim_type,         fraud_probability,
                          coverage_amount,    requires_human_review
                          location, age

  4    ComplianceAgent    claim_amount,       compliance_status,
                          coverage_amount,    compliance_score,
                          policy_valid        gdpr_notification_req

  5    DecisionAgent      ALL prior context   predicted_payout,
                                              confidence_score,
                                              feature_importance,
                                              claim_status

  6    AuditAgent         ALL context         audit_record
                                              (hash-signed summary)
```

---

## 7. Hook Lifecycle

### 7.1 Hook Execution Order

```
Request arrives
      ↓
[1] InputValidationHook    — blocks invalid requests before any processing
      ↓
[2] SecurityHook           — blocks/sanitizes malicious/PII content
      ↓
      [Agent Pipeline runs: agents 1-6]
      ↓
[3] OutputValidationHook   — corrects range/status issues, flags hallucinations
      ↓
[4] GovernanceHook         — bias check, escalation rules
      ↓
[5] AuditHook              — writes final signed log entry
      ↓
Response assembled
```

### 7.2 Hook Interface
All hooks implement:
```python
def run(self, data_or_context: dict) -> dict:
    # Returns enriched dict; never raises unless critical
    ...
```

InputValidationHook and SecurityHook run on raw request dict.
All other hooks run on the pipeline context dict.

---

## 8. ML Model Design

### 8.1 Feature Engineering Pipeline

```
Raw Input Field              Transformation              Feature Name
─────────────────────────────────────────────────────────────────────
claim_type                → int encoding / 6            claim_type_encoded
damage_severity           → {minor:0, moderate:1,...}/3 damage_severity_encoded
previous_claims           → min(x/10, 1.0)              previous_claims_norm
claim_amount_requested    → log1p(x) / 15               amount_requested_log
claimant_age              → x / 100                     claimant_age_norm
claimant_age (risk)       → 1.2 if <25 or >70, else 1.0 age_risk_factor
vehicle_age_years         → x / 50                      vehicle_age_norm
police_report             → 0.0 / 1.0                   has_police_report
witnesses                 → min(x/5, 1.0)               witness_count_norm
medical_expenses          → log1p(x) / 12               medical_expenses_log
location (state)          → risk lookup map              location_risk_factor
incident_date             → days_since / 365             days_since_incident_norm
incident_date weekday     → weekend=1, weekday=0         incident_on_weekend
```

### 8.2 Model Output
```python
predict(claim_data) → (predicted_payout: float, confidence_score: float)

get_feature_importance(claim_data) → {feature_name: importance_weight}
# importance_weight = abs(feature_val * weight) / sum(all abs contributions)
# Sums to 1.0 across all features
```

### 8.3 Business Rule Layer (Applied post-model)
```
1. Cap at max_eligible_payout (coverage * max_payout_pct from rules)
2. Subtract deductible
3. Multiply by precedent_factor based on damage severity
4. Clip to [0, MAX_PREDICTION_AMOUNT]
5. Determine status based on payout/request ratio and flags
```

### 8.4 Production Model (GradientBoostingRegressor)
```python
from sklearn.ensemble import GradientBoostingRegressor

model = GradientBoostingRegressor(
    n_estimators=100,
    max_depth=4,
    learning_rate=0.1,
    subsample=0.8,
    random_state=42
)
# Replace HeuristicModel when trained on ≥500 real claims
```

---

## 9. MCP Server Contracts

### 9.1 PolicyMCPServer
```python
get_policy(policy_id: str) → dict
    returns: {policy_id, type, coverage, deductible, terms, exclusions, active}

get_policy_terms(policy_id: str) → str
get_exclusions(policy_id: str) → list[str]
check_coverage_applies(policy_id: str, claim_type: str) → bool
```

### 9.2 CustomerMCPServer
```python
get_customer_profile(policy_id: str) → dict
    returns: {customer_id, name_hash, age, years_as_customer,
              payment_history, previous_claims, risk_segment, lifetime_value}

get_claim_history(policy_id: str) → dict
get_customer_value(policy_id: str) → float
```

### 9.3 RegulatoryMCPServer
```python
get_regulation(regulation_id: str) → dict
    returns: {title, requirement, applicable_to, action}

get_applicable_regulations(claim_type: str) → list[dict]
search_regulations(keyword: str) → list[dict]
```

### 9.4 ReportMCPServer
```python
generate_claim_report(claim_data: dict, prediction: dict) → str  # JSON string
generate_csv_report(claims: list[dict]) → str  # CSV string
```

---

## 10. Error Handling Strategy

### 10.1 Error Classification

| Category | Handling | HTTP Code | Pipeline Behavior |
|----------|---------|-----------|-------------------|
| Validation error | Return 422 with field errors | 422 | Pipeline not started |
| Security violation | Return 500, log incident | 500 | Pipeline not started |
| Agent failure | Log, continue with partial context | 200 | Downstream agents use partial data |
| Model failure | Return default with low confidence | 200 | Escalate to human review |
| DB write failure | Log, return response anyway | 200 | Audit log written to file as fallback |
| Unknown exception | Catch-all, return 500 | 500 | Full error logged |

### 10.2 Graceful Degradation
If an agent fails (exception), the pipeline:
1. Logs the error with full traceback
2. Sets `requires_human_review = True` in context
3. Continues executing remaining agents
4. Marks `confidence_score` as low (< 0.6) to trigger escalation

---

## 11. Security Design

### 11.1 Input Security
```
All string fields → SecurityHook.run():
  1. Check for SQL injection keywords (SELECT, DROP, UNION...)
  2. Check for XSS patterns (<script>, javascript:, onerror=...)
  3. Scan for PII patterns (SSN, credit card, email, phone, DOB)
  4. Redact any PII found before passing to agents
  5. Reject if injection patterns found (return error)
```

### 11.2 Audit Security
```
AuditHook signing formula:
  signing_key  = "insurance-audit-v1"
  payload_json = json.dumps(audit_entry, sort_keys=True)
  signature    = SHA256(f"{signing_key}:{payload_json}")

Verification:
  Recompute signature from stored entry → compare to log_hash field
  Any modification to any field changes the hash → tamper detected
```

### 11.3 Configuration Security
- All secrets loaded from environment variables
- No hardcoded credentials in source code
- `SECRET_KEY`, `ANTHROPIC_API_KEY`, `DATABASE_URL` accessed via `settings`

---

## 12. Performance Design

### 12.1 Pipeline Latency Budget

| Stage | Target | Actual (observed) |
|-------|--------|-------------------|
| InputValidationHook | < 1ms | ~0.1ms |
| SecurityHook | < 2ms | ~0.2ms |
| CustomerAgent | < 5ms | ~0.3ms |
| KnowledgeAgent | < 5ms | ~0.2ms |
| RiskAgent + Skills | < 10ms | ~0.5ms |
| ComplianceAgent | < 5ms | ~0.3ms |
| DecisionAgent + ML | < 20ms | ~0.8ms |
| AuditAgent | < 5ms | ~0.3ms |
| Post hooks | < 5ms | ~0.5ms |
| **Total** | **< 60ms** | **~2–5ms** |

### 12.2 Scalability Approach
- Pipeline is stateless per request → horizontal scaling ready
- DB sessions created per request, closed on completion
- Shared model singleton (`get_model()`) loaded once at startup
- Rate limiting at API gateway (100 req/min per client)

---

## 13. Configuration Reference

| Variable | Default | Description |
|----------|---------|-------------|
| `DATABASE_URL` | `sqlite:///./data/insurance.db` | DB connection string |
| `SECRET_KEY` | `insurance-ai-secret-key-...` | JWT signing key |
| `MODEL_PATH` | `app/models/saved/claim_model.pkl` | ML model file path |
| `ANTHROPIC_API_KEY` | `""` | Anthropic API key (optional) |
| `LOG_LEVEL` | `INFO` | Python logging level |
| `MAX_PREDICTION_AMOUNT` | `500000` | Hard cap on payout predictions |
| `HUMAN_REVIEW_THRESHOLD` | `50000` | Trigger human review above this |
| `RISK_SCORE_THRESHOLD` | `0.85` | Risk score escalation threshold |
| `MIN_CONFIDENCE_THRESHOLD` | `0.60` | Minimum acceptable confidence |
| `RATE_LIMIT_PER_MINUTE` | `100` | API rate limit per client |
| `LANGFUSE_PUBLIC_KEY` | `""` | LangFuse observability key |
| `DEBUG` | `true` | Enable debug mode |

---

*Document: Technical Design Document | Version 1.0.0 | Date: 2026-06-19*
