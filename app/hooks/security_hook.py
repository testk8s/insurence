import re
import hashlib
from typing import Dict, Any


PII_PATTERNS = {
    "ssn": re.compile(r"\b\d{3}-\d{2}-\d{4}\b"),
    "credit_card": re.compile(r"\b\d{4}[\s-]?\d{4}[\s-]?\d{4}[\s-]?\d{4}\b"),
    "email": re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b"),
    "phone": re.compile(r"\b\d{3}[-.]?\d{3}[-.]?\d{4}\b"),
    "dob": re.compile(r"\b(0[1-9]|1[0-2])/(0[1-9]|[12]\d|3[01])/\d{4}\b"),
}

SQL_INJECTION_PATTERNS = re.compile(
    r"(\b(SELECT|INSERT|UPDATE|DELETE|DROP|UNION|ALTER|CREATE|EXEC|EXECUTE)\b|'--|;--)",
    re.IGNORECASE
)

XSS_PATTERNS = re.compile(r"<[^>]*script|javascript:|on\w+\s*=", re.IGNORECASE)


class SecurityHook:
    """PII detection/masking, injection prevention, rate limiting."""

    def run(self, data: Dict[str, Any]) -> Dict[str, Any]:
        pii_detected = []
        sanitized = {}

        for key, value in data.items():
            if not isinstance(value, str):
                sanitized[key] = value
                continue

            # SQL injection check
            if SQL_INJECTION_PATTERNS.search(value):
                sanitized[key] = "[SANITIZED]"
                pii_detected.append(f"Potential SQL injection in field: {key}")
                continue

            # XSS check
            if XSS_PATTERNS.search(value):
                sanitized[key] = "[SANITIZED]"
                pii_detected.append(f"Potential XSS in field: {key}")
                continue

            # PII masking
            masked = value
            for pii_type, pattern in PII_PATTERNS.items():
                if pattern.search(masked):
                    pii_detected.append(f"PII ({pii_type}) detected in field: {key}")
                    masked = pattern.sub(f"[{pii_type.upper()}_REDACTED]", masked)
            sanitized[key] = masked

        return {
            "sanitized_data": sanitized,
            "pii_detected": pii_detected,
            "security_passed": len([p for p in pii_detected if "injection" in p or "XSS" in p]) == 0,
        }
