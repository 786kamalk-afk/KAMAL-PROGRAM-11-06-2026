# src/ai/intelligence/risk/capital_aggression_governor.py

from typing import Dict


class CapitalAggressionGovernor:
    """
    CAPITAL AGGRESSION GOVERNOR (v1.0)

    Role:
    - Decide HOW MUCH capital can be deployed (not WHAT to trade)
    - Input: Market Intent, Drawdown, Expiry Pressure, Time-of-Day
    - Output: Aggression Band + Max Risk %

    This engine NEVER executes trades.
    """

    VERSION = "1.0"

    def __init__(self):
        self.aggression_band = "SILENT"
        self.max_risk_pct = 0.0
        self.reasons = []

    def evaluate(
        self,
        market_intent: str,
        intent_confidence: float,
        current_drawdown: float,
        days_to_expiry: int,
        time_of_day: str,
        volatility_state: str,
    ) -> Dict:

        self.reasons.clear()

        # -----------------------------
        # HARD STOPS (Capital Protection)
        # -----------------------------
        if current_drawdown >= 0.10:
            self.aggression_band = "SILENT"
            self.max_risk_pct = 0.0
            self.reasons.append("Drawdown > 10% (capital protection)")
            return self._response()

        if market_intent == "TAKE":
            self.aggression_band = "DEFENSIVE"
            self.max_risk_pct = 0.25
            self.reasons.append("Market intent = TAKE (avoid aggression)")
            return self._response()

        # -----------------------------
        # BASELINE BY INTENT
        # -----------------------------
        if market_intent == "GIVE":
            base_risk = 1.00
            self.reasons.append("Market willing to give")
        else:
            base_risk = 0.30
            self.reasons.append("Market unclear (neutral mode)")

        # -----------------------------
        # CONFIDENCE SCALING
        # -----------------------------
        if intent_confidence >= 0.70:
            base_risk *= 1.20
            self.reasons.append("High intent confidence")
        elif intent_confidence <= 0.45:
            base_risk *= 0.70
            self.reasons.append("Low intent confidence")

        # -----------------------------
        # EXPIRY PRESSURE
        # -----------------------------
        if days_to_expiry <= 1:
            base_risk *= 0.60
            self.reasons.append("Expiry tomorrow (risk compressed)")
        elif days_to_expiry <= 3:
            base_risk *= 0.85
            self.reasons.append("Near expiry (controlled aggression)")
        else:
            self.reasons.append("Comfortable DTE")

        # -----------------------------
        # TIME OF DAY DISCIPLINE
        # -----------------------------
        if time_of_day == "OPEN":
            base_risk *= 0.70
            self.reasons.append("Opening volatility window")
        elif time_of_day == "MID":
            base_risk *= 1.00
            self.reasons.append("Mid-session clarity")
        elif time_of_day == "LATE":
            base_risk *= 0.80
            self.reasons.append("Late session decay risk")

        # -----------------------------
        # VOLATILITY GOVERNOR
        # -----------------------------
        if volatility_state == "EXPANDING":
            base_risk *= 0.75
            self.reasons.append("Volatility expanding")
        elif volatility_state == "COMPRESSING":
            base_risk *= 1.10
            self.reasons.append("Volatility compression edge")

        # -----------------------------
        # FINAL CAPS
        # -----------------------------
        base_risk = min(base_risk, 1.50)   # never > 1.5%
        base_risk = max(base_risk, 0.10)   # never < 0.1%

        # -----------------------------
        # AGGRESSION BAND
        # -----------------------------
        if base_risk >= 1.20:
            self.aggression_band = "AGGRESSIVE"
        elif base_risk >= 0.60:
            self.aggression_band = "NORMAL"
        else:
            self.aggression_band = "DEFENSIVE"

        self.max_risk_pct = round(base_risk, 2)
        return self._response()

    def _response(self) -> Dict:
        return {
            "engine": "CapitalAggressionGovernor",
            "version": self.VERSION,
            "aggression_band": self.aggression_band,
            "max_risk_pct": self.max_risk_pct,
            "reasons": self.reasons
        }


# 🔥🔥🔥 SINGLETON INSTANCE (FIXES IMPORT ERROR) 🔥🔥🔥
capital_aggression_governor = CapitalAggressionGovernor()