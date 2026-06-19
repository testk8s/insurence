# Insurance Claim Assessment Agentic AI

An end-to-end agentic AI system for predictive insurance claim payout assessment with full governance, compliance, and explainability.

## Features
- **Predictive ML** — Predicts claim payout amount with confidence scores
- **Multi-Agent Pipeline** — 6 specialized agents handle different assessment dimensions
- **Explainable AI** — SHAP-based feature importance for every prediction
- **Fraud Detection** — Real-time anomaly scoring on submitted claims
- **Compliance Engine** — Automated regulatory validation (GDPR, SOC2, IFRS17)
- **Audit Trails** — Immutable, cryptographically-hashed decision logs
- **Human-in-the-Loop** — Automatic escalation for high-value or high-risk claims
- **Real-time Dashboard** — Streamlit UI for adjusters and managers

## Quick Start

### Prerequisites
- Python 3.10+
- pip
- (Optional) Docker + Docker Compose

### Local Setup
```bash
# Clone and enter project
cd /home/labuser/Desktop/labtest/insurence

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Initialize database
python -c "from app.db.database import init_db; init_db()"

# Start backend API (port 8000)
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload &

# Start Streamlit UI (port 8501)
streamlit run ui/dashboard.py --server.port 8501 --server.address 0.0.0.0 &
```

### API Access
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **Dashboard**: http://localhost:8501

### Docker
```bash
docker-compose up --build
# API: http://localhost:8000
# UI:  http://localhost:8501
```

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/v1/claims/submit` | Submit a claim for assessment |
| GET | `/api/v1/claims/{id}` | Get claim details and prediction |
| POST | `/api/v1/claims/{id}/feedback` | Submit adjuster feedback |
| GET | `/api/v1/predictions/{id}/explain` | Get SHAP explanation |
| GET | `/api/v1/audit/logs` | Retrieve audit logs |
| GET | `/api/v1/health` | Health check |

## Sample Claim Submission
```bash
curl -X POST http://localhost:8000/api/v1/claims/submit \
  -H "Content-Type: application/json" \
  -d '{
    "policy_id": "POL-2024-001",
    "claim_type": "auto_collision",
    "incident_date": "2024-01-15",
    "claim_amount_requested": 15000.00,
    "description": "Rear-end collision at traffic light",
    "claimant_age": 35,
    "vehicle_age_years": 3,
    "previous_claims": 0,
    "location": "New York, NY"
  }'
```

## Evaluation Metrics
- Model Accuracy, Precision, Recall, F1 tracked in `/api/v1/metrics`
- Response time SLA: < 500ms for standard claims
- Compliance score target: > 95%
- Hallucination rate monitored via output validation hook

## Load Testing
```bash
# Install JMeter or use locust
pip install locust
locust -f tests/load_test.py --host=http://localhost:8000
```

## Observability
- OpenTelemetry traces exported to Jaeger (port 16686)
- Metrics dashboard in Streamlit UI
- LangFuse integration for LLM call tracing (set LANGFUSE_KEY env var)
