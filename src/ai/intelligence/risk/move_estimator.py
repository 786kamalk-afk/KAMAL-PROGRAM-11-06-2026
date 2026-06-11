# src/ai/intelligence/risk/move_estimator.py
"""
🎯 INSTITUTIONAL MOVE ESTIMATOR - FINAL V1.1
Calculates expected move based on:
- ATR (real movement)
- IV (volatility regime)
- Momentum (direction strength)
- Delta (option sensitivity)
- Time to expiry

🔥 REFINEMENTS:
- IV condition order fixed (lower first)
- Deep OTM reduction 0.8 (was 0.7)
- Added logger.debug for production (optional)
"""

import logging
from typing import Dict, Any, Optional

logger = logging.getLogger(__name__)


class MoveEstimator:
    """
    🎯 INSTITUTIONAL MOVE ESTIMATOR
    Calculates expected move using market microstructure
    """

    def __init__(self, debug: bool = False):
        self.version = "MOVE_ESTIMATOR_V1.1_REFINED"
        self.debug = debug
        print("✅ MoveEstimator initialized (PRO LEVEL V1.1)")

    def log(self, msg: str):
        if self.debug:
            print(msg)
        else:
            logger.debug(msg)

    def estimate(self, context: dict, position: dict = None) -> Dict[str, Any]:
        """
        Estimate expected move for underlying and option
        
        Args:
            context: Market context (spot, iv, momentum, atr, delta)
            position: Optional position data (for exit decisions)
        
        Returns:
            Dict with underlying_move, option_move, confidence
        """
        spot = context.get("spot", 0)
        atr = context.get("atr", 0)
        iv = context.get("iv", 15)
        momentum = abs(context.get("momentum", 0))
        delta = context.get("delta", 0.5)
        days_to_expiry = context.get("days_to_expiry", 5)
        
        self.log(f"\n   📊 MOVE ESTIMATOR CALCULATION:")
        self.log(f"      Spot: ₹{spot:.2f}")
        self.log(f"      ATR: ₹{atr:.2f}")
        self.log(f"      IV: {iv:.1f}%")
        self.log(f"      Momentum: {momentum:.2f}")
        self.log(f"      Delta: {delta:.2f}")
        self.log(f"      DTE: {days_to_expiry} days")
        
        # =========================================================
        # STEP 1: BASE MOVE (ATR driven)
        # =========================================================
        if atr <= 0:
            atr = spot * 0.005
            self.log(f"      ⚠️ ATR missing, using fallback: ₹{atr:.2f}")
        
        base_move = atr * 0.8
        self.log(f"   📍 Base Move (80% of ATR): ₹{base_move:.2f}")
        
        # =========================================================
        # STEP 2: IV ADJUSTMENT (FIXED ORDER - lower first)
        # =========================================================
        if iv < 8:
            vol_multiplier = 0.5
            regime = "VERY_LOW"
        elif iv < 12:
            vol_multiplier = 0.7
            regime = "LOW"
        elif iv <= 18:
            vol_multiplier = 1.0
            regime = "NORMAL"
        elif iv <= 25:
            vol_multiplier = 1.1
            regime = "ELEVATED"
        elif iv <= 30:
            vol_multiplier = 1.3
            regime = "HIGH"
        else:
            vol_multiplier = 1.5
            regime = "EXTREME"
        
        self.log(f"   📊 IV Regime: {regime} (multiplier: {vol_multiplier:.1f}x)")
        
        # =========================================================
        # STEP 3: MOMENTUM BOOST
        # =========================================================
        if momentum > 1.0:
            momentum_boost = 1.5
            momentum_regime = "VERY_STRONG"
        elif momentum > 0.7:
            momentum_boost = 1.3
            momentum_regime = "STRONG"
        elif momentum > 0.4:
            momentum_boost = 1.15
            momentum_regime = "MODERATE"
        elif momentum > 0.2:
            momentum_boost = 1.0
            momentum_regime = "WEAK"
        else:
            momentum_boost = 0.8
            momentum_regime = "VERY_WEAK"
        
        self.log(f"   📊 Momentum Regime: {momentum_regime} (boost: {momentum_boost:.1f}x)")
        
        # =========================================================
        # STEP 4: TIME DECAY ADJUSTMENT
        # =========================================================
        if days_to_expiry <= 1:
            time_multiplier = 0.6
        elif days_to_expiry <= 3:
            time_multiplier = 0.8
        elif days_to_expiry <= 7:
            time_multiplier = 1.0
        elif days_to_expiry <= 14:
            time_multiplier = 1.2
        else:
            time_multiplier = 1.4
        
        self.log(f"   📊 Time Multiplier ({days_to_expiry} DTE): {time_multiplier:.1f}x")
        
        # =========================================================
        # STEP 5: EXPECTED UNDERLYING MOVE
        # =========================================================
        expected_underlying_move = base_move * vol_multiplier * momentum_boost * time_multiplier
        max_move = spot * 0.05
        if expected_underlying_move > max_move:
            self.log(f"      🔒 Capping move: {expected_underlying_move:.2f} → {max_move:.2f} (5% of spot)")
            expected_underlying_move = max_move
        
        self.log(f"   🎯 Expected Underlying Move: ₹{expected_underlying_move:.2f} ({expected_underlying_move/spot*100:.2f}%)")
        
        # =========================================================
        # STEP 6: OPTION MOVE TRANSLATION (with refined deep OTM factor)
        # =========================================================
        option_move = expected_underlying_move * delta
        
        # 🔥 Refined: 0.8 instead of 0.7 for deep OTM
        if delta < 0.2:
            option_move = option_move * 0.8
            self.log(f"      📉 Deep OTM (delta {delta:.2f}) → reduced to 80%")
        elif delta > 0.8:
            option_move = option_move * 1.3
            self.log(f"      📈 Deep ITM (delta {delta:.2f}) → increased to 130%")
        
        self.log(f"   🎯 Expected Option Move: ₹{option_move:.2f}")
        
        # =========================================================
        # STEP 7: CONFIDENCE SCORE
        # =========================================================
        confidence = 0.5 + (momentum * 0.3)
        
        if iv > 30 or iv < 8:
            confidence *= 0.7
        elif iv > 25 or iv < 12:
            confidence *= 0.85
        
        if days_to_expiry <= 1:
            confidence *= 0.6
        
        confidence = min(0.9, max(0.3, confidence))
        
        self.log(f"   🎯 Confidence Score: {confidence:.2f}")
        self.log(f"   {'='*50}\n")
        
        return {
            "underlying_move": round(expected_underlying_move, 2),
            "underlying_move_percent": round(expected_underlying_move / spot * 100, 2) if spot > 0 else 0,
            "option_move": round(option_move, 2),
            "option_move_percent": round(option_move / (position.get("entry_price", 1) if position else 1) * 100, 2),
            "confidence": round(confidence, 2),
            "atr_used": round(atr, 2),
            "iv_used": iv,
            "momentum_used": momentum,
            "delta_used": delta
        }


# ============================================================================
# GLOBAL INSTANCE
# ============================================================================

move_estimator = MoveEstimator(debug=False)  # Set debug=True for verbose prints