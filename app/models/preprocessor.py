import pandas as pd
import numpy as np
from datetime import date
from typing import Dict, Any


CLAIM_TYPE_ENCODING = {
    "auto_collision": 0, "auto_theft": 1, "property_damage": 2,
    "liability": 3, "medical": 4, "life": 5, "travel": 6
}

SEVERITY_ENCODING = {
    "minor": 0, "moderate": 1, "severe": 2, "total_loss": 3, None: 1
}

STATE_RISK = {
    "CA": 1.3, "NY": 1.2, "FL": 1.25, "TX": 1.1, "default": 1.0
}


def preprocess_claim(claim_data: Dict[str, Any]) -> np.ndarray:
    """Clean and engineer features from raw claim data."""
    incident_date = claim_data.get("incident_date")
    if hasattr(incident_date, "isoformat"):
        days_since_incident = (date.today() - incident_date).days
    else:
        days_since_incident = 0

    location = str(claim_data.get("location", ""))
    state = location.split(",")[-1].strip().upper() if "," in location else location.upper()
    location_risk = STATE_RISK.get(state[:2], STATE_RISK["default"])

    claim_type_code = CLAIM_TYPE_ENCODING.get(str(claim_data.get("claim_type", "")), 0)
    severity_code = SEVERITY_ENCODING.get(claim_data.get("damage_severity"), 1)

    previous_claims_norm = min(float(claim_data.get("previous_claims", 0)) / 10.0, 1.0)
    amount_requested = float(claim_data.get("claim_amount_requested", 0))
    amount_log = np.log1p(amount_requested)
    age = float(claim_data.get("claimant_age", 35))
    age_risk = 1.2 if (age < 25 or age > 70) else 1.0
    vehicle_age = float(claim_data.get("vehicle_age_years", 5)) if claim_data.get("vehicle_age_years") else 5.0
    police_report = float(bool(claim_data.get("police_report", False)))
    witnesses = min(float(claim_data.get("witnesses", 0)) / 5.0, 1.0)
    medical_expenses = float(claim_data.get("medical_expenses", 0))
    medical_log = np.log1p(medical_expenses)

    incident_day = days_since_incident
    incident_weekend = 0
    if hasattr(incident_date, "weekday"):
        incident_weekend = 1 if incident_date.weekday() in (5, 6) else 0

    features = np.array([
        claim_type_code / 6.0,
        severity_code / 3.0,
        previous_claims_norm,
        amount_log / 15.0,
        age / 100.0,
        age_risk - 1.0,
        vehicle_age / 50.0,
        police_report,
        witnesses,
        medical_log / 12.0,
        location_risk - 1.0,
        min(incident_day / 365.0, 1.0),
        incident_weekend,
    ])
    return features.reshape(1, -1)


def get_feature_names() -> list:
    return [
        "claim_type_encoded", "damage_severity_encoded", "previous_claims_norm",
        "amount_requested_log", "claimant_age_norm", "age_risk_factor",
        "vehicle_age_norm", "has_police_report", "witness_count_norm",
        "medical_expenses_log", "location_risk_factor", "days_since_incident_norm",
        "incident_on_weekend"
    ]
