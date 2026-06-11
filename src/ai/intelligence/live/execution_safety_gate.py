# src/ai/intelligence/live/execution_safety_gate.py

from datetime import datetime, time
from typing import Dict


class ExecutionSafetyGate:
    """
    EXECUTION SAFETY GATE (FINAL NO / GO)

    Role:
    - Last second validation before execution
    - Capital protection first, profit second
    - Enforces discipline, timing, expiry logic
    """

    VERSION = "1.0"

    def __init__(self):
        self.block_reasons = []

    # -------------------------------------------------
    # MAIN CHECK
    # -------------------------------------------------
    def check(
        self,
        *,
        symbol: str,
        option_type: str,
        strike: float,
        price: float,
        expiry_type: str,          # WEEKLY / MONTHLY
        is_expiry_day: bool,
        time_now: datetime,
        plan_context: Dict,
        risk_context: Dict,
        live_flags: Dict
    ) -> Dict:
        """
        Returns:
        - GO / NO_GO
        - reasons
        """

        self.block_reasons = []

        # 1️⃣ PLAN VALIDATION
        if not plan_context.get("plan_valid", False):
            self.block("PLAN_INVALID")

        # 2️⃣ TIME DISCIPLINE
        if not self._is_time_allowed(time_now, plan_context):
            self.block("TIME_WINDOW_VIOLATION")

        # 3️⃣ EXPIRY DAY RULES
        if is_expiry_day:
            self._expiry_day_rules(expiry_type, live_flags)

        # 4️⃣ RATE SANITY
        if not self._rate_is_sane(price, plan_context):
            self.block("RATE_NOT_ACCEPTABLE")

        # 5️⃣ RISK LIMITS
        if not self._risk_ok(risk_context):
            self.block("RISK_LIMIT_BREACH")

        # 6️⃣ EMOTIONAL / REVENGE CHECK
        if live_flags.get("revenge_mode", False):
            self.block("REVENGE_MODE_DETECTED")

        # 7️⃣ MARKET TRAP FLAGS
        if live_flags.get("trap_warning", False):
            self.block("TRAP_WARNING_ACTIVE")

        # -------------------------------------------------
        # FINAL VERDICT
        # -------------------------------------------------
        if self.block_reasons:
            return {
                "decision": "NO_GO",
                "allowed": False,
                "reasons": self.block_reasons
            }

        return {
            "decision": "GO",
            "allowed": True,
            "note": "Execution allowed under discipline"
        }

    # -------------------------------------------------
    # INTERNAL RULES
    # -------------------------------------------------
    def block(self, reason: str):
        self.block_reasons.append(reason)

    def _is_time_allowed(self, time_now: datetime, plan_context: Dict) -> bool:
        allowed_windows = plan_context.get("allowed_time_windows", [])

        current_time = time_now.time()

        for window in allowed_windows:
            start = time.fromisoformat(window["start"])
            end = time.fromisoformat(window["end"])
            if start <= current_time <= end:
                return True

        return False

    def _rate_is_sane(self, price: float, plan_context: Dict) -> bool:
        min_price = plan_context.get("min_acceptable_price")
        max_price = plan_context.get("max_acceptable_price")

        if min_price is not None and price < min_price:
            return False
        if max_price is not None and price > max_price:
            return False

        return True

    def _risk_ok(self, risk_context: Dict) -> bool:
        max_risk = risk_context.get("max_risk_pct", 0.02)
        current_risk = risk_context.get("current_risk_pct", 0)

        return current_risk <= max_risk

    def _expiry_day_rules(self, expiry_type: str, live_flags: Dict):
        """
        Expiry day = killer day
        One mistake = big damage
        """

        # Avoid early noise
        if live_flags.get("before_10_15", False):
            self.block("EXPIRY_EARLY_NOISE")

        # Avoid chasing premium
        if live_flags.get("premium_spike", False):
            self.block("EXPIRY_PREMIUM_SPIKE")

        # Weekly expiry stricter
        if expiry_type == "WEEKLY" and live_flags.get("aggressive_entry", False):
            self.block("WEEKLY_EXPIRY_AGGRESSION")
