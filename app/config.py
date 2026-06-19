import os
from pathlib import Path

BASE_DIR = Path(__file__).parent.parent

class Settings:
    APP_NAME: str = "Insurance Claim Assessment Agentic AI"
    VERSION: str = "1.0.0"
    DEBUG: bool = os.getenv("DEBUG", "true").lower() == "true"

    DATABASE_URL: str = os.getenv("DATABASE_URL", f"sqlite:///{BASE_DIR}/data/insurance.db")
    SECRET_KEY: str = os.getenv("SECRET_KEY", "insurance-ai-secret-key-change-in-prod")

    MODEL_PATH: str = os.getenv("MODEL_PATH", str(BASE_DIR / "app/models/saved/claim_model.pkl"))
    ANTHROPIC_API_KEY: str = os.getenv("ANTHROPIC_API_KEY", "")

    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")
    MAX_PREDICTION_AMOUNT: float = float(os.getenv("MAX_PREDICTION_AMOUNT", "500000"))
    HUMAN_REVIEW_THRESHOLD: float = float(os.getenv("HUMAN_REVIEW_THRESHOLD", "50000"))
    RISK_SCORE_THRESHOLD: float = float(os.getenv("RISK_SCORE_THRESHOLD", "0.85"))
    MIN_CONFIDENCE_THRESHOLD: float = float(os.getenv("MIN_CONFIDENCE_THRESHOLD", "0.60"))

    RATE_LIMIT_PER_MINUTE: int = int(os.getenv("RATE_LIMIT_PER_MINUTE", "100"))

    LANGFUSE_PUBLIC_KEY: str = os.getenv("LANGFUSE_PUBLIC_KEY", "")
    LANGFUSE_SECRET_KEY: str = os.getenv("LANGFUSE_SECRET_KEY", "")

settings = Settings()
