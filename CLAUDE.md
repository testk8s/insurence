# Insurance Claim Assessment Agentic AI

## Project Overview
AI-driven insurance claim assessment system that predicts payout amounts using a multi-agent architecture. The system ingests claim data, applies ML models for prediction, provides explainable AI outputs, and enforces compliance/governance through a pipeline of specialized agents and hooks.

## Architecture
```
Claim Submission → Input Validation Hook → Security Hook
  → Customer Agent → Knowledge Agent → Risk Agent
  → Compliance Agent → Fraud Detection Skill
  → Decision Agent → AI Model Prediction
  → Output Validation Hook → Governance Hook → Audit Hook
  → Response with Prediction + Explanation
```

## Key Commands
```bash
# Install dependencies
pip install -r requirements.txt

# Run FastAPI backend
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload

# Run Streamlit UI
streamlit run ui/dashboard.py --server.port 8501

# Run tests
pytest tests/ -v

# Build Docker
docker-compose up --build
```

## Project Structure
```
insurence/
├── app/
│   ├── main.py              # FastAPI entrypoint
│   ├── api/                 # API route handlers
│   ├── agents/              # Specialized AI agents
│   ├── skills/              # Domain-specific skill modules
│   ├── hooks/               # Lifecycle hooks (validation, security, audit)
│   ├── models/              # ML model code
│   ├── schemas/             # Pydantic data schemas
│   ├── db/                  # Database models and connections
│   ├── mcp_servers/         # MCP server integrations
│   └── utils/               # Shared utilities
├── ui/                      # Streamlit dashboard
├── tests/                   # Test suite
├── deployment/              # Docker and deployment configs
├── observability/           # Monitoring and tracing
└── data/                    # Sample/seed data
```

## Agent Roles
- **CustomerAgent**: Validates policyholder identity, fetches policy details
- **KnowledgeAgent**: Retrieves regulatory rules, policy terms, precedents
- **ComplianceAgent**: Validates claim against regulatory frameworks (GDPR, SOC2)
- **RiskAgent**: Scores claim risk using ML models and historical patterns
- **DecisionAgent**: Synthesizes agent outputs into final payout recommendation
- **AuditAgent**: Logs all decisions with immutable audit trails

## Governance
- All PII is detected and masked before logging
- Predictions above $50,000 require human-in-the-loop review flag
- All model decisions are explainable via SHAP values
- Fairness metrics monitored continuously (demographic parity, equalized odds)
- Immutable audit logs stored with cryptographic hashing

## Environment Variables
```
DATABASE_URL=sqlite:///./insurance.db
SECRET_KEY=your-secret-key-here
MODEL_PATH=app/models/saved/claim_model.pkl
ANTHROPIC_API_KEY=your-anthropic-key
LOG_LEVEL=INFO
MAX_PREDICTION_AMOUNT=500000
HUMAN_REVIEW_THRESHOLD=50000
```

## Claude Code Skills
- `/risk-analysis` — Run risk scoring on a claim
- `/compliance-check` — Validate claim regulatory compliance
- `/fraud-detection` — Detect fraud signals in claim
- `/financial-assessment` — Full financial impact assessment
