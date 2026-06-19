from abc import ABC, abstractmethod
from typing import Dict, Any
from datetime import datetime
import logging

logger = logging.getLogger(__name__)


class BaseAgent(ABC):
    """Base class for all specialized insurance assessment agents."""

    def __init__(self, name: str):
        self.name = name
        self.execution_log: list = []

    def log(self, message: str, level: str = "info"):
        entry = {"timestamp": datetime.utcnow().isoformat(), "agent": self.name, "message": message}
        self.execution_log.append(entry)
        getattr(logger, level)(f"[{self.name}] {message}")

    @abstractmethod
    def process(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """Process context and return enriched context."""
        ...

    def run(self, context: Dict[str, Any]) -> Dict[str, Any]:
        self.log(f"Starting processing for claim {context.get('claim_id', 'unknown')}")
        start = datetime.utcnow()
        result = self.process(context)
        elapsed = (datetime.utcnow() - start).total_seconds() * 1000
        self.log(f"Completed in {elapsed:.1f}ms")
        result["_agent_timings"] = result.get("_agent_timings", {})
        result["_agent_timings"][self.name] = elapsed
        return result
