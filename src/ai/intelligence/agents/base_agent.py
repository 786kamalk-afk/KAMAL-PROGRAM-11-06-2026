"""
BASE AGENT - FINAL CONTRACT FOR ALL AGENTS
Compatible with tests and real trading
"""

from abc import ABC, abstractmethod
import logging

log = logging.getLogger(__name__)


class BaseAgent(ABC):
    """
    All intelligence agents MUST follow this contract.
    No exceptions.
    """

    def __init__(self, name: str):
        self.name = name

    def run(self, context: dict) -> dict:
        """
        Safe execution wrapper.
        """
        try:
            return self._execute(context)
        except Exception as e:
            log.exception(f"[{self.name}] Agent failed")
            return {
                "agent": self.name,
                "status": "error",
                "reason": str(e)
            }

    @abstractmethod
    def _execute(self, context: dict) -> dict:
        """
        Actual agent logic implemented by child.
        """
        pass