"""
STRIKE MIGRATION TRACKER
-----------------------
ROLE: STRIKE FLOW & INTENT INTELLIGENCE (INDIAN OPTIONS)

Purpose:
- Track interest migration across strikes (ATM ↔ OTM)
- Distinguish directional intent vs hedging
- Flag late-entry risk when flow already moved
"""

from dataclasses import dataclass
from typing import Dict, List


# ===================== OUTPUT STRUCTURE =====================

@dataclass
class StrikeMigrationInsight:
    migration_detected: bool
    migration_direction: str        # ATM_TO_OTM / OTM_TO_ATM / BOTH / NONE
    dominant_intent: str            # DIRECTIONAL / HEDGE / UNCLEAR
    active_strikes: List[int]
    confidence: float               # 0.0 – 1.0
    warnings: List[str]
    note: str


# ===================== CORE ENGINE =====================

class StrikeMigrationTracker:

    def analyze(
        self,
        *,
        atm_strike: int,
        strike_chain: Dict[int, Dict],
        days_to_expiry: int
    ) -> StrikeMigrationInsight:
        """
        strike_chain format:
        {
            strike: {
                "volume": int,
                "oi_change": int,
                "price_change_pct": float,
                "iv_change_pct": float
            }
        }
        """

        warnings = []
        confidence = 0.4

        atm_activity = 0
        otm_activity = 0
        active_strikes = []

        # -------------------------------------------------
        # 1. CLASSIFY STRIKES RELATIVE TO ATM
        # -------------------------------------------------
        for strike, d in strike_chain.items():
            vol = d.get("volume", 0)
            oi = d.get("oi_change", 0)

            if abs(strike - atm_strike) <= atm_strike * 0.005:
                atm_activity += max(0, oi)
            elif abs(strike - atm_strike) <= atm_strike * 0.02:
                otm_activity += max(0, oi)
                if oi > 0 and vol > 0:
                    active_strikes.append(strike)

        # -------------------------------------------------
        # 2. MIGRATION LOGIC
        # -------------------------------------------------
        if otm_activity > atm_activity * 1.3 and otm_activity > 0:
            migration = True
            direction = "ATM_TO_OTM"
            confidence += 0.3
        elif atm_activity > otm_activity * 1.3 and atm_activity > 0:
            migration = True
            direction = "OTM_TO_ATM"
            confidence += 0.2
        elif atm_activity > 0 and otm_activity > 0:
            migration = True
            direction = "BOTH"
            confidence += 0.1
        else:
            migration = False
            direction = "NONE"

        # -------------------------------------------------
        # 3. INTENT CLASSIFICATION (EXPERIENCE-BASED)
        # -------------------------------------------------
        if migration and direction == "ATM_TO_OTM":
            if days_to_expiry <= 3:
                intent = "HEDGE"
                warnings.append("Late expiry OTM flow often hedging")
            else:
                intent = "DIRECTIONAL"
        elif migration and direction == "OTM_TO_ATM":
            intent = "UNCLEAR"
            warnings.append("ATM concentration – pinning or protection")
        else:
            intent = "UNCLEAR"

        # -------------------------------------------------
        # 4. LATE ENTRY WARNING
        # -------------------------------------------------
        if migration and confidence > 0.6 and days_to_expiry <= 2:
            warnings.append("Migration already advanced – late entry risk")

        confidence = min(confidence, 0.9)

        # -------------------------------------------------
        # 5. FINAL NOTE
        # -------------------------------------------------
        if not migration:
            note = "No meaningful strike migration. Range or wait."
        elif intent == "DIRECTIONAL":
            note = "Strike flow expanding outward. Directional bias forming."
        elif intent == "HEDGE":
            note = "OTM activity likely hedging. Follow-through limited."
        else:
            note = "Mixed strike flow. Clarity pending."

        return StrikeMigrationInsight(
            migration_detected=migration,
            migration_direction=direction,
            dominant_intent=intent,
            active_strikes=sorted(set(active_strikes)),
            confidence=round(confidence, 2),
            warnings=warnings,
            note=note
        )
