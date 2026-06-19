# Deployment Guide
## Insurance Claim Assessment Agentic AI System

---

| Field | Value |
|-------|-------|
| **Document** | Deployment Guide |
| **Version** | 1.0.0 |
| **Date** | 2026-06-19 |
| **Environments** | Local Development, Docker, Production |
| **Classification** | INTERNAL |

---

## Table of Contents
1. Prerequisites
2. Local Deployment (Direct Python)
3. Docker Deployment
4. Environment Configuration
5. Database Initialization
6. Service Verification
7. Troubleshooting
8. Production Hardening
9. Monitoring Setup
10. Rollback Procedure

---

## 1. Prerequisites

### 1.1 System Requirements

| Requirement | Minimum | Recommended |
|-------------|---------|-------------|
| OS | Ubuntu 20.04 / macOS 12 / Windows WSL2 | Ubuntu 22.04 LTS |
| Python | 3.10 | 3.11 |
| RAM | 2 GB | 4 GB |
| Disk | 1 GB | 5 GB |
| CPU | 2 cores | 4 cores |
| Docker | 24.x (optional) | 25.x |
| Docker Compose | 2.20 (optional) | 2.24 |

### 1.2 Software Dependencies

```bash
# Check Python version
python3 --version    # Must be 3.10+

# Check pip
pip --version

# Check Docker (optional)
docker --version
docker compose version
```

### 1.3 Project Directory

```
/home/labuser/Desktop/labtest/insurence/
├── app/               # Backend source
├── ui/                # Streamlit dashboard
├── deployment/        # Docker files
├── docs/              # Documentation
├── reports/           # Generated reports
├── data/              # SQLite database
├── tests/             # Test suite
└── requirements.txt   # Python dependencies
```

---

## 2. Local Deployment (Direct Python)

### Step 1 — Clone / Navigate to project

```bash
cd /home/labuser/Desktop/labtest/insurence
```

### Step 2 — Create and activate virtual environment

```bash
python3 -m venv venv
source venv/bin/activate          # Linux / macOS
# venv\Scripts\activate           # Windows
```

### Step 3 — Install dependencies

```bash
pip install -r requirements.txt
```

Expected output:
```
Successfully installed fastapi-0.115.x uvicorn-0.30.x sqlalchemy-2.0.x
pydantic-2.9.x streamlit-1.39.x scikit-learn-1.5.x ...
```

### Step 4 — Initialize the database

```bash
python -c "from app.db.database import init_db; init_db(); print('DB OK')"
# Output: DB OK
# Creates: data/insurance.db with 6 tables
```

### Step 5 — Start the FastAPI backend

```bash
# Development (with auto-reload)
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload

# Background / Production-like
nohup uvicorn app.main:app --host 0.0.0.0 --port 8000 > /tmp/api.log 2>&1 &
echo "API PID: $!"
```

Verify:
```bash
curl http://localhost:8000/api/v1/health
# {"status":"healthy","service":"Insurance Claim Assessment AI","version":"1.0.0"}
```

### Step 6 — Start the Streamlit UI

```bash
# Interactive (opens browser)
streamlit run ui/dashboard.py --server.port 8501

# Headless (server / no browser)
nohup streamlit run ui/dashboard.py \
  --server.port 8501 \
  --server.address 0.0.0.0 \
  --server.headless true > /tmp/ui.log 2>&1 &
echo "UI PID: $!"
```

Verify:
```bash
curl -s -o /dev/null -w "%{http_code}" http://localhost:8501
# 200
```

### Step 7 — Access the application

| Service | URL |
|---------|-----|
| **Streamlit Dashboard** | **http://localhost:8501** |
| **FastAPI Backend** | **http://localhost:8000** |
| **Swagger API Docs** | **http://localhost:8000/docs** |
| **ReDoc API Docs** | **http://localhost:8000/redoc** |
| **Health Check** | **http://localhost:8000/api/v1/health** |

### Step 8 — Submit a test claim

```bash
curl -X POST http://localhost:8000/api/v1/claims/submit \
  -H "Content-Type: application/json" \
  -d '{
    "policy_id": "POL-2024-001",
    "claim_type": "auto_collision",
    "incident_date": "2024-01-15",
    "claim_amount_requested": 15000.00,
    "description": "Rear-end collision at traffic light on Main Street.",
    "claimant_age": 35,
    "vehicle_age_years": 3,
    "previous_claims": 0,
    "location": "New York, NY",
    "damage_severity": "moderate",
    "police_report": true,
    "witnesses": 2,
    "medical_expenses": 500.0
  }'
```

Expected response: JSON with `claim_id`, `predicted_payout`, `confidence_score`.

---

## 3. Docker Deployment

### Step 1 — Build and start all services

```bash
cd /home/labuser/Desktop/labtest/insurence

# Build and start both api + ui containers
docker compose -f deployment/docker-compose.yml up --build

# Run in background
docker compose -f deployment/docker-compose.yml up --build -d
```

### Step 2 — Check service status

```bash
docker compose -f deployment/docker-compose.yml ps
# NAME         STATUS    PORTS
# api          running   0.0.0.0:8000->8000/tcp
# ui           running   0.0.0.0:8501->8501/tcp
```

### Step 3 — View logs

```bash
# All services
docker compose -f deployment/docker-compose.yml logs -f

# API only
docker compose -f deployment/docker-compose.yml logs -f api

# UI only
docker compose -f deployment/docker-compose.yml logs -f ui
```

### Step 4 — Stop services

```bash
docker compose -f deployment/docker-compose.yml down

# Also remove volumes (clears database)
docker compose -f deployment/docker-compose.yml down -v
```

### Docker Architecture

```
docker-compose.yml defines:

  Service: api
    Image:   Built from deployment/Dockerfile.api
    Port:    8000:8000
    Volume:  ./data:/app/data  (persists SQLite DB)
    Health:  GET /api/v1/health every 30s

  Service: ui
    Image:   Built from deployment/Dockerfile.ui
    Port:    8501:8501
    Depends: api (healthy)
```

### Dockerfile Summary

**deployment/Dockerfile.api**
```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app/ ./app/
COPY data/ ./data/
RUN mkdir -p app/models/saved data
EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

**deployment/Dockerfile.ui**
```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY ui/ ./ui/
EXPOSE 8501
CMD ["streamlit", "run", "ui/dashboard.py",
     "--server.port=8501", "--server.address=0.0.0.0",
     "--server.headless=true"]
```

---

## 4. Environment Configuration

### 4.1 Environment Variables

Create a `.env` file in the project root (never commit this file):

```bash
# .env — copy and fill in for your environment
DATABASE_URL=sqlite:///./data/insurance.db
SECRET_KEY=your-strong-secret-key-here-change-in-production
MODEL_PATH=app/models/saved/claim_model.pkl
ANTHROPIC_API_KEY=sk-ant-...          # Optional
LOG_LEVEL=INFO
DEBUG=false                            # Set to true for development
MAX_PREDICTION_AMOUNT=500000
HUMAN_REVIEW_THRESHOLD=50000
RISK_SCORE_THRESHOLD=0.85
MIN_CONFIDENCE_THRESHOLD=0.60
RATE_LIMIT_PER_MINUTE=100
LANGFUSE_PUBLIC_KEY=pk-...            # Optional: LangFuse observability
LANGFUSE_SECRET_KEY=sk-...            # Optional: LangFuse observability
```

Load in shell:
```bash
set -a && source .env && set +a
```

### 4.2 Environment-Specific Configurations

| Setting | Development | Staging | Production |
|---------|------------|---------|-----------|
| `DATABASE_URL` | SQLite file | PostgreSQL staging | PostgreSQL prod |
| `DEBUG` | `true` | `false` | `false` |
| `LOG_LEVEL` | `DEBUG` | `INFO` | `WARNING` |
| `SECRET_KEY` | Default (insecure) | Strong random key | Vault-managed key |
| JWT Auth | Optional | Enabled | Required |
| HTTPS | HTTP ok | HTTPS | HTTPS enforced |
| Rate Limit | 1000/min | 200/min | 100/min |

### 4.3 PostgreSQL for Production

```bash
# Install PostgreSQL driver
pip install psycopg2-binary

# Set DATABASE_URL to PostgreSQL
export DATABASE_URL="postgresql://user:password@localhost:5432/insurance_db"

# Initialize schema
python -c "from app.db.database import init_db; init_db()"
```

---

## 5. Database Initialization

### 5.1 First-time initialization

```bash
python -c "from app.db.database import init_db; init_db()"
```

This creates 6 tables:
- `policyholders`
- `claims`
- `predictions`
- `feedback`
- `audit_logs`
- `model_metadata`

### 5.2 Database file location

```bash
# Check database exists and has tables
ls -lh data/insurance.db
# -rw-rw-r-- 1 labuser labuser 28K Jun 19 07:26 data/insurance.db

# Check tables
python -c "
import sqlite3
conn = sqlite3.connect('data/insurance.db')
cursor = conn.cursor()
cursor.execute(\"SELECT name FROM sqlite_master WHERE type='table'\")
print([r[0] for r in cursor.fetchall()])
"
# ['policyholders', 'claims', 'predictions', 'feedback', 'audit_logs', 'model_metadata']
```

### 5.3 Reset database (dev only)

```bash
rm data/insurance.db
python -c "from app.db.database import init_db; init_db()"
```

---

## 6. Service Verification Checklist

Run this checklist after each deployment:

```bash
echo "=== SERVICE VERIFICATION CHECKLIST ==="

echo "1. API Health Check..."
STATUS=$(curl -s http://localhost:8000/api/v1/health | python3 -c "import sys,json; d=json.load(sys.stdin); print(d['status'])")
echo "   API Status: $STATUS"

echo "2. UI Health Check..."
HTTP=$(curl -s -o /dev/null -w "%{http_code}" http://localhost:8501)
echo "   UI HTTP: $HTTP"

echo "3. Database Check..."
python3 -c "
from app.db.database import engine
from sqlalchemy import text
with engine.connect() as conn:
    result = conn.execute(text(\"SELECT COUNT(*) FROM claims\"))
    print(f'   Claims in DB: {result.fetchone()[0]}')
"

echo "4. Model Check..."
python3 -c "
from app.models.ai_model import get_model
m = get_model()
print(f'   Model loaded: {m.MODEL_VERSION}')
"

echo "5. End-to-end Smoke Test..."
RESULT=$(curl -s -X POST http://localhost:8000/api/v1/claims/submit \
  -H "Content-Type: application/json" \
  -d '{"policy_id":"POL-2024-001","claim_type":"auto_collision",
       "incident_date":"2024-01-15","claim_amount_requested":10000,
       "description":"Smoke test claim submission for deployment verification.",
       "claimant_age":35,"location":"New York, NY","previous_claims":0,
       "police_report":true,"witnesses":1,"medical_expenses":0}')
CLAIM_ID=$(echo $RESULT | python3 -c "import sys,json; print(json.load(sys.stdin).get('claim_id','FAILED'))")
echo "   Smoke test claim_id: $CLAIM_ID"

echo "=== VERIFICATION COMPLETE ==="
```

---

## 7. Troubleshooting

### 7.1 Common Issues

| Issue | Symptom | Solution |
|-------|---------|---------|
| Port 8000 in use | `Address already in use` | `pkill -f uvicorn` then restart |
| Port 8501 in use | `Port 8501 is already in use` | `pkill -f streamlit` then restart |
| DB not initialized | `no such table: claims` | Run `python -c "from app.db.database import init_db; init_db()"` |
| Model file corrupt | `EOFError: Ran out of input` | Delete `app/models/saved/claim_model.pkl`, restart API |
| Module not found | `ModuleNotFoundError: No module named 'fastapi'` | `pip install -r requirements.txt` |
| Pydantic v1 conflict | Validation errors on startup | Ensure `pydantic>=2.0` is installed |

### 7.2 Log Locations

```bash
# API logs (direct run)
tail -f /tmp/api.log

# UI logs (direct run)
tail -f /tmp/ui.log

# Docker logs
docker compose -f deployment/docker-compose.yml logs -f

# Application-level logs
# Logs are emitted to stdout (captured by the above)
```

### 7.3 Reset Procedure

```bash
# Stop all services
pkill -f "uvicorn app.main" 2>/dev/null
pkill -f "streamlit run ui" 2>/dev/null

# Remove stale model
rm -f app/models/saved/claim_model.pkl

# Reset database (dev only — deletes all data)
rm -f data/insurance.db

# Reinitialize
python -c "from app.db.database import init_db; init_db()"

# Restart
nohup uvicorn app.main:app --host 0.0.0.0 --port 8000 > /tmp/api.log 2>&1 &
nohup streamlit run ui/dashboard.py --server.port 8501 \
  --server.address 0.0.0.0 --server.headless true > /tmp/ui.log 2>&1 &
```

---

## 8. Production Hardening

### 8.1 Security Hardening Checklist

```bash
# 1. Set a strong SECRET_KEY (never use default in production)
export SECRET_KEY=$(python3 -c "import secrets; print(secrets.token_hex(32))")

# 2. Enable HTTPS — use nginx/caddy as reverse proxy
# Example nginx config:
# server {
#   listen 443 ssl;
#   location /  { proxy_pass http://127.0.0.1:8000; }
#   location /ui { proxy_pass http://127.0.0.1:8501; }
# }

# 3. Activate JWT authentication
# Uncomment JWT middleware in app/main.py

# 4. Switch to PostgreSQL
export DATABASE_URL="postgresql://user:strongpass@db:5432/insurance"

# 5. Set DEBUG=false
export DEBUG=false

# 6. Tighten CORS (replace * with actual frontend domain)
# In app/main.py, change allow_origins=["*"] to your domain
```

### 8.2 Infrastructure Recommendations

| Component | Development | Production |
|-----------|------------|-----------|
| Web server | uvicorn direct | nginx → uvicorn (via gunicorn) |
| Database | SQLite | PostgreSQL 15+ with SSL |
| Secrets | .env file | HashiCorp Vault / AWS Secrets Manager |
| Certs | HTTP | Let's Encrypt / ACM |
| Scaling | Single instance | Kubernetes / ECS with HPA |
| Backup | Manual | Automated daily backup |
| Monitoring | Log files | Prometheus + Grafana |

### 8.3 Gunicorn for Production

```bash
pip install gunicorn

# Production ASGI server with multiple workers
gunicorn app.main:app \
  --worker-class uvicorn.workers.UvicornWorker \
  --workers 4 \
  --bind 0.0.0.0:8000 \
  --timeout 30 \
  --access-logfile /var/log/insurance-api/access.log \
  --error-logfile /var/log/insurance-api/error.log
```

---

## 9. Monitoring Setup

### 9.1 API Metrics Endpoint

```bash
# System metrics available at:
curl http://localhost:8000/api/v1/metrics
# Returns: total_claims, total_predictions, avg_confidence_score,
#          human_review_rate, model_version
```

### 9.2 Health Monitoring (Cron)

```bash
# Add to crontab for continuous monitoring
# */5 * * * * curl -f http://localhost:8000/api/v1/health || echo "API DOWN" | mail -s "Alert" ops@company.com
```

### 9.3 LangFuse Integration (Optional)

```bash
pip install langfuse

export LANGFUSE_PUBLIC_KEY=pk-lf-...
export LANGFUSE_SECRET_KEY=sk-lf-...
export LANGFUSE_HOST=https://cloud.langfuse.com

# LangFuse will automatically trace agent calls when keys are set
```

### 9.4 OpenTelemetry Integration (Optional)

```bash
pip install opentelemetry-api opentelemetry-sdk opentelemetry-instrumentation-fastapi

# In app/main.py, add:
# from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor
# FastAPIInstrumentor.instrument_app(app)
```

---

## 10. Rollback Procedure

### 10.1 Model Rollback

```bash
# List available model versions
ls -lt app/models/saved/

# Restore previous model version
cp app/models/saved/claim_model_v0.9.0.pkl app/models/saved/claim_model.pkl

# Restart API to load new model
pkill -f "uvicorn app.main" && sleep 1
nohup uvicorn app.main:app --host 0.0.0.0 --port 8000 > /tmp/api.log 2>&1 &
```

### 10.2 Application Rollback (Git)

```bash
# Roll back to previous commit
git log --oneline -5
git checkout <previous-commit-hash> -- app/

# Restart services
pkill -f "uvicorn app.main" && pkill -f "streamlit run"
nohup uvicorn app.main:app --host 0.0.0.0 --port 8000 > /tmp/api.log 2>&1 &
nohup streamlit run ui/dashboard.py --server.port 8501 \
  --server.address 0.0.0.0 --server.headless true > /tmp/ui.log 2>&1 &
```

### 10.3 Docker Rollback

```bash
# Pull and start previous image version
docker compose -f deployment/docker-compose.yml down
docker image tag insurance-api:latest insurance-api:before-rollback
docker image tag insurance-api:v1.0.0 insurance-api:latest
docker compose -f deployment/docker-compose.yml up -d
```

---

## 11. Quick Reference Card

```
╔═══════════════════════════════════════════════════════════════╗
║     INSURANCE CLAIM ASSESSMENT AI — QUICK REFERENCE          ║
╠═══════════════════════════════════════════════════════════════╣
║                                                               ║
║  START SERVICES:                                              ║
║  uvicorn app.main:app --host 0.0.0.0 --port 8000 &           ║
║  streamlit run ui/dashboard.py --server.port 8501 &           ║
║                                                               ║
║  ENDPOINTS:                                                   ║
║  Dashboard:  http://localhost:8501                            ║
║  API:        http://localhost:8000                            ║
║  Docs:       http://localhost:8000/docs                       ║
║  Health:     http://localhost:8000/api/v1/health              ║
║  Metrics:    http://localhost:8000/api/v1/metrics             ║
║  Audit:      http://localhost:8000/api/v1/audit/logs          ║
║                                                               ║
║  TROUBLESHOOT:                                                ║
║  Logs:   tail -f /tmp/api.log  /  /tmp/ui.log                 ║
║  Reset:  rm app/models/saved/*.pkl && reinit DB               ║
║  Stop:   pkill -f uvicorn && pkill -f streamlit               ║
║                                                               ║
╚═══════════════════════════════════════════════════════════════╝
```

---

*Deployment Guide | Version 1.0.0 | Date: 2026-06-19*
*System: Insurance Claim Assessment Agentic AI*
