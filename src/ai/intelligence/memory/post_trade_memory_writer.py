# src/ai/intelligence/memory/post_trade_memory_writer.py

from datetime import datetime
from typing import Dict, List, Optional
import uuid


class PostTradeMemoryWriter:
    """
    POST TRADE MEMORY WRITER

    Role:
    - Convert completed trades into structured memory
    - Capture discipline, mistakes, edges
    - Feed long-term trader intelligence
    """

    VERSION = "1.0"

    def __init__(self):
        self.trade_memory: List[Dict] = []

    # -------------------------------------------------
    # MAIN RECORD
    # -------------------------------------------------
    def record_trade(
        self,
        *,
        symbol: str,
        option_type: str,
        strike: float,
        expiry_type: str,
        entry_price: float,
        exit_price: float,
        quantity: int,
        entry_time: datetime,
        exit_time: datetime,
        plan_context: Dict,
        execution_context: Dict,
        position_context: Dict,
        outcome_context: Dict
    ) -> Dict:
        """
        outcome_context may include:
        - pnl
        - pnl_pct
        - win / loss
        """

        trade_id = str(uuid.uuid4())

        duration_minutes = int((exit_time - entry_time).total_seconds() / 60)
        pnl = (exit_price - entry_price) * quantity
        pnl_pct = ((exit_price - entry_price) / entry_price) * 100

        discipline = self._evaluate_discipline(
            plan_context, execution_context, position_context
        )

        memory = {
            "trade_id": trade_id,
            "timestamp": datetime.now().isoformat(),

            # Trade details
            "symbol": symbol,
            "option_type": option_type,
            "strike": strike,
            "expiry_type": expiry_type,
            "quantity": quantity,

            # Prices
            "entry_price": entry_price,
            "exit_price": exit_price,
            "pnl": round(pnl, 2),
            "pnl_pct": round(pnl_pct, 2),
            "duration_minutes": duration_minutes,

            # Discipline & Context
            "plan_respected": discipline["plan_respected"],
            "time_window_respected": discipline["time_window_respected"],
            "expiry_rules_respected": discipline["expiry_rules_respected"],
            "emotional_override": discipline["emotional_override"],

            # Insights
            "mistakes": discipline["mistakes"],
            "edges": discipline["edges"],

            # Outcome
            "result": "WIN" if pnl > 0 else "LOSS",
            "confidence_grade": discipline["confidence_grade"],

            # References (no execution authority)
            "plan_snapshot": plan_context,
            "execution_snapshot": execution_context,
            "position_snapshot": position_context,
            "outcome_snapshot": outcome_context
        }

        self.trade_memory.append(memory)
        return memory

    # -------------------------------------------------
    # DISCIPLINE EVALUATION
    # -------------------------------------------------
    def _evaluate_discipline(
        self,
        plan: Dict,
        execution: Dict,
        position: Dict
    ) -> Dict:

        mistakes = []
        edges = []

        plan_respected = execution.get("followed_plan", False)
        time_ok = execution.get("time_window_ok", False)
        expiry_ok = execution.get("expiry_rules_ok", False)
        emotional = execution.get("emotional_trade", False)

        if not plan_respected:
            mistakes.append("PLAN_VIOLATION")
        else:
            edges.append("PLAN_DISCIPLINE")

        if not time_ok:
            mistakes.append("TIME_VIOLATION")
        else:
            edges.append("TIME_DISCIPLINE")

        if not expiry_ok:
            mistakes.append("EXPIRY_RULE_VIOLATION")
        else:
            edges.append("EXPIRY_DISCIPLINE")

        if emotional:
            mistakes.append("EMOTIONAL_OVERRIDE")

        # Confidence grading
        confidence_grade = self._grade_confidence(
            plan_respected, time_ok, expiry_ok, emotional
        )

        return {
            "plan_respected": plan_respected,
            "time_window_respected": time_ok,
            "expiry_rules_respected": expiry_ok,
            "emotional_override": emotional,
            "mistakes": mistakes,
            "edges": edges,
            "confidence_grade": confidence_grade
        }

    # -------------------------------------------------
    # CONFIDENCE GRADING
    # -------------------------------------------------
    def _grade_confidence(
        self,
        plan_ok: bool,
        time_ok: bool,
        expiry_ok: bool,
        emotional: bool
    ) -> str:

        score = sum([plan_ok, time_ok, expiry_ok]) * 2
        if emotional:
            score -= 2

        if score >= 6:
            return "A+"
        if score >= 4:
            return "A"
        if score >= 2:
            return "B"
        return "C"

    # -------------------------------------------------
    # EXPORT MEMORY
    # -------------------------------------------------
    def export_memory(self) -> Dict:
        return {
            "total_trades": len(self.trade_memory),
            "memory": self.trade_memory
        }
