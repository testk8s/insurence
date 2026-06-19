from typing import Dict, Any, Optional
from datetime import date
import re


class InputValidationHook:
    """Schema validation, type checking, range and format validation."""

    REQUIRED_FIELDS = ["policy_id", "claim_type", "incident_date", "claim_amount_requested",
                       "description", "claimant_age", "location"]

    VALID_CLAIM_TYPES = {"auto_collision", "auto_theft", "property_damage",
                         "liability", "medical", "life", "travel"}

    def run(self, data: Dict[str, Any]) -> Dict[str, Any]:
        errors = []

        # Required field check
        for field in self.REQUIRED_FIELDS:
            if not data.get(field):
                errors.append(f"Missing required field: {field}")

        # Claim type validation
        if data.get("claim_type") and data["claim_type"] not in self.VALID_CLAIM_TYPES:
            errors.append(f"Invalid claim_type: {data['claim_type']}")

        # Amount range
        amount = data.get("claim_amount_requested", 0)
        if not (0 < amount <= 500000):
            errors.append(f"claim_amount_requested must be between 0 and 500000, got {amount}")

        # Description length
        desc = data.get("description", "")
        if len(desc) < 10:
            errors.append("Description must be at least 10 characters")

        # Age range
        age = data.get("claimant_age", 0)
        if not (18 <= age <= 100):
            errors.append(f"claimant_age must be 18-100, got {age}")

        # Policy ID format
        policy_id = str(data.get("policy_id", ""))
        if len(policy_id) < 3 or len(policy_id) > 50:
            errors.append("policy_id must be 3-50 characters")

        return {"valid": len(errors) == 0, "errors": errors}
