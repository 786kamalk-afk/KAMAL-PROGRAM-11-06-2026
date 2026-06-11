"""
INTRADAY MICRO WINDOW ENGINE
---------------------------
ROLE: TIME & TRAP INTELLIGENCE
"""

from dataclasses import dataclass
from datetime import time
from typing import List


@dataclass
class IntradayWindowOutput:
    phase: str               # OPEN / MID / CLOSE
    window_type: str         # NONE / SCALP / INTRADAY / AVOID
    move_quality: str        # REAL / FAKE / NO_EDGE
    confidence: float
    warnings: List[str]
    note: str


class IntradayMicroWindowEngine:

    def analyze(
        self,
        *,
        current_time: time,
        intraday_move_pct: float,
        iv_change_pct: float,
        volume_spike: bool,
        days_to_expiry: int
    ) -> IntradayWindowOutput:

        warnings = []
        confidence = 0.3
        window = "NONE"
        quality = "NO_EDGE"

        # -------- TIME PHASE --------
        if current_time < time(10, 0):
            phase = "OPEN"
        elif current_time < time(14, 30):
            phase = "MID"
        else:
            phase = "CLOSE"

        # -------- OPENING TRAP --------
        if phase == "OPEN":
            warnings.append("Opening volatility unreliable")
            if abs(intraday_move_pct) > 0.6 and not volume_spike:
                window = "AVOID"
                quality = "FAKE"
            else:
                window = "WAIT"

        # -------- MID SESSION EDGE --------
        if phase == "MID":
            if volume_spike and abs(intraday_move_pct) > 0.4:
                window = "INTRADAY"
                quality = "REAL"
                confidence += 0.4
            elif abs(intraday_move_pct) > 0.7 and not volume_spike:
                window = "AVOID"
                quality = "FAKE"

        # -------- CLOSING SESSION --------
        if phase == "CLOSE":
            if days_to_expiry == 0:
                window = "AVOID"
                warnings.append("Expiry close gamma danger")
            elif abs(intraday_move_pct) < 0.3:
                window = "SCALP"
                confidence += 0.25
            else:
                window = "AVOID"
                warnings.append("Late move = trap risk")

        # -------- IV BEHAVIOUR --------
        if iv_change_pct > 5 and intraday_move_pct < 0.3:
            warnings.append("IV up without price – premium trap")
            confidence -= 0.1

        if iv_change_pct < -5 and abs(intraday_move_pct) < 0.2:
            warnings.append("IV crush – sellers active")
            confidence += 0.1

        confidence = max(0.1, min(confidence, 0.9))

        note = (
            "Avoid trading – trap zone"
            if window == "AVOID"
            else "Small scalp only"
            if window == "SCALP"
            else "Clean intraday window"
            if window == "INTRADAY"
            else "Wait and observe"
        )

        return IntradayWindowOutput(
            phase=phase,
            window_type=window,
            move_quality=quality,
            confidence=round(confidence, 2),
            warnings=warnings,
            note=note
        )
