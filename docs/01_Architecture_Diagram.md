# Architecture Diagram
## Insurance Claim Assessment Agentic AI System

---

| Field | Value |
|-------|-------|
| **Document** | System Architecture Diagram |
| **Version** | 1.0.0 |
| **Date** | 2026-06-19 |
| **Classification** | INTERNAL |

---

## 1. High-Level System Architecture

```
╔══════════════════════════════════════════════════════════════════════════════════╗
║                    INSURANCE CLAIM ASSESSMENT AGENTIC AI                        ║
║                          High-Level Architecture                                ║
╠══════════════════════════════════════════════════════════════════════════════════╣
║                                                                                  ║
║   ┌─────────────────────────────────────────────────────────────────────────┐   ║
║   │                        PRESENTATION LAYER                               │   ║
║   │                                                                         │   ║
║   │   ┌──────────────────────┐      ┌────────────────────────┐             │   ║
║   │   │   Streamlit Dashboard │      │   REST API Consumers    │             │   ║
║   │   │   Port :8501          │      │   (cURL / SDK / CRM)    │             │   ║
║   │   │   ─────────────────── │      │   ──────────────────── │             │   ║
║   │   │  • Submit Claim Form  │      │  • Programmatic access │             │   ║
║   │   │  • Prediction Results │      │  • Swagger UI :8000    │             │   ║
║   │   │  • Metrics Dashboard  │      │  • ReDoc :8000/redoc   │             │   ║
║   │   │  • Audit Logs View    │      │                        │             │   ║
║   │   │  • Governance Reports │      │                        │             │   ║
║   │   └──────────┬───────────┘      └───────────┬────────────┘             │   ║
║   └──────────────┼───────────────────────────────┼──────────────────────────┘   ║
║                  │  HTTP/REST                     │  HTTP/REST                   ║
║   ┌──────────────▼───────────────────────────────▼──────────────────────────┐   ║
║   │                          API GATEWAY LAYER                              │   ║
║   │                     FastAPI  —  Port :8000                              │   ║
║   │                                                                         │   ║
║   │   ┌────────────┐  ┌────────────┐  ┌───────────┐  ┌─────────────────┐  │   ║
║   │   │POST /claims│  │GET /claims │  │POST /feed │  │GET /predictions │  │   ║
║   │   │   /submit  │  │  /{id}     │  │  back/{id}│  │  /{id}/explain  │  │   ║
║   │   └─────┬──────┘  └────────────┘  └───────────┘  └─────────────────┘  │   ║
║   │         │                                                                │   ║
║   │   ┌─────▼──────────────────────────────────────────────────────────┐   │   ║
║   │   │  CORS Middleware  │  Rate Limiting  │  JWT Auth  │  Logging    │   │   ║
║   │   └─────┬──────────────────────────────────────────────────────────┘   │   ║
║   └─────────┼───────────────────────────────────────────────────────────────┘   ║
║             │                                                                    ║
║   ┌─────────▼───────────────────────────────────────────────────────────────┐   ║
║   │                     AGENTIC PIPELINE LAYER                              │   ║
║   │                  ClaimAssessmentPipeline (Orchestrator)                 │   ║
║   │                                                                         │   ║
║   │  ┌──────────────────────────────────────────────────────────────────┐  │   ║
║   │  │                     PRE-PROCESSING HOOKS                         │  │   ║
║   │  │  ┌──────────────────────┐   ┌──────────────────────────────────┐ │  │   ║
║   │  │  │ InputValidationHook  │   │       SecurityHook               │ │  │   ║
║   │  │  │ ─────────────────    │   │  ──────────────────────────────  │ │  │   ║
║   │  │  │ • Schema validation  │   │  • PII detection & masking       │ │  │   ║
║   │  │  │ • Type checking      │   │  • SQL injection prevention      │ │  │   ║
║   │  │  │ • Range validation   │   │  • XSS pattern blocking          │ │  │   ║
║   │  │  │ • Required fields    │   │  • Credential scrubbing          │ │  │   ║
║   │  │  └──────────────────────┘   └──────────────────────────────────┘ │  │   ║
║   │  └──────────────────────────────────────────────────────────────────┘  │   ║
║   │                              │                                          │   ║
║   │  ┌───────────────────────────▼──────────────────────────────────────┐  │   ║
║   │  │                      AGENT PIPELINE                              │  │   ║
║   │  │                                                                   │  │   ║
║   │  │  ┌──────────────┐   ┌──────────────┐   ┌──────────────────────┐ │  │   ║
║   │  │  │CustomerAgent │──▶│KnowledgeAgent│──▶│     RiskAgent        │ │  │   ║
║   │  │  │──────────────│   │──────────────│   │──────────────────────│ │  │   ║
║   │  │  │• Policy check│   │• Reg. rules  │   │• RiskAnalysisSkill   │ │  │   ║
║   │  │  │• Coverage amt│   │• Precedents  │   │• FraudDetectionSkill │ │  │   ║
║   │  │  │• Risk tier   │   │• Max payout  │   │• Risk score 0-1      │ │  │   ║
║   │  │  │• MCP:Policy  │   │• Deductible  │   │• Fraud prob 0-1      │ │  │   ║
║   │  │  │• MCP:Customer│   │• MCP:Reg     │   │• Human review flag   │ │  │   ║
║   │  │  └──────────────┘   └──────────────┘   └──────────────────────┘ │  │   ║
║   │  │          │                  │                      │              │  │   ║
║   │  │          └──────────────────┼──────────────────────┘              │  │   ║
║   │  │                             ▼                                      │  │   ║
║   │  │  ┌──────────────────────────────────────────────────────────────┐ │  │   ║
║   │  │  │              ComplianceAgent                                  │ │  │   ║
║   │  │  │  • GDPR Art.22  • IFRS17  • SOC2  • State Regulations       │ │  │   ║
║   │  │  │  • ComplianceValidationSkill    • Compliance score 0-100     │ │  │   ║
║   │  │  └──────────────────────────────────────────────────────────────┘ │  │   ║
║   │  │                             │                                      │  │   ║
║   │  │                             ▼                                      │  │   ║
║   │  │  ┌──────────────────────────────────────────────────────────────┐ │  │   ║
║   │  │  │               DecisionAgent                                   │ │  │   ║
║   │  │  │  • HeuristicModel prediction     • FinancialAssessmentSkill  │ │  │   ║
║   │  │  │  • Business rule application     • Feature importance (SHAP) │ │  │   ║
║   │  │  │  • Deductible & precedent        • Final payout calculation  │ │  │   ║
║   │  │  └──────────────────────────────────────────────────────────────┘ │  │   ║
║   │  │                             │                                      │  │   ║
║   │  │                             ▼                                      │  │   ║
║   │  │  ┌──────────────────────────────────────────────────────────────┐ │  │   ║
║   │  │  │                AuditAgent                                     │ │  │   ║
║   │  │  │  • SHA-256 hash of full decision  • Immutable audit record   │ │  │   ║
║   │  │  │  • All 6 agent steps captured     • Timestamp + claim ID     │ │  │   ║
║   │  │  └──────────────────────────────────────────────────────────────┘ │  │   ║
║   │  └───────────────────────────────────────────────────────────────────┘  │   ║
║   │                              │                                          │   ║
║   │  ┌───────────────────────────▼──────────────────────────────────────┐  │   ║
║   │  │                    POST-PROCESSING HOOKS                         │  │   ║
║   │  │  ┌──────────────────┐  ┌──────────────────┐  ┌───────────────┐  │  │   ║
║   │  │  │OutputValidation  │  │ GovernanceHook   │  │  AuditHook   │  │  │   ║
║   │  │  │Hook              │  │                  │  │              │  │  │   ║
║   │  │  │• Range check     │  │• Bias detection  │  │• HMAC sign   │  │  │   ║
║   │  │  │• Hallucination   │  │• Fairness check  │  │• Append log  │  │  │   ║
║   │  │  │  detection       │  │• Confidence gate │  │• DB persist  │  │  │   ║
║   │  │  │• Status validate │  │• $50K escalate   │  │              │  │  │   ║
║   │  │  └──────────────────┘  └──────────────────┘  └───────────────┘  │  │   ║
║   │  └──────────────────────────────────────────────────────────────────┘  │   ║
║   └─────────────────────────────────────────────────────────────────────────┘   ║
║             │                              │                                    ║
║   ┌─────────▼──────────────────┐  ┌───────▼─────────────────────────────────┐  ║
║   │     DATA LAYER             │  │        INTEGRATION LAYER                 │  ║
║   │                            │  │                                          │  ║
║   │  SQLite (dev)              │  │  MCP Servers:                            │  ║
║   │  PostgreSQL (prod)         │  │  ┌──────────────┐ ┌──────────────────┐  │  ║
║   │  ────────────────          │  │  │ PolicyMCP     │ │ CustomerMCP      │  │  ║
║   │  • claims                  │  │  │ Policy docs   │ │ CRM data         │  │  ║
║   │  • predictions             │  │  └──────────────┘ └──────────────────┘  │  ║
║   │  • policyholders           │  │  ┌──────────────┐ ┌──────────────────┐  │  ║
║   │  • feedback                │  │  │ RegulatoryMCP │ │ ReportMCP        │  │  ║
║   │  • audit_logs              │  │  │ Rule KB       │ │ CSV/JSON reports │  │  ║
║   │  • model_metadata          │  │  └──────────────┘ └──────────────────┘  │  ║
║   │                            │  │                                          │  ║
║   │  ML Artifacts:             │  │  Plugins:                                │  ║
║   │  • claim_model.pkl         │  │  WebSearch │ Database │ CRM │ DocProc    │  ║
║   └────────────────────────────┘  └──────────────────────────────────────────┘  ║
╚══════════════════════════════════════════════════════════════════════════════════╝
```

---

## 2. Request Flow Sequence Diagram

```
 Claimant/System          FastAPI            Pipeline           Agents             DB
      │                      │                  │                  │                │
      │  POST /claims/submit  │                  │                  │                │
      │──────────────────────▶│                  │                  │                │
      │                       │                  │                  │                │
      │                       │ InputValidation  │                  │                │
      │                       │─────────────────▶│                  │                │
      │                       │  ✓ / 422 Error   │                  │                │
      │                       │◀─────────────────│                  │                │
      │                       │                  │                  │                │
      │                       │ SecurityHook     │                  │                │
      │                       │─────────────────▶│                  │                │
      │                       │  PII masked      │                  │                │
      │                       │◀─────────────────│                  │                │
      │                       │                  │                  │                │
      │                       │                  │ CustomerAgent    │                │
      │                       │                  │─────────────────▶│                │
      │                       │                  │  Policy verified │                │
      │                       │                  │◀─────────────────│                │
      │                       │                  │                  │                │
      │                       │                  │ KnowledgeAgent   │                │
      │                       │                  │─────────────────▶│                │
      │                       │                  │  Rules fetched   │                │
      │                       │                  │◀─────────────────│                │
      │                       │                  │                  │                │
      │                       │                  │ RiskAgent        │                │
      │                       │                  │─────────────────▶│                │
      │                       │                  │  Risk + Fraud    │                │
      │                       │                  │◀─────────────────│                │
      │                       │                  │                  │                │
      │                       │                  │ ComplianceAgent  │                │
      │                       │                  │─────────────────▶│                │
      │                       │                  │  Compliance PASS │                │
      │                       │                  │◀─────────────────│                │
      │                       │                  │                  │                │
      │                       │                  │ DecisionAgent    │                │
      │                       │                  │─────────────────▶│                │
      │                       │                  │  Payout pred.    │                │
      │                       │                  │◀─────────────────│                │
      │                       │                  │                  │                │
      │                       │                  │ AuditAgent       │                │
      │                       │                  │─────────────────▶│                │
      │                       │                  │  Hash + log      │                │
      │                       │                  │◀─────────────────│                │
      │                       │                  │                  │                │
      │                       │                  │ OutputValidation │                │
      │                       │                  │─► GovernanceHook │                │
      │                       │                  │─► AuditHook      │                │
      │                       │                  │                  │                │
      │                       │ Persist to DB    │                  │                │
      │                       │──────────────────────────────────────────────────────▶│
      │                       │  claim + prediction + audit log                       │
      │                       │◀──────────────────────────────────────────────────────│
      │                       │                  │                  │                │
      │  ClaimResponse JSON   │                  │                  │                │
      │◀──────────────────────│                  │                  │                │
      │                       │                  │                  │                │
  ~2-5ms total round-trip
```

---

## 3. Component Architecture Diagram

```
┌─────────────────────────────────────────────────────────┐
│                    app/ (Python Package)                  │
│                                                          │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌────────┐  │
│  │  main.py │  │config.py │  │ api/     │  │ db/    │  │
│  │  FastAPI │  │Settings  │  │ routes   │  │models  │  │
│  │  startup │  │env vars  │  │ handlers │  │ORM     │  │
│  └────┬─────┘  └──────────┘  └────┬─────┘  └───┬────┘  │
│       │                            │             │       │
│  ┌────▼─────────────────────────── │ ─────────── │ ───┐  │
│  │              utils/             │             │    │  │
│  │  ┌───────────────────────┐      │       SQLite/    │  │
│  │  │  pipeline.py          │◀─────┘       PostgreSQL│  │
│  │  │  ClaimAssessmentPipe  │                        │  │
│  │  └───────────────────────┘                        │  │
│  └────────────────────────────────────────────────────┘  │
│                         │                                 │
│  ┌──────────────────────▼──────────────────────────────┐  │
│  │                   agents/                            │  │
│  │  CustomerAgent  KnowledgeAgent  RiskAgent           │  │
│  │  ComplianceAgent  DecisionAgent  AuditAgent         │  │
│  │  (all extend BaseAgent)                             │  │
│  └──────────────────────┬──────────────────────────────┘  │
│                         │                                 │
│  ┌──────────────────────▼──────────────────────────────┐  │
│  │  skills/                     models/                 │  │
│  │  RiskAnalysis               InsuranceClaimModel     │  │
│  │  ComplianceValidation       HeuristicModel          │  │
│  │  FraudDetection             preprocessor.py         │  │
│  │  FinancialAssessment        trainer.py              │  │
│  └──────────────────────┬──────────────────────────────┘  │
│                         │                                 │
│  ┌──────────────────────▼──────────────────────────────┐  │
│  │  hooks/                      mcp_servers/            │  │
│  │  InputValidationHook         PolicyMCPServer        │  │
│  │  SecurityHook                CustomerMCPServer      │  │
│  │  GovernanceHook              RegulatoryMCPServer    │  │
│  │  AuditHook                   ReportMCPServer        │  │
│  │  OutputValidationHook                               │  │
│  └─────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────┘
```

---

## 4. Data Flow Diagram (DFD Level 1)

```
  ┌──────────────┐     Raw Claim JSON      ┌────────────────────────┐
  │   External   │────────────────────────▶│  1. Input Validation   │
  │   Claimant   │                         │     & Security Hook    │
  └──────────────┘                         └───────────┬────────────┘
                                                       │ Sanitized Context
                                           ┌───────────▼────────────┐
                                           │  2. Customer Enrichment │
                                           │   (PolicyMCP +          │
                                           │    CustomerMCP)         │
                                           └───────────┬────────────┘
                                                       │ + Policy data
                                           ┌───────────▼────────────┐
                                           │  3. Knowledge Retrieval │
                                           │   (RegulatoryMCP)       │
                                           └───────────┬────────────┘
                                                       │ + Rules
                                           ┌───────────▼────────────┐
                                           │  4. Risk & Fraud Scoring│
                                           │   (ML features)         │
                                           └───────────┬────────────┘
                                                       │ + Scores
                                           ┌───────────▼────────────┐
                                           │  5. Compliance Check    │
                                           │   (Regulatory engine)   │
                                           └───────────┬────────────┘
                                                       │ + Status
                                           ┌───────────▼────────────┐
                                           │  6. ML Prediction       │
                                           │   + Feature Importance  │
                                           └───────────┬────────────┘
                                                       │ + Payout
                                           ┌───────────▼────────────┐
                                           │  7. Output Validation   │
                                           │   + Governance + Audit  │
                                           └───────────┬────────────┘
                                                       │
                              ┌────────────────────────┼──────────────────┐
                              │                         │                  │
                    ┌─────────▼──────┐   ┌─────────────▼──────┐  ┌──────▼──────┐
                    │   SQLite DB    │   │  API Response JSON  │  │ Audit Log   │
                    │  (6 tables)    │   │  to Claimant/UI     │  │ (signed)    │
                    └────────────────┘   └────────────────────┘  └─────────────┘
```

---

## 5. Deployment Architecture

```
  LOCAL DEVELOPMENT                        PRODUCTION (Docker)
  ─────────────────                        ────────────────────

  ┌───────────────────┐                   ┌──────────────────────────┐
  │  Terminal 1       │                   │      Docker Network       │
  │                   │                   │                           │
  │  uvicorn          │                   │  ┌──────────────────────┐ │
  │  app.main:app     │                   │  │  api container       │ │
  │  :8000            │                   │  │  python:3.11-slim    │ │
  └───────────────────┘                   │  │  :8000 → :8000       │ │
                                          │  │  healthcheck: /health│ │
  ┌───────────────────┐                   │  └──────────┬───────────┘ │
  │  Terminal 2       │                   │             │              │
  │                   │                   │  ┌──────────▼───────────┐ │
  │  streamlit run    │                   │  │  ui container        │ │
  │  ui/dashboard.py  │                   │  │  python:3.11-slim    │ │
  │  :8501            │                   │  │  :8501 → :8501       │ │
  └───────────────────┘                   │  │  depends_on: api     │ │
                                          │  └──────────────────────┘ │
  ┌───────────────────┐                   │                           │
  │  SQLite file      │                   │  ┌──────────────────────┐ │
  │  data/insurance.db│                   │  │  volume: ./data      │ │
  └───────────────────┘                   │  │  (persistent SQLite) │ │
                                          │  └──────────────────────┘ │
                                          └──────────────────────────┘
```

---

## 6. Technology Stack

```
LAYER               TECHNOLOGY          PURPOSE
─────────────────────────────────────────────────────────────────
Presentation        Streamlit 1.58      Interactive Web Dashboard
API                 FastAPI 0.115       REST API + OpenAPI docs
Validation          Pydantic v2         Request / Response schemas
ORM                 SQLAlchemy 2.0      Database abstraction
Database (dev)      SQLite 3            Embedded relational DB
Database (prod)     PostgreSQL          Production-grade RDBMS
ML Framework        scikit-learn 1.5    Model training & inference
Feature Eng.        NumPy + Pandas      Data preprocessing
Explainability      SHAP (design)       Feature importance
Serialization       pickle              Model artifact storage
Container           Docker + Compose    Deployment isolation
Language            Python 3.11         Core runtime
HTTP Client         httpx / requests    Internal service calls
Async Server        uvicorn             ASGI server for FastAPI
Security Hashing    hashlib (SHA-256)   Audit log signing
```

---

## 7. Network and Port Map

| Service | Internal Port | External Port | Protocol | Auth |
|---------|--------------|--------------|----------|------|
| FastAPI Backend | 8000 | 8000 | HTTP/HTTPS | JWT (prod) |
| Streamlit UI | 8501 | 8501 | HTTP/HTTPS | Session |
| SQLite DB | N/A | File I/O | SQLAlchemy | File permissions |
| PostgreSQL (prod) | 5432 | Internal only | TCP | Password + SSL |

---

*Document: Architecture Diagram | Version 1.0.0 | Date: 2026-06-19*
