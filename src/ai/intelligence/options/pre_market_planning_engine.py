# src/ai/intelligence/options/pre_market_planning_engine.py

from datetime import datetime
from typing import Dict, List, Optional


class PreMarketPlanningEngine:
    """
    PRE-MARKET PLANNING ENGINE (v1.0)

    Role:
    - Night / pre-market planning for NEXT session
    - Prepare conditional strike plans (rate-based traps)
    - NO execution, NO capital sizing

    Output is consumed by:
    - MarketIntentEngine
    - Master Agent (planning memory)
    """

    VERSION = "1.0"

    def __init__(self):
        self.plans: List[Dict] = []

    def build_plan(
        self,
        symbol: str,
        spot_close: float,
        expiry_type: str,               # WEEKLY / MONTHLY
        days_to_expiry: int,
        market_bias: str,               # BULLISH / BEARISH / NEUTRAL
        key_levels: Dict,               # support / resistance / VWAP zones
        iv_context: Dict,               # iv_rank / iv_trend
        volume_context: Dict,           # buildup / distribution
        event_context: Optional[Dict] = None
    ) -> Dict:
        """
        Build next-day conditional option plans
        """

        self.plans.clear()
        timestamp = datetime.now().isoformat()

        # ------------------------------------------------
        # 1) DETERMINE PLANNING MODE
        # ------------------------------------------------
        if days_to_expiry <= 1:
            planning_mode = "EXPIRY_ATTACK"
        elif expiry_type == "WEEKLY":
            planning_mode = "WEEKLY_TRAP"
        else:
            planning_mode = "SWING_SETUP"

        # ------------------------------------------------
        # 2) STRIKE ZONE SELECTION (NO STRIKE FINALIZATION)
        # ------------------------------------------------
        strike_zones = self._derive_strike_zones(
            spot_close, key_levels, market_bias
        )

        # ------------------------------------------------
        # 3) RATE-BASED TRAPS (EXPERIENCE CORE)
        # ------------------------------------------------
        for zone in strike_zones:
            plan = {
                "symbol": symbol,
                "expiry_type": expiry_type,
                "planning_mode": planning_mode,
                "bias": market_bias,

                "strike_zone": zone["zone"],
                "preferred_side": zone["side"],

                # TRIGGER LOGIC (NO MARKET ORDER)
                "trigger_condition": {
                    "if_spot_reaches": zone["spot_trigger"],
                    "confirm_with": [
                        "volume_truth",
                        "false_breakout_check",
                        "iv_behavior"
                    ]
                },

                # INVALIDATION (VERY IMPORTANT)
                "invalidate_if": {
                    "spot_holds_above": zone.get("invalidate_above"),
                    "spot_holds_below": zone.get("invalidate_below"),
                    "iv_expands_against": True
                },

                # META
                "confidence_hint": zone["confidence"],
                "notes": zone["note"],
                "created_at": timestamp
            }

            self.plans.append(plan)

        return {
            "engine": "PreMarketPlanningEngine",
            "version": self.VERSION,
            "symbol": symbol,
            "planning_mode": planning_mode,
            "plans_created": len(self.plans),
            "plans": self.plans
        }

    # ------------------------------------------------
    # INTERNAL: STRIKE ZONE LOGIC
    # ------------------------------------------------
    def _derive_strike_zones(
        self,
        spot: float,
        levels: Dict,
        bias: str
    ) -> List[Dict]:

        zones = []

        support = levels.get("support")
        resistance = levels.get("resistance")
        vwap = levels.get("vwap")

        if bias == "BULLISH":
            zones.append({
                "zone": "ATM_TO_OTM_CALL_SELL",
                "side": "SELL",
                "spot_trigger": support,
                "invalidate_below": support * 0.995,
                "confidence": 0.65,
                "note": "Bullish bias + support hold (premium decay)"
            })

        elif bias == "BEARISH":
            zones.append({
                "zone": "ATM_TO_OTM_PUT_SELL",
                "side": "SELL",
                "spot_trigger": resistance,
                "invalidate_above": resistance * 1.005,
                "confidence": 0.65,
                "note": "Bearish bias + resistance hold"
            })

        else:
            zones.append({
                "zone": "RANGE_TRAP",
                "side": "SELL",
                "spot_trigger": vwap,
                "confidence": 0.55,
                "note": "Range expectation near VWAP"
            })

        return zones
