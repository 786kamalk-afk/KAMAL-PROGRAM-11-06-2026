"""
WEEKLY vs MONTHLY EXPIRY BEHAVIOUR SPLIT ENGINE
----------------------------------------------
ROLE: EXPIRY DNA INTELLIGENCE (INDIAN OPTIONS)

Purpose:
- Distinguish weekly vs monthly behaviour
- Enable/disable edges accordingly
- Provide holding-style bias to Master Agent
- Provide speed factor for execution tuning
"""

from dataclasses import dataclass
from typing import List, Dict, Any
import logging

logger = logging.getLogger(__name__)


@dataclass
class ExpiryBehaviourInsight:
    """Complete expiry behaviour analysis result"""
    expiry_type: str              # WEEKLY / MONTHLY / MIXED
    behaviour_bias: str           # FAST / BALANCED / STRUCTURAL
    speed_factor: str             # FAST / NORMAL / SLOW (for execution tuning)
    allowed_edges: List[str]
    disabled_edges: List[str]
    holding_bias: str             # SCALP / INTRADAY / SWING
    confidence: float             # 0.0 – 1.0
    warnings: List[str]
    note: str


class WeeklyMonthlyExpirySplitEngine:
    """
    Core expiry behavior analysis engine
    SINGLE INTERFACE - No duplicate methods
    UPGRADED: speed_factor added for execution tuning
    """
    
    # Expiry type thresholds
    WEEKLY_THRESHOLD_DAYS = 5      # <=5 days → weekly behaviour
    MONTHLY_THRESHOLD_DAYS = 7     # >7 days → monthly behaviour
    
    # IV thresholds
    HIGH_IV_THRESHOLD = 0.25       # 25% IV → high
    LOW_IV_THRESHOLD = 0.12        # 12% IV → low
    
    # Volatility thresholds
    HIGH_INTRADAY_VOL = 1.5        # 1.5% intraday move
    
    # Volume/OI concentration thresholds
    HIGH_VOLUME_CONCENTRATION = 60  # 60% volume concentration
    HIGH_OI_CONCENTRATION = 60      # 60% OI concentration

    def analyze(
        self,
        *,
        is_weekly_expiry: bool,
        days_to_expiry: int,
        iv_level: float,
        intraday_volatility: float,
        volume_concentration_pct: float,
        oi_concentration_pct: float,
        current_price: float = None,
        atm_strike: float = None
    ) -> ExpiryBehaviourInsight:
        """
        Analyze expiry behaviour and return structured insight
        SINGLE ENTRY POINT - No legacy interface
        """
        warnings = []
        allowed = []
        disabled = []
        confidence = 0.4
        
        # ==============================================================
        # 1. EXPIRY TYPE CLASSIFICATION
        # ==============================================================
        if is_weekly_expiry or days_to_expiry <= self.WEEKLY_THRESHOLD_DAYS:
            expiry_type = "WEEKLY"
            behaviour_bias = "FAST"
            speed_factor = "FAST"
            base_confidence = 0.6
        elif days_to_expiry > self.MONTHLY_THRESHOLD_DAYS:
            expiry_type = "MONTHLY"
            behaviour_bias = "STRUCTURAL"
            speed_factor = "SLOW"
            base_confidence = 0.7
        else:
            expiry_type = "MIXED"
            behaviour_bias = "BALANCED"
            speed_factor = "NORMAL"
            base_confidence = 0.5
        
        confidence = base_confidence
        
        # ==============================================================
        # 2. WEEKLY EXPIRY DNA (EXPERIENCE-DRIVEN)
        # ==============================================================
        if expiry_type == "WEEKLY":
            allowed.extend([
                "THETA_DECAY",
                "INTRADAY_OPPORTUNITY",
                "QUICK_ADJUSTMENTS",
                "SCALP_OPPORTUNITY"
            ])
            disabled.extend([
                "LONG_TERM_PREMIUM_BUY",
                "SLOW_STRUCTURAL_TRADES",
                "SWING_HOLD"
            ])
            
            if days_to_expiry <= 2:
                warnings.append("Weekly late expiry: fast decay & traps")
                disabled.append("BREAKOUT_CHASING")
                confidence += 0.2
                speed_factor = "FAST"  # Even faster
            
            if days_to_expiry <= 1:
                warnings.append("Expiry day: extreme theta decay")
                disabled.append("NEW_POSITIONS_AFTER_11AM")
                confidence += 0.1
            
            holding_bias = "INTRADAY"
            
            # Volume/OI check for weekly
            if volume_concentration_pct > self.HIGH_VOLUME_CONCENTRATION:
                allowed.append("LIQUIDITY_EDGE")
                confidence += 0.05
            
            # Intraday volatility override
            if intraday_volatility > self.HIGH_INTRADAY_VOL:
                disabled.append("SLOW_THETA")
                warnings.append(f"High intraday volatility ({intraday_volatility:.1f}%) in weekly")
                confidence -= 0.1
                speed_factor = "FAST"  # Need faster execution
        
        # ==============================================================
        # 3. MONTHLY EXPIRY DNA
        # ==============================================================
        else:
            allowed.extend([
                "STRUCTURAL_POSITIONS",
                "CALENDAR_SPREADS",
                "SWING_SETUPS",
                "POSITIONAL_BIAS",
                "VOLATILITY_MEAN_REVERSION"
            ])
            disabled.extend([
                "OVERTRADING",
                "MICRO_SCALPING",
                "DAY_TRADE_HEAVY"
            ])
            
            if days_to_expiry > 10:
                confidence += 0.2
                speed_factor = "SLOW"
            
            if days_to_expiry > 15:
                allowed.append("LONG_VEGA")
                confidence += 0.1
            
            holding_bias = "SWING"
            
            # OI concentration confirms positional bias
            if oi_concentration_pct > self.HIGH_OI_CONCENTRATION:
                allowed.append("POSITIONAL_BIAS_STRONG")
                confidence += 0.2
                logger.info(f"Monthly expiry: High OI concentration ({oi_concentration_pct:.1f}%)")
        
        # ==============================================================
        # 4. VOLUME & OI STRUCTURE CONFIRMATION
        # ==============================================================
        if volume_concentration_pct > self.HIGH_VOLUME_CONCENTRATION and oi_concentration_pct < 40:
            warnings.append("Volume-heavy, OI-light: churn dominant")
            disabled.append("FOLLOW_THROUGH_EXPECTATION")
            confidence -= 0.1
        
        if oi_concentration_pct > self.HIGH_OI_CONCENTRATION:
            allowed.append("POSITIONAL_BIAS")
            confidence += 0.2
            if expiry_type == "WEEKLY":
                warnings.append("Unusual OI in weekly expiry")
        
        # ==============================================================
        # 5. IV & VOLATILITY OVERRIDES
        # ==============================================================
        if iv_level < self.LOW_IV_THRESHOLD:
            disabled.append("AGGRESSIVE_SELLING")
            warnings.append(f"Low IV ({iv_level:.1%}) reduces seller edge")
            confidence -= 0.1
            speed_factor = "FAST" if expiry_type == "WEEKLY" else "NORMAL"
        
        if iv_level > self.HIGH_IV_THRESHOLD:
            allowed.append("VOLATILITY_EDGE")
            confidence += 0.1
            if expiry_type == "WEEKLY":
                warnings.append("High IV in weekly → premium selling opportunity")
                speed_factor = "FAST"
        
        # ==============================================================
        # 6. MIXED BEHAVIOUR CASE
        # ==============================================================
        if not is_weekly_expiry and days_to_expiry <= 3:
            expiry_type = "MIXED"
            behaviour_bias = "BALANCED"
            speed_factor = "NORMAL"
            holding_bias = "INTRADAY"
            warnings.append("Monthly near expiry behaving like weekly")
            confidence = max(confidence, 0.5)
            
            # Adjust allowed/disabled for mixed mode
            allowed.append("INTRADAY_ADJUSTMENT")
            disabled.append("SWING_HOLD")
        
        # ==============================================================
        # 7. SPEED FACTOR FINALIZATION
        # ==============================================================
        # Ensure speed_factor is always set
        if not speed_factor:
            if days_to_expiry <= 2:
                speed_factor = "FAST"
            elif days_to_expiry <= 5:
                speed_factor = "NORMAL"
            else:
                speed_factor = "SLOW"
        
        # ==============================================================
        # 8. CONFIDENCE FINALIZATION
        # ==============================================================
        confidence = max(0.0, min(confidence, 0.95))
        
        # ==============================================================
        # 9. FINAL NOTE GENERATION
        # ==============================================================
        if expiry_type == "WEEKLY":
            note = f"Weekly expiry: Fast theta decay, intraday focus, quick adjustments | Speed: {speed_factor}"
        elif expiry_type == "MONTHLY":
            note = f"Monthly expiry: Structural positions, swing focus, patience required | Speed: {speed_factor}"
        else:
            note = f"Mixed behaviour: Balance weekly speed with monthly structure | Speed: {speed_factor}"
        
        return ExpiryBehaviourInsight(
            expiry_type=expiry_type,
            behaviour_bias=behaviour_bias,
            speed_factor=speed_factor,
            allowed_edges=allowed,
            disabled_edges=disabled,
            holding_bias=holding_bias,
            confidence=round(confidence, 2),
            warnings=warnings,
            note=note
        )
    
    def split_expiry_context(self, expiry_meta: Dict[str, Any]) -> Dict[str, Any]:
        """
        Standardized output contract for expiry context
        UPGRADED: Includes speed_factor
        """
        dte = expiry_meta.get("dte", 0)
        expiry_type = expiry_meta.get("type", "WEEKLY")
        
        # Determine speed factor from days to expiry
        if dte <= 2:
            speed_factor = "FAST"
        elif dte <= 5:
            speed_factor = "NORMAL"
        else:
            speed_factor = "SLOW"
        
        return {
            "expiry_type": expiry_type,
            "dte": dte,
            "is_expiry_day": dte == 0,
            "is_expiry_week": dte <= 3,
            "weekly_expiry": expiry_type == "WEEKLY",
            "speed_factor": speed_factor,
            "holding_bias": "INTRADAY" if dte <= 3 else "SWING"
        }
    
    def get_speed_factor(self, days_to_expiry: int, is_weekly: bool = True) -> str:
        """
        Quick helper to get speed factor for execution tuning
        """
        if days_to_expiry <= 2:
            return "FAST"
        elif days_to_expiry <= 5:
            return "NORMAL"
        else:
            return "SLOW"
    
    def get_holding_bias(self, days_to_expiry: int, is_weekly: bool = True) -> str:
        """
        Quick helper to get holding bias
        """
        if days_to_expiry <= 2:
            return "SCALP"
        elif days_to_expiry <= 5:
            return "INTRADAY"
        elif days_to_expiry <= 10:
            return "SWING"
        else:
            return "POSITIONAL"


# ============================================================================
# SINGLE GLOBAL INSTANCE
# ============================================================================

# Use only this - no legacy class
expiry_split_engine = WeeklyMonthlyExpirySplitEngine()


# ============================================================================
# BACKWARD COMPATIBILITY WRAPPER (DEPRECATED - WILL BE REMOVED)
# ============================================================================

class WeeklyMonthlyExpirySplit:
    """
    ⚠️ DEPRECATED: Use WeeklyMonthlyExpirySplitEngine directly
    This wrapper exists only for backward compatibility
    Will be removed in future versions
    """
    
    def __init__(self):
        import warnings
        warnings.warn(
            "WeeklyMonthlyExpirySplit is deprecated. Use WeeklyMonthlyExpirySplitEngine directly.",
            DeprecationWarning,
            stacklevel=2
        )
        self._engine = WeeklyMonthlyExpirySplitEngine()
    
    def choose(self, intel: dict) -> str:
        """
        DEPRECATED: Legacy method for backward compatibility
        """
        days = intel.get("days_to_expiry", 0)
        iv = intel.get("iv_rank", 0)
        regime = intel.get("regime", "NEUTRAL")
        
        if days <= 2:
            return "WEEKLY_SCALP"
        if days <= 5 and iv < 40 and regime == "TREND":
            return "WEEKLY_DIRECTIONAL"
        if days > 7:
            return "MONTHLY_POSITIONAL"
        return "NO_TRADE"
    
    def analyze(self, **kwargs) -> ExpiryBehaviourInsight:
        """
        DEPRECATED: Forward to engine
        """
        return self._engine.analyze(**kwargs)
    
    def split_expiry_context(self, expiry_meta: Dict[str, Any]) -> Dict[str, Any]:
        """
        DEPRECATED: Forward to engine
        """
        return self._engine.split_expiry_context(expiry_meta)