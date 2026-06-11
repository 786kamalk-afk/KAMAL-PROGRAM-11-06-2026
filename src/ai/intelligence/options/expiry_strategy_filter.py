"""
EXPIRY-SPECIFIC STRATEGY ELIGIBILITY FILTER
-----------------------------------------
ROLE: OPTIONS TRADE-TYPE GOVERNOR
PURPOSE: PREVENT WRONG STRATEGY IN WRONG EXPIRY

This module answers:
- Which trade TYPES are allowed?
- Which are forbidden?
- Is WAIT the only correct action?
"""

from dataclasses import dataclass
from typing import List, Dict, Any
from datetime import datetime, timedelta


# ===================== OUTPUT STRUCTURE =====================

@dataclass
class StrategyEligibility:
    """Output structure for expiry strategy eligibility"""
    allowed_strategies: List[str]
    forbidden_strategies: List[str]
    expiry_phase: str                 # EARLY / MID / LATE / EXPIRY_DAY
    confidence: float                 # 0.0 – 1.0
    reason: str
    hard_warning: bool
    force_no_trade: bool              # ← ENFORCEABLE SAFETY FLAG
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for serialization"""
        return {
            "allowed_strategies": self.allowed_strategies,
            "forbidden_strategies": self.forbidden_strategies,
            "expiry_phase": self.expiry_phase,
            "confidence": self.confidence,
            "reason": self.reason,
            "hard_warning": self.hard_warning,
            "force_no_trade": self.force_no_trade
        }


# ===================== CORE ENGINE =====================

class ExpiryStrategyEligibilityFilter:
    """
    Psychology Firewall for Options Trading
    Prevents wrong strategy in wrong expiry phase
    
    Usage:
        filter = ExpiryStrategyEligibilityFilter()
        eligibility = filter.evaluate(
            days_to_expiry=1,
            iv_level=0.25,
            intraday_volatility=0.8,
            market_trend_strength=0.3
        )
        
        if eligibility.force_no_trade:
            return {"status": "WAIT", "reason": eligibility.reason}
    """
    
    # Strategy categories for better organization
    STRATEGY_CATEGORIES = {
        "BUYER_STRATEGIES": ["DIRECTIONAL_BUY", "LONG_GAMMA_CHASING", "FULL_STRADDLE_BUY", "NAKED_OPTION_BUY"],
        "SELLER_STRATEGIES": ["THETA_DECAY", "CREDIT_SPREAD", "IRON_CONDOR", "DEFINED_RISK_SELLING"],
        "SPREAD_STRATEGIES": ["CALENDAR_SPREAD", "DIAGONAL_SPREAD", "RATIO_SPREAD"],
        "RISKY_STRATEGIES": ["NAKED_PREMIUM_SELLING", "AGGRESSIVE_THETA", "BREAKOUT_CHASING"],
        "SURVIVAL_STRATEGIES": ["NO_TRADE", "VERY_SMALL_SCALP", "CONTROLLED_DIRECTIONAL"],
        "FORBIDDEN_ALWAYS": ["REVENGE_TRADES", "OVERLEVERAGED_BUYS", "HOPE_BASED_TRADES"]
    }
    
    def __init__(self):
        """Initialize filter with default thresholds"""
        self.iv_low_threshold = 0.12      # Below this, selling edge reduced
        self.iv_high_threshold = 0.35     # Above this, buying overpriced
        self.iv_extreme_low = 0.08        # Extreme low IV - no trade zone
        self.iv_extreme_high = 0.45       # Extreme high IV - no trade zone
        self.volatility_threshold = 1.5   # Above this, slow theta strategies banned
        self.volatility_extreme = 2.0     # Above this, force no trade
        self.trend_strength_threshold = 0.6  # Strong trend override
    
    def evaluate(
        self,
        *,
        days_to_expiry: int,
        iv_level: float,
        intraday_volatility: float,
        market_trend_strength: float,
        is_expiry_day: bool = None,
        current_hour: int = None
    ) -> StrategyEligibility:
        """
        Evaluate strategy eligibility based on expiry phase and market conditions
        
        Args:
            days_to_expiry: Days remaining until option expiry
            iv_level: Implied volatility level (0.0 - 1.0, e.g., 0.25 = 25%)
            intraday_volatility: Current intraday volatility (ATR/price ratio)
            market_trend_strength: Trend strength (-1 to 1, absolute used)
            is_expiry_day: Override for expiry day detection
            current_hour: Current hour (0-23) for time-based rules
            
        Returns:
            StrategyEligibility object with allowed/forbidden strategies
        """
        
        allowed = []
        forbidden = []
        hard_warning = False
        reason_parts = []
        
        # -------------------------------------------------
        # 1. EXPIRY PHASE CLASSIFICATION
        # -------------------------------------------------
        phase = self._classify_expiry_phase(days_to_expiry, is_expiry_day)
        
        # -------------------------------------------------
        # 2. DEFAULT BAN (LEARNED FROM LOSSES)
        # -------------------------------------------------
        forbidden.extend(self.STRATEGY_CATEGORIES["FORBIDDEN_ALWAYS"])
        
        # -------------------------------------------------
        # 3. PHASE-WISE ELIGIBILITY RULES
        # -------------------------------------------------
        phase_rules = self._get_phase_rules(phase)
        allowed.extend(phase_rules["allowed"])
        forbidden.extend(phase_rules["forbidden"])
        reason_parts.append(phase_rules["reason"])
        
        if phase_rules.get("hard_warning"):
            hard_warning = True
        
        # -------------------------------------------------
        # 4. IV & VOLATILITY OVERRIDES (CRITICAL)
        # -------------------------------------------------
        iv_override = self._apply_iv_overrides(
            iv_level, allowed, forbidden, reason_parts
        )
        allowed = iv_override["allowed"]
        forbidden = iv_override["forbidden"]
        reason_parts.extend(iv_override["reasons"])
        
        # Check for extreme IV (force no trade)
        if iv_level < self.iv_extreme_low:
            allowed = ["NO_TRADE"]
            reason_parts.append("EXTREME LOW IV - NO TRADE ZONE")
        elif iv_level > self.iv_extreme_high:
            allowed = ["NO_TRADE"]
            reason_parts.append("EXTREME HIGH IV - NO TRADE ZONE")
        
        # -------------------------------------------------
        # 5. VOLATILITY OVERRIDES
        # -------------------------------------------------
        vol_override = self._apply_volatility_overrides(
            intraday_volatility, allowed, forbidden, reason_parts
        )
        allowed = vol_override["allowed"]
        forbidden = vol_override["forbidden"]
        reason_parts.extend(vol_override["reasons"])
        
        # Extreme volatility - force no trade
        if intraday_volatility > self.volatility_extreme:
            allowed = ["NO_TRADE"]
            reason_parts.append("EXTREME VOLATILITY - NO TRADE ZONE")
        
        # -------------------------------------------------
        # 6. TREND OVERRIDE (EXPERIENCE RULE)
        # -------------------------------------------------
        if abs(market_trend_strength) > self.trend_strength_threshold:
            if "NON_DIRECTIONAL_RANGE_TRADES" not in forbidden:
                forbidden.append("NON_DIRECTIONAL_RANGE_TRADES")
            if "CONTROLLED_DIRECTIONAL" not in allowed:
                allowed.append("CONTROLLED_DIRECTIONAL")
            reason_parts.append("Strong trend present")
        
        # -------------------------------------------------
        # 7. TIME-BASED RULES (Intraday)
        # -------------------------------------------------
        if current_hour is not None:
            time_rules = self._apply_time_rules(current_hour)
            if time_rules.get("forbidden"):
                forbidden.extend(time_rules["forbidden"])
            if time_rules.get("hard_warning"):
                hard_warning = True
            if time_rules.get("reason"):
                reason_parts.append(time_rules["reason"])
        
        # -------------------------------------------------
        # 8. CONFIDENCE SCORE
        # -------------------------------------------------
        confidence = self._calculate_confidence(phase, iv_level, intraday_volatility)
        
        # -------------------------------------------------
        # 9. ENFORCEABLE SAFETY FLAG (CRITICAL)
        # -------------------------------------------------
        # Force no trade if:
        # 1. NO_TRADE is the ONLY allowed strategy, OR
        # 2. Hard warning is true and NO_TRADE is in allowed
        force_no_trade = (
            (allowed == ["NO_TRADE"]) or
            (hard_warning and "NO_TRADE" in allowed and len(allowed) == 1)
        )
        
        # Clean up duplicates and sort
        allowed = sorted(set(allowed))
        forbidden = sorted(set(forbidden))
        reason = " | ".join(reason_parts)
        
        return StrategyEligibility(
            allowed_strategies=allowed,
            forbidden_strategies=forbidden,
            expiry_phase=phase,
            confidence=round(confidence, 2),
            reason=reason,
            hard_warning=hard_warning,
            force_no_trade=force_no_trade
        )
    
    def _classify_expiry_phase(self, days_to_expiry: int, is_expiry_day: bool = None) -> str:
        """Classify expiry phase based on days remaining"""
        
        # Override for expiry day
        if is_expiry_day or days_to_expiry <= 0:
            return "EXPIRY_DAY"
        
        if days_to_expiry >= 10:
            return "EARLY"
        elif 4 <= days_to_expiry <= 9:
            return "MID"
        elif 1 <= days_to_expiry <= 3:
            return "LATE"
        else:
            return "EXPIRY_DAY"
    
    def _get_phase_rules(self, phase: str) -> Dict[str, Any]:
        """Get phase-specific rules"""
        
        rules = {
            "EARLY": {
                "allowed": ["DIRECTIONAL_BUY", "CALENDAR_SPREAD", "DIAGONAL_SPREAD"],
                "forbidden": ["NAKED_PREMIUM_SELLING", "AGGRESSIVE_THETA"],
                "reason": "Early expiry: time advantage, theta weak",
                "hard_warning": False
            },
            "MID": {
                "allowed": ["CREDIT_SPREAD", "RATIO_SPREAD", "CONTROLLED_DIRECTIONAL"],
                "forbidden": ["LONG_GAMMA_CHASING", "FULL_STRADDLE_BUY"],
                "reason": "Mid expiry: balance of theta and movement",
                "hard_warning": False
            },
            "LATE": {
                "allowed": ["THETA_DECAY", "IRON_CONDOR", "DEFINED_RISK_SELLING"],
                "forbidden": ["NAKED_OPTION_BUY", "BREAKOUT_CHASING"],
                "reason": "Late expiry: theta king, buyers punished",
                "hard_warning": False
            },
            "EXPIRY_DAY": {
                "allowed": ["NO_TRADE", "VERY_SMALL_SCALP"],
                "forbidden": ["OVERNIGHT", "FULL_SIZE_TRADES", "DIRECTIONAL_GUESSING"],
                "reason": "Expiry day: gamma chaos, survival priority",
                "hard_warning": True
            }
        }
        
        return rules.get(phase, rules["EXPIRY_DAY"])
    
    def _apply_iv_overrides(self, iv_level: float, allowed: List[str], 
                            forbidden: List[str], reasons: List[str]) -> Dict[str, Any]:
        """Apply IV-based overrides"""
        
        if iv_level < self.iv_low_threshold:
            if "AGGRESSIVE_SELLING" not in forbidden:
                forbidden.append("AGGRESSIVE_SELLING")
            reasons.append("Low IV: selling edge reduced")
        
        if iv_level > self.iv_high_threshold:
            if "NAKED_BUYING" not in forbidden:
                forbidden.append("NAKED_BUYING")
            reasons.append("High IV: buying overpriced premium")
        
        return {
            "allowed": allowed,
            "forbidden": forbidden,
            "reasons": reasons
        }
    
    def _apply_volatility_overrides(self, volatility: float, allowed: List[str],
                                     forbidden: List[str], reasons: List[str]) -> Dict[str, Any]:
        """Apply volatility-based overrides"""
        
        if volatility > self.volatility_threshold:
            if "SLOW_THETA_STRATEGY" not in forbidden:
                forbidden.append("SLOW_THETA_STRATEGY")
            reasons.append("High intraday volatility")
        
        return {
            "allowed": allowed,
            "forbidden": forbidden,
            "reasons": reasons
        }
    
    def _apply_time_rules(self, current_hour: int) -> Dict[str, Any]:
        """Apply time-based trading rules"""
        
        rules = {
            "forbidden": [],
            "hard_warning": False,
            "reason": None
        }
        
        # Last 30 minutes of trading (assuming market closes at 15:30)
        if current_hour >= 15:
            rules["forbidden"].append("NEW_POSITIONS")
            rules["hard_warning"] = True
            rules["reason"] = "Last hour - avoid new positions"
        
        # Opening volatility (first 15 minutes handled separately)
        elif current_hour < 10:
            rules["forbidden"].append("LARGE_POSITIONS")
            rules["reason"] = "Opening volatility - reduce size"
        
        return rules
    
    def _calculate_confidence(self, phase: str, iv_level: float, 
                             intraday_volatility: float) -> float:
        """Calculate confidence score for the eligibility decision"""
        
        confidence = 0.4  # Base confidence
        
        # Phase confidence boost
        if phase in ["LATE", "EXPIRY_DAY"]:
            confidence += 0.3
        elif phase == "MID":
            confidence += 0.2
        
        # IV confidence boost
        if iv_level > 0.25 or iv_level < 0.15:
            confidence += 0.2
        
        # Volatility confidence boost
        if intraday_volatility < 0.5:
            confidence += 0.1
        
        # Cap at 0.95
        return min(confidence, 0.95)
    
    def get_warning_message(self, eligibility: StrategyEligibility) -> str:
        """Generate user-friendly warning message"""
        
        if eligibility.force_no_trade:
            return f"""
🚫 TRADE BLOCKED - PSYCHOLOGY FIREWALL
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Phase: {eligibility.expiry_phase}
Reason: {eligibility.reason}
Confidence: {eligibility.confidence * 100:.0f}%

⚠️ DO NOT TRADE - System is protecting you from:
   - Wrong strategy for current expiry phase
   - High risk market conditions
   - Behavioral trading patterns

✅ Allowed actions: {', '.join(eligibility.allowed_strategies)}
❌ Forbidden: {', '.join(eligibility.forbidden_strategies[:5])}

Wait for better conditions.
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
"""
        elif eligibility.hard_warning:
            return f"""
⚠️ HARD WARNING - HIGH RISK
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Phase: {eligibility.expiry_phase}
Warning: {eligibility.reason}

Only proceed with extreme caution.
Recommended: {', '.join(eligibility.allowed_strategies)}
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
"""
        else:
            return None


# ===================== FACTORY FUNCTION =====================

def create_expiry_filter() -> ExpiryStrategyEligibilityFilter:
    """Factory function to create and return filter instance"""
    return ExpiryStrategyEligibilityFilter()


# ===================== CONVENIENCE FUNCTION =====================

def check_trade_eligibility(days_to_expiry: int, iv_level: float, 
                           intraday_volatility: float, 
                           market_trend_strength: float) -> Dict[str, Any]:
    """
    Quick eligibility check for trade
    
    Returns:
        Dictionary with eligibility decision
    """
    filter_obj = ExpiryStrategyEligibilityFilter()
    eligibility = filter_obj.evaluate(
        days_to_expiry=days_to_expiry,
        iv_level=iv_level,
        intraday_volatility=intraday_volatility,
        market_trend_strength=market_trend_strength
    )
    
    return {
        "can_trade": not eligibility.force_no_trade,
        "force_no_trade": eligibility.force_no_trade,
        "phase": eligibility.expiry_phase,
        "confidence": eligibility.confidence,
        "reason": eligibility.reason,
        "allowed_strategies": eligibility.allowed_strategies,
        "forbidden_strategies": eligibility.forbidden_strategies,
        "hard_warning": eligibility.hard_warning
    }