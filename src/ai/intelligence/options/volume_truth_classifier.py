"""
REAL vs FAKE VOLUME CLASSIFIER
-----------------------------
ROLE: VOLUME AUTHENTICITY INTELLIGENCE (OPTIONS)

Purpose:
- Distinguish real participation vs noise
- Detect rollover & hedging volume
- Flag trap & expiry-day fake build-up
"""

from dataclasses import dataclass
from typing import List


# ===================== OUTPUT =====================

@dataclass
class VolumeTruthInsight:
    volume_type: str              # REAL / ROLLOVER / HEDGE / FAKE
    confidence: float             # 0.0 – 1.0
    supporting_factors: List[str]
    warnings: List[str]
    note: str


# ===================== CORE ENGINE =====================

class VolumeTruthClassifier:

    def analyze(
        self,
        *,
        volume_change_pct: float,
        oi_change: int,
        price_change_pct: float,
        iv_change_pct: float,
        days_to_expiry: int,
        strike_distance_pct: float,
        time_of_day: str            # OPEN / MID / CLOSE
    ) -> VolumeTruthInsight:
        """
        All inputs are observed market data.
        """

        factors = []
        warnings = []
        confidence = 0.45
        volume_type = "FAKE"

        # -------------------------------------------------
        # 1. REAL PARTICIPATION CHECK
        # -------------------------------------------------
        if volume_change_pct > 30 and oi_change > 0 and abs(price_change_pct) > 0.25:
            volume_type = "REAL"
            factors.append("Volume + OI + price aligned")
            confidence += 0.3

        # -------------------------------------------------
        # 2. ROLLOVER DETECTION
        # -------------------------------------------------
        if days_to_expiry <= 2 and volume_change_pct > 40 and oi_change < 0:
            volume_type = "ROLLOVER"
            factors.append("Expiry rollover pattern")
            warnings.append("Position shifting, not fresh build-up")
            confidence += 0.25

        # -------------------------------------------------
        # 3. HEDGE VOLUME
        # -------------------------------------------------
        if iv_change_pct > 6 and abs(price_change_pct) < 0.15:
            volume_type = "HEDGE"
            factors.append("IV spike without price follow-through")
            warnings.append("Protective flow detected")
            confidence += 0.2

        # -------------------------------------------------
        # 4. FAKE / TRAP VOLUME
        # -------------------------------------------------
        if volume_change_pct > 35 and oi_change <= 0 and abs(price_change_pct) < 0.1:
            volume_type = "FAKE"
            warnings.append("High churn, no conviction")
            confidence += 0.15

        # -------------------------------------------------
        # 5. STRIKE LOCATION CONTEXT
        # -------------------------------------------------
        if strike_distance_pct > 2.5 and days_to_expiry <= 2:
            warnings.append("Far OTM volume near expiry = retail bait")
            confidence += 0.1

        # -------------------------------------------------
        # 6. TIME-OF-DAY BIAS
        # -------------------------------------------------
        if time_of_day == "OPEN" and volume_type != "REAL":
            warnings.append("Opening noise volume common")
            confidence += 0.05

        if time_of_day == "CLOSE" and volume_type in ["FAKE", "HEDGE"]:
            warnings.append("Expiry close distortion risk")
            confidence += 0.05

        confidence = min(confidence, 0.95)

        # -------------------------------------------------
        # 7. FINAL NOTE
        # -------------------------------------------------
        note_map = {
            "REAL": "Genuine participation detected.",
            "ROLLOVER": "Positions shifting to next expiry.",
            "HEDGE": "Protective or volatility hedge flow.",
            "FAKE": "Likely trap or noise volume."
        }

        return VolumeTruthInsight(
            volume_type=volume_type,
            confidence=round(confidence, 2),
            supporting_factors=factors,
            warnings=warnings,
            note=note_map[volume_type]
        )
