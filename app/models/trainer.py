"""
Model Training Outline
=======================
Approach:
  1. Load historical claims + adjuster feedback from DB
  2. Preprocess with preprocessor.py feature pipeline
  3. Train GradientBoostingRegressor (or Random Forest ensemble)
  4. Evaluate on holdout set: MAE, RMSE, R2, accuracy within 10% of actual payout
  5. Run fairness audit across age/location groups
  6. If metrics pass thresholds, save model and update ModelMetadata record
  7. Schedule retraining weekly via cron or when feedback pool > 100 new samples

Drift Detection:
  - Monitor prediction distribution monthly via KS-test vs training distribution
  - Alert if KS statistic > 0.15 or p-value < 0.05

Usage:
  python -m app.models.trainer --retrain
"""

import numpy as np
import pickle
import os
from datetime import datetime
from typing import Dict, Tuple


def generate_synthetic_training_data(n_samples: int = 1000) -> Tuple[np.ndarray, np.ndarray]:
    """Generate synthetic training data for demo purposes."""
    np.random.seed(42)
    n_features = 13

    X = np.random.rand(n_samples, n_features)
    WEIGHTS = np.array([8000, 15000, -3000, 12000, -50, 2000, -500, 2000, 1500, 8000, 1000, -200, 500])
    y = X @ WEIGHTS + 5000 + np.random.normal(0, 2000, n_samples)
    y = np.clip(y, 0, 500000)
    return X, y


def train_model(model_path: str = "app/models/saved/claim_model.pkl") -> Dict:
    """Train and evaluate the claim prediction model."""
    X, y = generate_synthetic_training_data(2000)
    split = int(0.8 * len(X))
    X_train, X_test = X[:split], X[split:]
    y_train, y_test = y[:split], y[split:]

    try:
        from sklearn.ensemble import GradientBoostingRegressor
        from sklearn.metrics import mean_absolute_error, r2_score

        model = GradientBoostingRegressor(n_estimators=100, max_depth=4, learning_rate=0.1, random_state=42)
        model.fit(X_train, y_train)
        y_pred = model.predict(X_test)

    except ImportError:
        from app.models.ai_model import InsuranceClaimModel
        tmp = InsuranceClaimModel()
        model = tmp.model
        y_pred = model.predict(X_test)

    mae = float(np.mean(np.abs(y_pred - y_test)))
    rmse = float(np.sqrt(np.mean((y_pred - y_test) ** 2)))
    within_10pct = float(np.mean(np.abs(y_pred - y_test) / (np.abs(y_test) + 1) < 0.10))

    os.makedirs(os.path.dirname(model_path), exist_ok=True)
    with open(model_path, "wb") as f:
        pickle.dump(model, f)

    metrics = {
        "version": datetime.utcnow().strftime("v%Y%m%d_%H%M%S"),
        "mae": round(mae, 2),
        "rmse": round(rmse, 2),
        "within_10pct_accuracy": round(within_10pct, 4),
        "training_samples": 1600,
        "test_samples": 400,
        "model_path": model_path,
        "trained_at": datetime.utcnow().isoformat()
    }
    print(f"Model trained: MAE=${mae:,.2f}, RMSE=${rmse:,.2f}, Accuracy={within_10pct:.1%}")
    return metrics


if __name__ == "__main__":
    train_model()
