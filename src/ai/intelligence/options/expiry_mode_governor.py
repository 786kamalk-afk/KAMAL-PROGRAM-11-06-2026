"""
EXPIRY MODE GOVERNOR
-------------------
ROLE: Manages expiry day trading rules and restrictions
Ensures structural-only mode with proper capital protection
UPGRADED: IV percentile, volume/liquidity, time-of-day, execution mode
"""

from typing import Dict, Any, List, Optional
from dataclasses import dataclass
from datetime import datetime, time
import logging

logger = logging.getLogger(__name__)


@dataclass
class ExpiryDayRules:
    """Expiry day trading rules"""
    allowed_structures: List[str]
    blocked_structures: List[str]
    max_loss_percent: float
    position_size_multiplier: float
    requires_hedge: bool
    no_reentry: bool
    no_chasing: bool
    min_volume_threshold: int
    max_spread_percent: float
    execution_mode: str  # NORMAL / STRICT / ULTRA_STRICT


class ExpiryModeGovernor:
    """
    Governs expiry day trading behavior
    Implements professional desk rules for expiry day
    UPGRADED: IV percentile, volume/liquidity, time-of-day, execution mode
    """
    
    def __init__(self):
        self.rules = self._initialize_rules()
        
        # Time-of-day thresholds
        self.time_thresholds = {
            "early_session": time(9, 15),      # 9:15 AM
            "mid_session": time(10, 30),       # 10:30 AM
            "late_session": time(14, 30),      # 2:30 PM
            "danger_zone": time(15, 0),        # 3:00 PM
            "market_close": time(15, 30)       # 3:30 PM
        }
        
        # IV percentile thresholds
        self.iv_thresholds = {
            "very_high": 80,   # >80% → extreme caution
            "high": 70,        # >70% → strong theta edge
            "normal": 40,      # 20-70% → normal
            "low": 20,         # <20% → avoid selling
            "very_low": 10     # <10% → no selling
        }
        
        # Volume thresholds
        self.volume_thresholds = {
            "very_high": 100000,   # Very liquid
            "high": 50000,         # Liquid
            "normal": 25000,       # Normal
            "low": 10000,          # Low liquidity
            "very_low": 5000       # Illiquid - block
        }
        
        # Spread thresholds (as percentage of price)
        self.spread_thresholds = {
            "tight": 0.005,     # 0.5% - ideal
            "acceptable": 0.01, # 1% - acceptable
            "wide": 0.02,       # 2% - warning
            "dangerous": 0.05   # 5% - block
        }
        
        logger.info("ExpiryModeGovernor upgraded with IV percentile + volume + time-of-day integration")
    
    def _initialize_rules(self) -> Dict[str, ExpiryDayRules]:
        """Initialize expiry day trading rules with upgraded thresholds"""
        return {
            "EXPIRY_STRUCTURAL_ONLY": ExpiryDayRules(
                allowed_structures=[
                    "IRON_CONDOR_HEDGED",
                    "ATM_STRADDLE_HEDGE", 
                    "CALL_CREDIT_SPREAD",
                    "PUT_CREDIT_SPREAD",
                    "BUTTERFLY",
                    "CALENDAR_SPREAD"
                ],
                blocked_structures=[
                    "NAKED_CALL",
                    "NAKED_PUT", 
                    "FUTURES_DIRECT",
                    "CALL_BUY",
                    "PUT_BUY",
                    "STRADDLE",
                    "STRANGLE"
                ],
                max_loss_percent=0.5,  # 0.5% capital protection
                position_size_multiplier=0.5,  # 50% of normal size
                requires_hedge=True,
                no_reentry=True,
                no_chasing=True,
                min_volume_threshold=10000,  # Min 10k volume for expiry
                max_spread_percent=0.02,  # Max 2% spread
                execution_mode="STRICT"  # 🔥 PRO UPGRADE
            ),
            "EXPIRY_ULTRA_STRICT": ExpiryDayRules(
                allowed_structures=[
                    "IRON_CONDOR_HEDGED",
                    "BUTTERFLY"
                ],
                blocked_structures=[
                    "NAKED_CALL", "NAKED_PUT", "FUTURES_DIRECT",
                    "CALL_BUY", "PUT_BUY", "STRADDLE", "STRANGLE",
                    "CALL_CREDIT_SPREAD", "PUT_CREDIT_SPREAD",
                    "ATM_STRADDLE_HEDGE", "CALENDAR_SPREAD"
                ],
                max_loss_percent=0.3,  # 0.3% capital protection
                position_size_multiplier=0.3,  # 30% of normal size
                requires_hedge=True,
                no_reentry=True,
                no_chasing=True,
                min_volume_threshold=25000,  # Min 25k volume for ultra strict
                max_spread_percent=0.01,  # Max 1% spread
                execution_mode="ULTRA_STRICT"
            )
        }
    
    def _get_time_of_day_category(self, current_time: time) -> str:
        """
        Determine time-of-day category
        """
        if current_time < self.time_thresholds["early_session"]:
            return "PRE_OPEN"
        elif current_time < self.time_thresholds["mid_session"]:
            return "EARLY"
        elif current_time < self.time_thresholds["late_session"]:
            return "MID"
        elif current_time < self.time_thresholds["danger_zone"]:
            return "LATE"
        elif current_time < self.time_thresholds["market_close"]:
            return "DANGER_ZONE"
        else:
            return "CLOSED"
    
    def _get_iv_category(self, iv_percentile: float) -> str:
        """
        Get IV percentile category
        """
        if iv_percentile >= self.iv_thresholds["very_high"]:
            return "VERY_HIGH"
        elif iv_percentile >= self.iv_thresholds["high"]:
            return "HIGH"
        elif iv_percentile >= self.iv_thresholds["normal"]:
            return "NORMAL"
        elif iv_percentile >= self.iv_thresholds["low"]:
            return "LOW"
        else:
            return "VERY_LOW"
    
    def _get_volume_category(self, volume: int) -> str:
        """
        Get volume category
        """
        if volume >= self.volume_thresholds["very_high"]:
            return "VERY_HIGH"
        elif volume >= self.volume_thresholds["high"]:
            return "HIGH"
        elif volume >= self.volume_thresholds["normal"]:
            return "NORMAL"
        elif volume >= self.volume_thresholds["low"]:
            return "LOW"
        else:
            return "VERY_LOW"
    
    def _check_liquidity(
        self,
        volume: int,
        spread_percent: float,
        strike: float
    ) -> Dict[str, Any]:
        """
        Check if option has sufficient liquidity
        """
        volume_category = self._get_volume_category(volume)
        spread_category = "TIGHT" if spread_percent < self.spread_thresholds["tight"] else \
                          "ACCEPTABLE" if spread_percent < self.spread_thresholds["acceptable"] else \
                          "WIDE" if spread_percent < self.spread_thresholds["wide"] else \
                          "DANGEROUS"
        
        # Determine if tradable
        tradable = True
        reasons = []
        
        if volume < self.volume_thresholds["low"]:
            tradable = False
            reasons.append(f"Volume too low: {volume} (min {self.volume_thresholds['low']})")
        elif spread_percent > self.spread_thresholds["dangerous"]:
            tradable = False
            reasons.append(f"Spread too wide: {spread_percent:.2%} > {self.spread_thresholds['dangerous']:.2%}")
        
        return {
            "tradable": tradable,
            "reasons": reasons,
            "volume": volume,
            "volume_category": volume_category,
            "spread_percent": spread_percent,
            "spread_category": spread_category
        }
    
    def evaluate_expiry_context(
        self,
        days_to_expiry: int,
        pin_risk: float,
        iv_percentile: float,
        price_location: str,
        current_time: Optional[time] = None,
        volume: Optional[int] = None,
        spread_percent: Optional[float] = None,
        strike: Optional[float] = None
    ) -> Dict[str, Any]:
        """
        Evaluate if expiry structural mode should be activated
        UPGRADED: IV percentile adjustment, volume check, time-of-day
        """
        if current_time is None:
            current_time = datetime.now().time()
        
        time_category = self._get_time_of_day_category(current_time)
        iv_category = self._get_iv_category(iv_percentile)
        
        # Base confidence
        confidence = 0.7
        
        # Expiry day (D-0) always activates structural mode
        if days_to_expiry == 0:
            hunt_mode = "EXPIRY_STRUCTURAL_ONLY"
            reason = "Expiry day - Theta boss, Structure primary"
            confidence = 0.9
            
            # 🔥 PRO UPGRADE: IV percentile adjustment
            if iv_percentile > self.iv_thresholds["high"] and days_to_expiry == 0:
                confidence += 0.05  # strong theta edge
                reason += " + High IV (>70%) → Strong theta edge"
            
            if iv_percentile < self.iv_thresholds["low"]:
                confidence -= 0.1  # avoid selling blindly
                reason += " + Low IV (<20%) → Caution: avoid selling"
            
            if iv_percentile < self.iv_thresholds["very_low"]:
                confidence -= 0.15
                reason += " + Very low IV (<10%) → No selling"
                hunt_mode = "EXPIRY_ULTRA_STRICT"
            
            # Time-of-day adjustments
            if time_category == "EARLY":
                confidence += 0.05
                reason += " + Early session → Good for premium selling"
            elif time_category == "LATE":
                confidence -= 0.05
                reason += " + Late session → Increased volatility risk"
            elif time_category == "DANGER_ZONE":
                confidence -= 0.1
                reason += " + Danger zone (last 30 mins) → Extremely high risk"
                hunt_mode = "EXPIRY_ULTRA_STRICT"
            
            # Volume/liquidity check
            if volume and spread_percent and strike:
                liquidity_check = self._check_liquidity(volume, spread_percent, strike)
                if not liquidity_check["tradable"]:
                    confidence -= 0.2
                    reason += f" + Illiquid: {', '.join(liquidity_check['reasons'])}"
                    hunt_mode = "EXPIRY_ULTRA_STRICT"
        
        # Day before expiry (D-1) with high pin risk
        elif days_to_expiry == 1 and pin_risk > 0.6:
            hunt_mode = "EXPIRY_STRUCTURAL_ONLY"
            reason = "Pre-expiry with high pin risk"
            confidence = 0.7
            
            if iv_percentile > self.iv_thresholds["high"]:
                confidence += 0.05
                reason += " + High IV edge"
            
            if time_category == "DANGER_ZONE":
                confidence -= 0.1
                reason += " + Danger zone - skip"
        
        # Normal trading mode
        else:
            hunt_mode = "NORMAL"
            reason = "Normal trading conditions"
            confidence = 1.0
        
        # Get rules based on hunt_mode
        if hunt_mode == "EXPIRY_ULTRA_STRICT":
            rules = self.rules.get("EXPIRY_ULTRA_STRICT")
        else:
            rules = self.rules.get("EXPIRY_STRUCTURAL_ONLY")
        
        # Ensure confidence within bounds
        confidence = max(0.0, min(1.0, confidence))
        
        return {
            "hunt_mode": hunt_mode,
            "reason": reason,
            "rules": rules,
            "confidence": confidence,
            "execution_mode": rules.execution_mode if rules else "NORMAL",
            "time_category": time_category,
            "iv_category": iv_category,
            "iv_percentile": iv_percentile
        }
    
    def get_structure_recommendation(
        self,
        pin_risk: float,
        price_location: str,
        iv_percentile: float,
        current_time: Optional[time] = None
    ) -> Dict[str, Any]:
        """
        Get expiry day structure recommendation based on conditions
        UPGRADED: IV percentile and time-of-day influence
        """
        if current_time is None:
            current_time = datetime.now().time()
        
        time_category = self._get_time_of_day_category(current_time)
        iv_category = self._get_iv_category(iv_percentile)
        
        # Ultra strict mode (last 30 mins or very low IV)
        if time_category == "DANGER_ZONE" or iv_percentile < self.iv_thresholds["very_low"]:
            return {
                "preferred_play": "IRON_CONDOR_HEDGED",
                "reason": f"Danger zone + {iv_category} IV → Only ultra-hedged structures",
                "confidence": 0.6,
                "execution_mode": "ULTRA_STRICT"
            }
        
        # High pin-risk
        if pin_risk > 0.7:
            return {
                "preferred_play": "IRON_CONDOR_HEDGED",
                "reason": "High pin-risk → premium sell with hedge",
                "confidence": 0.85,
                "execution_mode": "STRICT"
            }
        elif pin_risk > 0.5:
            return {
                "preferred_play": "ATM_STRADDLE_HEDGE",
                "reason": "Moderate gravity → volatility capture",
                "confidence": 0.75,
                "execution_mode": "STRICT"
            }
        
        # Price location
        elif price_location == "AT_RESISTANCE":
            return {
                "preferred_play": "CALL_CREDIT_SPREAD",
                "reason": "Resistance + expiry decay",
                "confidence": 0.80,
                "execution_mode": "STRICT"
            }
        elif price_location == "AT_SUPPORT":
            return {
                "preferred_play": "PUT_CREDIT_SPREAD",
                "reason": "Support + expiry decay",
                "confidence": 0.80,
                "execution_mode": "STRICT"
            }
        
        # IV percentile
        elif iv_percentile < 30:
            return {
                "preferred_play": "CALENDAR_SPREAD",
                "reason": f"Low IV ({iv_percentile:.1f}) → calendar spread advantage",
                "confidence": 0.70,
                "execution_mode": "STRICT"
            }
        elif iv_percentile > 70:
            return {
                "preferred_play": "BUTTERFLY",
                "reason": f"High IV ({iv_percentile:.1f}) → premium sell opportunity",
                "confidence": 0.75,
                "execution_mode": "STRICT"
            }
        
        # Default
        else:
            return {
                "preferred_play": "BUTTERFLY",
                "reason": "Range-bound expiry play",
                "confidence": 0.65,
                "execution_mode": "STRICT"
            }
    
    def validate_trade(
        self,
        structure: str,
        hunt_mode: str,
        position_size_percent: float,
        volume: Optional[int] = None,
        spread_percent: Optional[float] = None,
        strike: Optional[float] = None,
        current_time: Optional[time] = None
    ) -> Dict[str, Any]:
        """
        Validate if trade complies with expiry rules
        UPGRADED: Volume/liquidity check, time-of-day check
        """
        validation = {
            "valid": True,
            "reasons": [],
            "adjustments": {},
            "execution_mode": "NORMAL"
        }
        
        if current_time is None:
            current_time = datetime.now().time()
        
        time_category = self._get_time_of_day_category(current_time)
        
        if hunt_mode not in ["EXPIRY_STRUCTURAL_ONLY", "EXPIRY_ULTRA_STRICT"]:
            validation["execution_mode"] = "NORMAL"
            return validation
        
        # Get expiry rules
        if hunt_mode == "EXPIRY_ULTRA_STRICT":
            rules = self.rules.get("EXPIRY_ULTRA_STRICT")
            validation["execution_mode"] = "ULTRA_STRICT"
        else:
            rules = self.rules.get("EXPIRY_STRUCTURAL_ONLY")
            validation["execution_mode"] = "STRICT"
        
        if not rules:
            validation["valid"] = False
            validation["reasons"].append("Expiry rules not found")
            return validation
        
        # Check if structure is allowed
        if structure not in rules.allowed_structures:
            validation["valid"] = False
            validation["reasons"].append(f"{structure} not allowed in {hunt_mode}")
            validation["reasons"].append(f"Allowed: {', '.join(rules.allowed_structures)}")
        
        # Check position size
        max_allowed = rules.max_loss_percent
        if position_size_percent > max_allowed:
            validation["adjustments"]["position_size"] = f"Reduce to {max_allowed:.1%}"
            validation["reasons"].append(f"Position size exceeds expiry limit of {max_allowed:.1%}")
        
        # 🔥 PRO UPGRADE: Volume/liquidity check
        if volume and spread_percent and strike:
            liquidity_check = self._check_liquidity(volume, spread_percent, strike)
            if not liquidity_check["tradable"]:
                validation["valid"] = False
                validation["reasons"].extend(liquidity_check["reasons"])
                validation["liquidity_check"] = liquidity_check
        
        # 🔥 PRO UPGRADE: Time-of-day check
        if time_category == "DANGER_ZONE":
            validation["reasons"].append("Danger zone (last 30 mins) - Ultra strict")
            validation["adjustments"]["position_size"] = f"Reduce to {rules.position_size_multiplier * position_size_percent:.2%}"
            if hunt_mode != "EXPIRY_ULTRA_STRICT":
                validation["valid"] = False
                validation["reasons"].append("Danger zone requires ULTRA_STRICT mode")
        
        # Apply multiplier
        if validation["valid"]:
            final_size = position_size_percent * rules.position_size_multiplier
            validation["adjustments"]["final_size"] = f"{final_size:.2%}"
            validation["final_position_size"] = final_size
        
        # Add expiry-specific flags
        validation["expiry_flags"] = {
            "no_reentry": rules.no_reentry,
            "no_chasing": rules.no_chasing,
            "requires_hedge": rules.requires_hedge,
            "single_shot_trade": True,
            "execution_mode": validation["execution_mode"],
            "time_category": time_category
        }
        
        return validation
    
    def generate_expiry_report(
        self,
        context: Dict[str, Any],
        decision: Dict[str, Any],
        volume: Optional[int] = None,
        spread_percent: Optional[float] = None
    ) -> Dict[str, Any]:
        """
        Generate comprehensive expiry day report
        UPGRADED: Includes IV, volume, spread, time-of-day
        """
        current_time = datetime.now().time()
        time_category = self._get_time_of_day_category(current_time)
        iv_percentile = context.get("iv_percentile", 50)
        iv_category = self._get_iv_category(iv_percentile)
        
        rules = self.rules.get(decision.get("hunt_mode", "EXPIRY_STRUCTURAL_ONLY"))
        
        return {
            "expiry_day": context.get("is_expiry_day", False),
            "days_to_expiry": context.get("days_to_expiry", 99),
            "pin_risk": context.get("pin_risk", 0.0),
            "iv_percentile": iv_percentile,
            "iv_category": iv_category,
            "time_of_day": current_time.strftime("%H:%M"),
            "time_category": time_category,
            "hunt_mode": decision.get("hunt_mode", "NORMAL"),
            "execution_mode": decision.get("execution_mode", "NORMAL"),
            "structure": decision.get("structure", "NO_TRADE"),
            "capital_protection": {
                "max_loss_percent": rules.max_loss_percent if rules else 0.5,
                "position_size_multiplier": rules.position_size_multiplier if rules else 0.5
            },
            "liquidity_requirements": {
                "min_volume": rules.min_volume_threshold if rules else 10000,
                "max_spread_percent": rules.max_spread_percent if rules else 0.02,
                "current_volume": volume,
                "current_spread": spread_percent
            },
            "behavior_rules": {
                "no_reentry": rules.no_reentry if rules else True,
                "no_chasing": rules.no_chasing if rules else True,
                "requires_hedge": rules.requires_hedge if rules else True
            },
            "philosophy": [
                "Expiry = Theta boss",
                "Direction secondary",
                "Structure primary", 
                "Hedge mandatory",
                "Calm > excitement",
                "IV percentile: >70% = strong edge, <20% = caution",
                "Danger zone (last 30 mins) = ULTRA_STRICT mode"
            ],
            "note": "Professional desk expiry strategy: Selective Structural Mode with IV and liquidity integration"
        }
    
    def can_trade_normal_mode(
        self,
        days_to_expiry: int,
        iv_percentile: float,
        current_time: Optional[time] = None
    ) -> bool:
        """
        Quick check if normal trading is allowed
        """
        if current_time is None:
            current_time = datetime.now().time()
        
        time_category = self._get_time_of_day_category(current_time)
        
        # Danger zone - no normal trading
        if time_category == "DANGER_ZONE":
            return False
        
        # Expiry day - no normal trading
        if days_to_expiry == 0:
            return False
        
        # Very low IV - caution
        if iv_percentile < self.iv_thresholds["very_low"]:
            return False
        
        return True


# ============================================================================
# GLOBAL INSTANCE
# ============================================================================

expiry_governor = ExpiryModeGovernor()