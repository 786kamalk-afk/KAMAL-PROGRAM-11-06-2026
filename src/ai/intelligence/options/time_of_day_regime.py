"""
TIME-OF-DAY REGIME GOVERNOR
--------------------------
ROLE: INTRADAY BEHAVIOUR INTELLIGENCE (INDIAN MARKETS)

Purpose:
- Classify intraday time blocks
- Enable / disable edges based on time psychology
- Prevent wrong trades at wrong hours
"""

from dataclasses import dataclass
from datetime import time
from typing import List


# ===================== OUTPUT STRUCTURE =====================

@dataclass
class TimeOfDayInsight:
    regime: str                  # OPENING / SETTLING / TREND / DISTRIBUTION / CLOSE
    allowed_edges: List[str]
    disabled_edges: List[str]
    aggression_level: str        # LOW / MEDIUM / HIGH
    confidence: float            # 0.0 – 1.0
    warnings: List[str]
    note: str


# ===================== CORE ENGINE =====================

class TimeOfDayRegimeGovernor:

    def analyze(
        self,
        *,
        current_time: time,
        days_to_expiry: int,
        intraday_move_pct: float,
        volume_spike: bool
    ) -> TimeOfDayInsight:

        warnings = []
        allowed = []
        disabled = []
        confidence = 0.4

        # -------------------------------------------------
        # 1. TIME REGIME CLASSIFICATION (INDIA SPECIFIC)
        # -------------------------------------------------
        if current_time < time(9, 45):
            regime = "OPENING"
        elif current_time < time(11, 0):
            regime = "SETTLING"
        elif current_time < time(14, 0):
            regime = "TREND"
        elif current_time < time(15, 0):
            regime = "DISTRIBUTION"
        else:
            regime = "CLOSE"

        # -------------------------------------------------
        # 2. REGIME-WISE RULES (EXPERIENCE-BASED)
        # -------------------------------------------------

        # 🔴 OPENING – fake moves common
        if regime == "OPENING":
            disabled.extend([
                "FULL_SIZE_TRADES",
                "BREAKOUT_CHASING",
                "AGGRESSIVE_DIRECTIONAL"
            ])
            allowed.append("OBSERVE_ONLY")
            warnings.append("Opening volatility unreliable")
            aggression = "LOW"

        # 🟠 SETTLING – market finds balance
        elif regime == "SETTLING":
            allowed.extend([
                "LIGHT_SCALP",
                "RANGE_BASED"
            ])
            disabled.append("OVERNIGHT_EXPECTATION")
            aggression = "MEDIUM"
            confidence += 0.1

        # 🟢 TREND – real move window
        elif regime == "TREND":
            allowed.extend([
                "INTRADAY_TREND",
                "CONTROLLED_DIRECTIONAL"
            ])
            disabled.append("RANDOM_SCALPING")
            aggression = "HIGH"
            confidence += 0.3

        # 🔵 DISTRIBUTION – smart money exit/adjust
        elif regime == "DISTRIBUTION":
            allowed.append("PROFIT_BOOKING")
            disabled.extend([
                "FRESH_POSITIONS",
                "LATE_BREAKOUTS"
            ])
            aggression = "LOW"
            warnings.append("Distribution phase – follow-through weak")

        # ⚫ CLOSE – gamma & trap zone
        else:
            disabled.extend([
                "NEW_POSITIONS",
                "FULL_RISK_TRADES"
            ])
            allowed.append("CAPITAL_PROTECTION")
            aggression = "LOW"
            warnings.append("Closing session – trap risk high")

        # -------------------------------------------------
        # 3. EXPIRY OVERRIDE
        # -------------------------------------------------
        if days_to_expiry == 0 and regime in ["DISTRIBUTION", "CLOSE"]:
            disabled.append("ANY_AGGRESSIVE_TRADE")
            warnings.append("Expiry day close – gamma chaos")
            confidence += 0.2

        # -------------------------------------------------
        # 4. MOVE & VOLUME CONFIRMATION
        # -------------------------------------------------
        if regime == "TREND" and abs(intraday_move_pct) < 0.4:
            disabled.append("TREND_ASSUMPTION")
            warnings.append("No real expansion yet")

        if volume_spike and regime in ["OPENING", "CLOSE"]:
            warnings.append("Volume spike in risky regime – possible trap")

        # -------------------------------------------------
        # 5. CONFIDENCE FINALIZATION
        # -------------------------------------------------
        confidence = min(confidence, 0.9)

        # -------------------------------------------------
        # 6. FINAL NOTE
        # -------------------------------------------------
        if regime == "TREND":
            note = "Best intraday window. Discipline required."
        elif regime in ["OPENING", "CLOSE"]:
            note = "High trap probability. Waiting is intelligent."
        else:
            note = "Moderate activity. Selective approach advised."

        return TimeOfDayInsight(
            regime=regime,
            allowed_edges=sorted(set(allowed)),
            disabled_edges=sorted(set(disabled)),
            aggression_level=aggression,
            confidence=round(confidence, 2),
            warnings=warnings,
            note=note
        )
