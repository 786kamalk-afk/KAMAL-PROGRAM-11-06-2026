# src/ai/intelligence/live/live_position_intelligence.py

from datetime import datetime, time
from typing import Dict, List


class LivePositionIntelligence:
    """
    LIVE POSITION INTELLIGENCE

    Role:
    - Monitor open positions
    - Evaluate health, decay, risk
    - Suggest HOLD / PROTECT / EXIT posture (no execution)
    """

    VERSION = "1.0"

    def __init__(self):
        self.position_log: List[Dict] = []

    # -------------------------------------------------
    # MAIN EVALUATION
    # -------------------------------------------------
    def evaluate_position(
        self,
        *,
        symbol: str,
        option_type: str,          # CE / PE
        strike: float,
        entry_price: float,
        current_price: float,
        quantity: int,
        spot_price: float,
        atm_strike: float,
        expiry_type: str,          # WEEKLY / MONTHLY
        days_to_expiry: int,
        time_now: datetime,
        greeks: Dict,
        live_flags: Dict
    ) -> Dict:

        status = []
        posture = "HOLD"
        risk_score = 0

        # 1️⃣ P&L HEALTH
        pnl_pct = (current_price - entry_price) / entry_price * 100
        if pnl_pct < -25:
            status.append("DRAWDOWN_HIGH")
            risk_score += 2

        # 2️⃣ TIME DECAY PRESSURE
        if days_to_expiry <= 1 and option_type in ("CE", "PE"):
            status.append("FINAL_DAY_DECAY")
            risk_score += 2

        # 3️⃣ ATM GRAVITY
        if abs(spot_price - atm_strike) < 30:
            status.append("ATM_PIN_RISK")
            risk_score += 1

        # 4️⃣ TIME OF DAY EFFECT
        if time(14, 30) <= time_now.time() <= time(15, 15):
            status.append("LATE_SESSION_VOLATILITY")
            risk_score += 1

        # 5️⃣ GREEKS PRESSURE
        if greeks.get("theta", 0) < -0.08:
            status.append("THETA_ACCELERATION")
            risk_score += 1

        if greeks.get("vega", 0) < -0.10:
            status.append("VEGA_CRUSH_RISK")
            risk_score += 1

        # 6️⃣ EXPIRY TYPE LOGIC
        if expiry_type == "WEEKLY" and days_to_expiry <= 1:
            risk_score += 1

        # 7️⃣ TRAP / REGIME FLAGS
        if live_flags.get("trap_warning", False):
            status.append("MARKET_TRAP")
            risk_score += 2

        # -------------------------------------------------
        # POSTURE DECISION (GUIDANCE ONLY)
        # -------------------------------------------------
        if risk_score >= 5:
            posture = "EXIT_OR_HEDGE"
        elif risk_score >= 3:
            posture = "REDUCE_OR_PROTECT"
        else:
            posture = "HOLD_WITH_DISCIPLINE"

        snapshot = {
            "timestamp": time_now.isoformat(),
            "symbol": symbol,
            "strike": strike,
            "option_type": option_type,
            "entry_price": entry_price,
            "current_price": current_price,
            "pnl_pct": round(pnl_pct, 2),
            "risk_score": risk_score,
            "status_flags": status,
            "recommended_posture": posture,
            "note": self._posture_note(posture)
        }

        self.position_log.append(snapshot)
        return snapshot

    # -------------------------------------------------
    # POSTURE NOTES
    # -------------------------------------------------
    def _posture_note(self, posture: str) -> str:
        if posture == "EXIT_OR_HEDGE":
            return "Capital protection priority — conditions deteriorated"
        if posture == "REDUCE_OR_PROTECT":
            return "Partial booking or hedge advisable"
        return "Position healthy within plan"

    # -------------------------------------------------
    # EXPORT FOR MEMORY
    # -------------------------------------------------
    def export_position_log(self) -> Dict:
        return {
            "positions": self.position_log,
            "count": len(self.position_log)
        }
