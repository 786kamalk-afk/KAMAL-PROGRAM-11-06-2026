"""
FAKE VOLUME vs REAL POSITION BUILD-UP DETECTOR
---------------------------------------------
ROLE: FLOW & INTENT INTELLIGENCE
MARKET: INDIAN OPTIONS

Purpose:
- Detect churn volume (retail activity)
- Detect real position build-up (smart money)
- Prevent fake breakout entries
"""

from dataclasses import dataclass
from typing import List, Dict


# ===================== OUTPUT STRUCTURE =====================

@dataclass
class VolumeBuildUpInsight:
    volume_type: str              # FAKE / REAL / MIXED
    dominant_participant: str     # RETAIL / SMART_MONEY / UNCLEAR
    confidence: float             # 0.0 – 1.0
    reasons: List[str]
    warnings: List[str]
    note: str


# ===================== CORE ENGINE =====================

class VolumeBuildUpDetector:

    def analyze(
        self,
        *,
        strike_data: Dict[int, Dict],
        spot: float,
        atm_strike: int,
        days_to_expiry: int
    ) -> VolumeBuildUpInsight:
        """
        strike_data format:
        {
            strike: {
                "volume": int,
                "oi_change": int,
                "price_change_pct": float,
                "iv_change_pct": float
            }
        }
        """

        reasons = []
        warnings = []
        confidence = 0.3

        fake_score = 0
        real_score = 0

        # -------------------------------------------------
        # 1. STRIKE RELEVANCE FILTER (ATM ZONE ONLY)
        # -------------------------------------------------
        relevant_strikes = {
            k: v for k, v in strike_data.items()
            if abs(k - atm_strike) <= atm_strike * 0.02
        }

        if not relevant_strikes:
            return VolumeBuildUpInsight(
                volume_type="UNCLEAR",
                dominant_participant="UNCLEAR",
                confidence=0.2,
                reasons=["No relevant strikes near ATM"],
                warnings=["Do not assume volume equals interest"],
                note="Insufficient data near ATM"
            )

        # -------------------------------------------------
        # 2. ANALYZE EACH STRIKE (EXPERIENCE-DRIVEN RULES)
        # -------------------------------------------------
        for strike, d in relevant_strikes.items():

            vol = d.get("volume", 0)
            oi = d.get("oi_change", 0)
            price_move = abs(d.get("price_change_pct", 0))
            iv_move = abs(d.get("iv_change_pct", 0))

            # 🔴 FAKE VOLUME PATTERNS
            if vol > 0 and oi <= 0 and price_move < 0.2:
                fake_score += 1
                reasons.append(f"Churn volume at strike {strike}")

            if iv_move > 5 and oi <= 0:
                fake_score += 1
                warnings.append(f"IV spike without OI at {strike}")

            # 🟢 REAL BUILD-UP PATTERNS
            if oi > 0 and vol > 0 and price_move < 0.5:
                real_score += 1
                reasons.append(f"Silent position build-up at {strike}")

            if oi > 0 and iv_move < 3:
                real_score += 1

        # -------------------------------------------------
        # 3. EXPIRY CONTEXT ADJUSTMENT
        # -------------------------------------------------
        if days_to_expiry <= 2:
            warnings.append("Late expiry: volume often hedging or exit")
            fake_score += 1

        # -------------------------------------------------
        # 4. CLASSIFICATION
        # -------------------------------------------------
        if real_score > fake_score + 1:
            volume_type = "REAL"
            dominant = "SMART_MONEY"
            confidence += 0.4
        elif fake_score > real_score:
            volume_type = "FAKE"
            dominant = "RETAIL"
            confidence += 0.3
        else:
            volume_type = "MIXED"
            dominant = "UNCLEAR"
            confidence += 0.2

        confidence = min(confidence, 0.9)

        # -------------------------------------------------
        # 5. FINAL NOTE
        # -------------------------------------------------
        if volume_type == "REAL":
            note = "Quiet accumulation detected. Observe follow-through."
        elif volume_type == "FAKE":
            note = "High churn volume. Breakouts likely unreliable."
        else:
            note = "Mixed signals. Patience advised."

        return VolumeBuildUpInsight(
            volume_type=volume_type,
            dominant_participant=dominant,
            confidence=round(confidence, 2),
            reasons=reasons,
            warnings=warnings,
            note=note
        )
