# src/ai/intelligence/options/planning_memory.py

from datetime import datetime
from typing import Dict, List, Optional

class PlanningMemory:
    """
    Persistent planning memory.
    Stores:
    - hypotheses
    - strike traps
    - outcomes (next day)
    """

    def __init__(self):
        self.sessions: List[Dict] = []

    def save_plan(self, plan: Dict) -> None:
        self.sessions.append({
            "type": "PLAN",
            "timestamp": datetime.now().isoformat(),
            "data": plan
        })

    def save_outcome(self, date: str, outcome: Dict) -> None:
        self.sessions.append({
            "type": "OUTCOME",
            "date": date,
            "timestamp": datetime.now().isoformat(),
            "data": outcome
        })

    def get_last_plan(self, symbol: Optional[str] = None) -> Optional[Dict]:
        for item in reversed(self.sessions):
            if item["type"] == "PLAN":
                if symbol is None or item["data"].get("symbol") == symbol:
                    return item["data"]
        return None

    def summarize_learning(self, symbol: Optional[str] = None) -> Dict:
        """
        Extracts lessons over time (what worked / failed).
        """
        plans = []
        outcomes = []

        for s in self.sessions:
            if symbol and s.get("data", {}).get("symbol") != symbol:
                continue
            if s["type"] == "PLAN":
                plans.append(s["data"])
            elif s["type"] == "OUTCOME":
                outcomes.append(s["data"])

        return {
            "symbol": symbol,
            "total_plans": len(plans),
            "total_outcomes": len(outcomes),
            "notes": "Use this summary to refine future planning"
        }
