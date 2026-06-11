"""
FALSE BREAKOUT & STOP-HUNT DETECTOR
----------------------------------
ROLE: TRAP & DECEPTION INTELLIGENCE (INDIAN OPTIONS)

Purpose:
- Identify fake breakouts vs genuine continuation
- Detect stop-hunts near key levels & expiries
- Flag OTM bait flows and liquidity sweeps
"""

from dataclasses import dataclass
from typing import Dict, List


# ===================== OUTPUT =====================

@dataclass
class FalseBreakoutInsight:
    is_false_breakout: bool
    stop_hunt_likely: bool
    trap_type: str                 # OTM_BAIT / LIQUIDITY_SWEEP / RANGE_FAKE / NONE
    confidence: float              # 0.0 – 1.0
    warnings: List[str]
    note: str


# ===================== CORE ENGINE =====================

class FalseBreakoutDetector:

    def analyze(
        self,
        *,
        spot_price: float,
        key_level: float,
        price_change_pct: float,
        volume_change_pct: float,
        iv_change_pct: float,
        oi_change_atm: int,
        oi_change_otm: int,
        days_to_expiry: int,
        time_of_day: str             # OPEN / MID / CLOSE
    ) -> FalseBreakoutInsight:
        """
        All inputs are OBSERVATIONS.
        """

        warnings = []
        confidence = 0.45

        false_breakout = False
        stop_hunt = False
        trap_type = "NONE"

        # -------------------------------------------------
        # 1. BASIC BREAKOUT CHECK
        # -------------------------------------------------
        broke_level = abs(spot_price - key_level) / key_level > 0.0015

        if not broke_level:
            return FalseBreakoutInsight(
                is_false_breakout=False,
                stop_hunt_likely=False,
                trap_type="NONE",
                confidence=0.2,
                warnings=[],
                note="Price near key level. No breakout."
            )

        # -------------------------------------------------
        # 2. VOLUME & IV CONFIRMATION (EXPERIENCE RULE)
        # -------------------------------------------------
        volume_confirmed = volume_change_pct > 25
        iv_confirmed = iv_change_pct > 3

        if not volume_confirmed and not iv_confirmed:
            false_breakout = True
            trap_type = "RANGE_FAKE"
            warnings.append("Break without volume/IV confirmation")
            confidence += 0.25

        # -------------------------------------------------
        # 3. OTM BAIT DETECTION
        # -------------------------------------------------
        if oi_change_otm > oi_change_atm * 1.5 and days_to_expiry <= 2:
            false_breakout = True
            stop_hunt = True
            trap_type = "OTM_BAIT"
            warnings.append("OTM OI spike near expiry")
            confidence += 0.3

        # -------------------------------------------------
        # 4. LIQUIDITY SWEEP (STOP-HUNT)
        # -------------------------------------------------
        if price_change_pct > 0.6 and volume_change_pct < 10:
            stop_hunt = True
            false_breakout = True
            trap_type = "LIQUIDITY_SWEEP"
            warnings.append("Sharp move with thin volume")
            confidence += 0.2

        # -------------------------------------------------
        # 5. TIME-OF-DAY FILTER (INDIAN MARKET)
        # -------------------------------------------------
        if time_of_day == "OPEN" and false_breakout:
            warnings.append("Opening range fake common")
            confidence += 0.1

        if time_of_day == "CLOSE" and stop_hunt:
            warnings.append("Expiry close stop-hunt risk")
            confidence += 0.1

        confidence = min(confidence, 0.95)

        # -------------------------------------------------
        # 6. FINAL NOTE
        # -------------------------------------------------
        if not false_breakout:
            note = "Breakout structurally supported."
        elif trap_type == "OTM_BAIT":
            note = "OTM activity suggests trap. Follow-through weak."
        elif trap_type == "LIQUIDITY_SWEEP":
            note = "Likely stop-hunt. Mean reversion risk high."
        else:
            note = "Fake breakout. Range behavior likely."

        return FalseBreakoutInsight(
            is_false_breakout=false_breakout,
            stop_hunt_likely=stop_hunt,
            trap_type=trap_type,
            confidence=round(confidence, 2),
            warnings=warnings,
            note=note
        )
