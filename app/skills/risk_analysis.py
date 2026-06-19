from typing import Dict, Any


class RiskAnalysisSkill:
    """Multi-factor risk scoring with domain-specific heuristics."""

    RISK_WEIGHTS = {
        "previous_claims": 0.25,
        "claim_type": 0.15,
        "amount_ratio": 0.20,
        "claimant_age": 0.10,
        "location_risk": 0.10,
        "vehicle_age": 0.10,
        "time_factors": 0.10,
    }

    HIGH_RISK_CLAIM_TYPES = {"auto_theft", "liability"}
    HIGH_RISK_LOCATIONS = {"NY", "CA", "FL", "TX"}

    def assess(self, context: Dict[str, Any]) -> Dict[str, Any]:
        factors = []
        score_components = {}

        # Previous claims risk
        prev = context.get("previous_claims", 0)
        prev_score = min(prev / 5.0, 1.0)
        score_components["previous_claims"] = prev_score
        if prev > 2:
            factors.append(f"{prev} previous claims on record")

        # Claim type risk
        claim_type = context.get("claim_type", "")
        type_score = 0.7 if claim_type in self.HIGH_RISK_CLAIM_TYPES else 0.3
        score_components["claim_type"] = type_score

        # Amount ratio (requested vs coverage)
        requested = context.get("claim_amount_requested", 0)
        coverage = context.get("coverage_amount", 50000)
        amount_ratio = min(requested / max(coverage, 1), 1.0)
        score_components["amount_ratio"] = amount_ratio
        if amount_ratio > 0.8:
            factors.append("Claim near policy coverage limit")

        # Age risk
        age = context.get("claimant_age", 35)
        age_score = 0.7 if (age < 25 or age > 70) else 0.2
        score_components["claimant_age"] = age_score
        if age < 25:
            factors.append("Young driver risk profile")

        # Location risk
        location = str(context.get("location", ""))
        state = location.split(",")[-1].strip().upper()[:2]
        location_score = 0.6 if state in self.HIGH_RISK_LOCATIONS else 0.2
        score_components["location_risk"] = location_score

        # Vehicle age
        vehicle_age = context.get("vehicle_age_years", 5) or 5
        vehicle_score = min(vehicle_age / 20.0, 1.0)
        score_components["vehicle_age"] = vehicle_score

        # Time factor (no police report)
        time_score = 0.4 if not context.get("police_report", False) else 0.1
        score_components["time_factors"] = time_score
        if not context.get("police_report") and requested > 5000:
            factors.append("No police report filed for significant claim")

        # Weighted composite
        total_score = sum(
            score_components.get(k, 0) * w
            for k, w in self.RISK_WEIGHTS.items()
        )
        total_score = round(min(total_score, 1.0), 4)

        risk_level = "LOW" if total_score < 0.3 else ("MEDIUM" if total_score < 0.6 else ("HIGH" if total_score < 0.85 else "CRITICAL"))

        return {
            "risk_score": total_score,
            "risk_level": risk_level,
            "risk_factors": factors,
            "score_breakdown": score_components,
        }
