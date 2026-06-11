"""
EXPIRY & STRIKE GRAVITY INTELLIGENCE
----------------------------------
ROLE: OPTIONS FLOW & POSITIONING BRAIN
MARKET: INDIAN OPTIONS (NIFTY / BANKNIFTY / STOCK OPTIONS)

This module answers:
- Which expiry has real attention?
- Which strikes are attracting smart money?
- Is volume shift meaningful or noise?
"""

from dataclasses import dataclass
from typing import Dict, List, Any


@dataclass
class ExpiryStrikeInsight:
    preferred_expiry: str              # CURRENT / NEXT
    expiry_reason: str
    high_gravity_strikes: List[int]
    volume_shift_detected: bool
    shift_reason: str
    confidence_score: float            # 0.0 – 1.0
    warnings: List[str]
    note: str


class ExpiryStrikeGravityEngine:
    """Core gravity analysis engine"""

    def analyze(
        self,
        *,
        spot: float,
        atm_strike: int,
        days_to_current_expiry: int,
        current_expiry_data: Dict[int, Dict],
        next_expiry_data: Dict[int, Dict],
    ) -> ExpiryStrikeInsight:
        """
        current_expiry_data / next_expiry_data format:
        {
            strike: {
                "volume": int,
                "oi_change": int,
                "iv": float
            }
        }
        """

        warnings = []
        high_gravity_strikes = []

        # -------------------------------------------------
        # 1. EXPIRY PRIORITY LOGIC (experience-based)
        # -------------------------------------------------
        if days_to_current_expiry <= 1:
            preferred_expiry = "NEXT"
            expiry_reason = "Current expiry exhausted, risk high, positioning shifts to next"
        elif days_to_current_expiry <= 3:
            preferred_expiry = "MIXED"
            expiry_reason = "Late expiry – hedging + next expiry positioning both active"
        else:
            preferred_expiry = "CURRENT"
            expiry_reason = "Sufficient time left in current expiry"

        # -------------------------------------------------
        # 2. VOLUME SHIFT DETECTION (REAL vs FAKE)
        # -------------------------------------------------
        current_total_vol = sum(v["volume"] for v in current_expiry_data.values())
        next_total_vol = sum(v["volume"] for v in next_expiry_data.values())

        volume_shift_detected = False
        shift_reason = "No meaningful shift"

        if days_to_current_expiry <= 3 and next_total_vol > current_total_vol * 0.9:
            volume_shift_detected = True
            shift_reason = "Next expiry volume rising as traders roll positions"

        # -------------------------------------------------
        # 3. STRIKE GRAVITY (SMART MONEY FOOTPRINT)
        # -------------------------------------------------
        def find_gravity_strikes(expiry_data: Dict[int, Dict]) -> List[int]:
            strikes = []
            for strike, d in expiry_data.items():
                if (
                    abs(strike - atm_strike) <= atm_strike * 0.02 and
                    d["oi_change"] > 0 and
                    d["volume"] > 0
                ):
                    strikes.append(strike)
            return strikes

        if preferred_expiry == "CURRENT":
            high_gravity_strikes = find_gravity_strikes(current_expiry_data)
        else:
            high_gravity_strikes = find_gravity_strikes(next_expiry_data)

        # -------------------------------------------------
        # 4. CONFIDENCE SCORING (NOT GREEDY)
        # -------------------------------------------------
        confidence = 0.3

        if volume_shift_detected:
            confidence += 0.25

        if len(high_gravity_strikes) >= 2:
            confidence += 0.25

        if days_to_current_expiry <= 1:
            confidence += 0.1

        confidence = min(confidence, 0.9)

        # -------------------------------------------------
        # 5. WARNINGS (PAST MISTAKES BAKED-IN)
        # -------------------------------------------------
        if days_to_current_expiry == 0:
            warnings.append("Expiry day – gamma spikes unpredictable")

        if not high_gravity_strikes:
            warnings.append("No clear strike interest – wait better")

        # -------------------------------------------------
        # 6. FINAL NOTE (HUMAN LANGUAGE)
        # -------------------------------------------------
        if confidence < 0.4:
            note = "Market positioning unclear. Observation better than action."
        elif confidence < 0.7:
            note = "Positioning forming. Track strikes closely."
        else:
            note = "Clear positioning visible. Rare but meaningful setup."

        return ExpiryStrikeInsight(
            preferred_expiry=preferred_expiry,
            expiry_reason=expiry_reason,
            high_gravity_strikes=sorted(high_gravity_strikes),
            volume_shift_detected=volume_shift_detected,
            shift_reason=shift_reason,
            confidence_score=round(confidence, 2),
            warnings=warnings,
            note=note
        )
    
    def compute_gravity(self, option_chain: Dict[str, Any]) -> Dict[str, Any]:
        """
        Standardized output contract for gravity analysis
        """
        max_oi_strike = option_chain.get("max_oi_strike", 0)
        pin_risk = option_chain.get("pin_risk", 0.0)
        atm_strike = option_chain.get("atm_strike", 0)
        
        # Determine gravity direction
        if max_oi_strike > atm_strike * 1.01:
            gravity_dir = "PUT_GRAVITY"
        elif max_oi_strike < atm_strike * 0.99:
            gravity_dir = "CALL_GRAVITY"
        else:
            gravity_dir = "FLAT"
        
        return {
            "gravity_strike": max_oi_strike,
            "gravity_strength": pin_risk,  # 0–1
            "direction": gravity_dir,
            "pin_risk": pin_risk,
            "atm_strike": atm_strike,
            "strike_distance_pct": abs(max_oi_strike - atm_strike) / atm_strike * 100
        }