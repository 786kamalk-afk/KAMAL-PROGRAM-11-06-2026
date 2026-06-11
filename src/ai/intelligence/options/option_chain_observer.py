"""
OPTION CHAIN OBSERVER - PATTERN DETECTOR V2.1
--------------------------------------------
ROLE: Observes live option chain behavior and detects patterns
Purpose: Identify market structure, build-ups, traps, and provide directional bias

UPGRADED:
- Pattern → Decision mapping (BULLISH/BEARISH bias)
- Confidence boost for decision engines
- Comprehensive pattern detection (CALL_BUILDUP, PUT_BUILDUP, etc.)
- Stronger trap detection with strength scoring
- OI analysis with momentum tracking
- 🔥 FIXED: Method name 'analyze' instead of 'observe' for consistency
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple
from enum import Enum
import numpy as np
import logging

logger = logging.getLogger(__name__)


class PatternType(Enum):
    """Types of chain patterns detected"""
    CALL_BUILDUP = "CALL_BUILDUP"           # Fresh call OI increase
    PUT_BUILDUP = "PUT_BUILDUP"             # Fresh put OI increase
    CALL_UNWIND = "CALL_UNWIND"             # Call OI decrease
    PUT_UNWIND = "PUT_UNWIND"               # Put OI decrease
    LONG_BUILDUP = "LONG_BUILDUP"           # Calls building, puts unwinding
    SHORT_BUILDUP = "SHORT_BUILDUP"         # Puts building, calls unwinding
    MIXED = "MIXED"                         # Both sides building/unwinding
    NEUTRAL = "NEUTRAL"                     # No clear pattern


class DirectionBias(Enum):
    """Directional bias from pattern detection"""
    STRONG_BULLISH = "STRONG_BULLISH"
    BULLISH = "BULLISH"
    SLIGHTLY_BULLISH = "SLIGHTLY_BULLISH"
    NEUTRAL = "NEUTRAL"
    SLIGHTLY_BEARISH = "SLIGHTLY_BEARISH"
    BEARISH = "BEARISH"
    STRONG_BEARISH = "STRONG_BEARISH"


class TrapRisk(Enum):
    """Trap risk levels"""
    NONE = "NONE"
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
    CRITICAL = "CRITICAL"


class ATMGravity(Enum):
    """ATM gravity direction"""
    PINNING = "PINNING"                     # Price pinned near ATM
    SHIFTING_UP = "SHIFTING_UP"             # Gravity pulling up
    SHIFTING_DOWN = "SHIFTING_DOWN"         # Gravity pulling down
    NEUTRAL = "NEUTRAL"                     # No strong gravity


@dataclass
class ChainObservation:
    """Complete chain observation result"""
    # Core metrics
    atm: float
    expiry: Optional[str] = None
    
    # OI analysis
    call_oi_chg_total: float = 0
    put_oi_chg_total: float = 0
    call_oi_chg_percent: float = 0
    put_oi_chg_percent: float = 0
    
    # Volume analysis
    call_vol_total: float = 0
    put_vol_total: float = 0
    vol_ratio: float = 0
    
    # Patterns
    pattern: PatternType = PatternType.NEUTRAL
    direction_bias: DirectionBias = DirectionBias.NEUTRAL
    atm_gravity: ATMGravity = ATMGravity.NEUTRAL
    dominant_side: str = "BALANCED"
    fresh_positions: bool = True
    oi_trend: str = "NEUTRAL"
    trap_risk: TrapRisk = TrapRisk.NONE
    
    # Liquidity
    liquidity_ok: bool = True
    avg_spread: float = 0
    
    # 🔥 NEW: For decision engines
    confidence_boost: float = 0.0           # 0-0.2 boost
    pattern_strength: float = 0.0           # 0-1 strength
    warning: Optional[str] = None
    note: str = ""
    
    # Raw data for reference
    raw_metrics: Dict = field(default_factory=dict)


class OptionChainObserver:
    """
    Observes live option chain behavior.
    UPGRADED: Pattern → Decision mapping with confidence boost
    🔥 FIXED: Main method is 'analyze()' for consistency
    """
    
    def __init__(self):
        self.version = "OPTION_CHAIN_OBSERVER_V2.1"
        
        # Thresholds for pattern detection
        self.THRESHOLDS = {
            'oi_change': {
                'STRONG': 15,           # >15% change
                'MODERATE': 8,          # >8% change
                'WEAK': 3               # >3% change
            },
            'vol_ratio': {
                'HIGH': 3.0,            # >3x volume to OI change
                'MEDIUM': 2.0,          # >2x
                'LOW': 1.0              # >1x
            },
            'spread': {
                'GOOD': 1.0,            # <1% spread
                'OK': 1.5,              # <1.5% spread
                'WIDE': 2.0,            # <2% spread
                'CRITICAL': 3.0         # >3% spread
            },
            'bias_strength': {
                'STRONG': 2.0,          # Ratio >2 for strong bias
                'MODERATE': 1.5,        # Ratio >1.5 for moderate
                'WEAK': 1.2             # Ratio >1.2 for weak
            }
        }
        
        # Confidence boost mapping
        self.CONFIDENCE_BOOST = {
            PatternType.LONG_BUILDUP: 0.12,
            PatternType.SHORT_BUILDUP: 0.12,
            PatternType.CALL_BUILDUP: 0.08,
            PatternType.PUT_BUILDUP: 0.08,
            PatternType.CALL_UNWIND: -0.05,
            PatternType.PUT_UNWIND: -0.05,
            PatternType.MIXED: 0.0,
            PatternType.NEUTRAL: 0.0
        }
        
        print(f"\n{'='*55}")
        print(f"🔍 OPTION CHAIN OBSERVER V2.1 INITIALIZED")
        print(f"   Version: {self.version}")
        print(f"   Pattern → Decision Mapping: LONG_BUILDUP → +0.12 confidence")
        print(f"   Trap Detection: Volume ratio >3x → CRITICAL")
        print(f"   🔥 Main method: analyze() (renamed from observe)")
        print(f"{'='*55}\n")
    
    def detect_atm(self, spot: float, step: int) -> float:
        """
        Detect the nearest ATM strike based on spot price and strike step.
        """
        atm = round(spot / step) * step
        return atm
    
    def _calculate_oi_change_percent(self, current_oi: float, change: float) -> float:
        """Calculate percentage change in OI"""
        if current_oi == 0:
            return 0
        return (change / current_oi) * 100 if current_oi > 0 else 0
    
    def _determine_pattern(self, call_oi_chg: float, put_oi_chg: float,
                          call_oi_pct: float, put_oi_pct: float) -> Tuple[PatternType, float]:
        """
        Determine pattern type and strength
        Returns: (pattern, strength)
        """
        strength = 0.0
        
        # Classify OI changes
        call_building = call_oi_chg > 0
        put_building = put_oi_chg > 0
        call_unwinding = call_oi_chg < 0
        put_unwinding = put_oi_chg < 0
        
        # Calculate strength based on percentage change
        if call_building:
            strength += min(abs(call_oi_pct) / 20, 0.5)  # Max 0.5 from calls
        if put_building:
            strength += min(abs(put_oi_pct) / 20, 0.5)  # Max 0.5 from puts
        
        # Determine pattern
        if call_building and put_unwinding:
            pattern = PatternType.LONG_BUILDUP
            strength = min(strength + 0.2, 1.0)  # Strong pattern
        elif put_building and call_unwinding:
            pattern = PatternType.SHORT_BUILDUP
            strength = min(strength + 0.2, 1.0)  # Strong pattern
        elif call_building and not put_building:
            pattern = PatternType.CALL_BUILDUP
        elif put_building and not call_building:
            pattern = PatternType.PUT_BUILDUP
        elif call_unwinding and not put_unwinding:
            pattern = PatternType.CALL_UNWIND
        elif put_unwinding and not call_unwinding:
            pattern = PatternType.PUT_UNWIND
        elif call_building and put_building:
            pattern = PatternType.MIXED
        elif call_unwinding and put_unwinding:
            pattern = PatternType.MIXED
        else:
            pattern = PatternType.NEUTRAL
        
        # Limit strength
        strength = min(1.0, strength)
        
        return pattern, strength
    
    def _determine_direction_bias(self, pattern: PatternType, strength: float,
                                   call_oi_chg: float, put_oi_chg: float,
                                   call_oi_pct: float, put_oi_pct: float) -> DirectionBias:
        """
        Map pattern to directional bias
        """
        # LONG BUILDUP = Strong bullish
        if pattern == PatternType.LONG_BUILDUP:
            if strength > 0.7:
                return DirectionBias.STRONG_BULLISH
            elif strength > 0.4:
                return DirectionBias.BULLISH
            else:
                return DirectionBias.SLIGHTLY_BULLISH
        
        # SHORT BUILDUP = Strong bearish
        elif pattern == PatternType.SHORT_BUILDUP:
            if strength > 0.7:
                return DirectionBias.STRONG_BEARISH
            elif strength > 0.4:
                return DirectionBias.BEARISH
            else:
                return DirectionBias.SLIGHTLY_BEARISH
        
        # CALL BUILDUP = Bullish
        elif pattern == PatternType.CALL_BUILDUP:
            if call_oi_pct > self.THRESHOLDS['oi_change']['STRONG']:
                return DirectionBias.BULLISH
            else:
                return DirectionBias.SLIGHTLY_BULLISH
        
        # PUT BUILDUP = Bearish
        elif pattern == PatternType.PUT_BUILDUP:
            if put_oi_pct > self.THRESHOLDS['oi_change']['STRONG']:
                return DirectionBias.BEARISH
            else:
                return DirectionBias.SLIGHTLY_BEARISH
        
        # Unwinding patterns = opposite bias
        elif pattern == PatternType.CALL_UNWIND:
            return DirectionBias.SLIGHTLY_BEARISH
        elif pattern == PatternType.PUT_UNWIND:
            return DirectionBias.SLIGHTLY_BULLISH
        
        # Mixed/Neutral
        else:
            return DirectionBias.NEUTRAL
    
    def _determine_trap_risk(self, vol_ratio: float, oi_trend: str, 
                             pattern: PatternType) -> Tuple[TrapRisk, str]:
        """
        Determine trap risk level with detailed reason
        """
        if vol_ratio > self.THRESHOLDS['vol_ratio']['HIGH'] and oi_trend == "MIXED":
            return TrapRisk.CRITICAL, f"Volume ratio {vol_ratio:.1f}x with mixed OI trend"
        elif vol_ratio > self.THRESHOLDS['vol_ratio']['HIGH']:
            return TrapRisk.HIGH, f"High volume ratio {vol_ratio:.1f}x"
        elif vol_ratio > self.THRESHOLDS['vol_ratio']['MEDIUM'] and pattern in [PatternType.MIXED, PatternType.NEUTRAL]:
            return TrapRisk.MEDIUM, f"Moderate volume ratio {vol_ratio:.1f}x with {pattern.value}"
        elif vol_ratio > self.THRESHOLDS['vol_ratio']['MEDIUM']:
            return TrapRisk.LOW, f"Moderate volume ratio {vol_ratio:.1f}x"
        else:
            return TrapRisk.NONE, ""
    
    def _determine_atm_gravity(self, dominant_side: str, call_oi_chg: float, 
                               put_oi_chg: float) -> ATMGravity:
        """
        Determine ATM gravity direction
        """
        if dominant_side == "CALL_WRITERS":
            return ATMGravity.PINNING
        elif dominant_side == "PUT_WRITERS":
            return ATMGravity.SHIFTING_UP
        elif call_oi_chg > 0 and put_oi_chg < 0:
            return ATMGravity.SHIFTING_UP
        elif call_oi_chg < 0 and put_oi_chg > 0:
            return ATMGravity.SHIFTING_DOWN
        else:
            return ATMGravity.NEUTRAL
    
    def _calculate_confidence_boost(self, pattern: PatternType, strength: float,
                                    trap_risk: TrapRisk, direction_bias: DirectionBias) -> float:
        """
        Calculate confidence boost for decision engines
        """
        boost = self.CONFIDENCE_BOOST.get(pattern, 0.0)
        
        # Adjust by pattern strength
        boost = boost * (0.5 + strength * 0.5)
        
        # Reduce boost if trap risk is high
        if trap_risk in [TrapRisk.HIGH, TrapRisk.CRITICAL]:
            boost -= 0.08
        elif trap_risk == TrapRisk.MEDIUM:
            boost -= 0.04
        
        # Extra boost for strong directional bias
        if direction_bias in [DirectionBias.STRONG_BULLISH, DirectionBias.STRONG_BEARISH]:
            boost += 0.05
        
        # Ensure boost within bounds
        boost = max(-0.15, min(0.2, boost))
        
        return round(boost, 3)
    
    def _generate_note(self, pattern: PatternType, direction_bias: DirectionBias,
                       trap_risk: TrapRisk, oi_trend: str, dominant_side: str) -> str:
        """
        Generate human-readable observation note
        """
        note = f"Pattern: {pattern.value}"
        
        if direction_bias != DirectionBias.NEUTRAL:
            note += f" | Direction: {direction_bias.value}"
        
        if trap_risk != TrapRisk.NONE:
            note += f" | Trap Risk: {trap_risk.value}"
        
        if oi_trend != "NEUTRAL":
            note += f" | OI Trend: {oi_trend}"
        
        if dominant_side != "BALANCED":
            note += f" | Dominant: {dominant_side}"
        
        return note
    
    # ======================================================================
    # 🔥 MAIN METHOD: analyze() - Renamed from observe()
    # ======================================================================
    
    def analyze(
        self,
        chain_data: List[Dict],      # Main input - renamed for clarity
        *,
        spot: float = None,
        symbol: str = None,
        strike_step: int = None,
        expiry: Optional[str] = None,
        # Legacy support for old callers
        chain: List[Dict] = None,
        **kwargs
    ) -> ChainObservation:
        """
        Analyze option chain and detect patterns.
        🔥 MAIN METHOD: Use analyze() - consistent naming across all modules
        
        Args:
            chain_data: List of option chain items
            spot: Current spot price (optional, will be auto-detected)
            symbol: Symbol name (for logging)
            strike_step: Strike interval (auto-detected if not provided)
            expiry: Expiry date string
        
        Returns:
            ChainObservation with all pattern detection results
        """
        # 🔥 Handle legacy parameter name 'chain'
        if chain_data is None and chain is not None:
            chain_data = chain
        
        if not chain_data:
            logger.warning("No chain data provided to analyze")
            if spot:
                return self._empty_observation(spot, expiry)
            return self._empty_observation(0, expiry)
        
        # Auto-detect spot if not provided
        if spot is None:
            # Try to find spot from chain data
            for item in chain_data:
                if "spot" in item:
                    spot = item.get("spot")
                    break
            # If still None, try to get from LTP
            if spot is None:
                for item in chain_data:
                    if item.get("ltp", 0) > 0:
                        spot = item.get("ltp")
                        break
        
        # Auto-detect strike_step if not provided
        if strike_step is None:
            if len(chain_data) >= 2:
                strikes = sorted([c.get("strike", 0) for c in chain_data if c.get("strike", 0) > 0])
                if len(strikes) >= 2:
                    strike_step = abs(strikes[1] - strikes[0])
            if strike_step is None or strike_step == 0:
                # Default based on symbol
                if symbol in ["NIFTY", "FINNIFTY"]:
                    strike_step = 50
                elif symbol == "BANKNIFTY":
                    strike_step = 100
                else:
                    strike_step = 50
        
        # If still no spot, cannot proceed
        if spot is None or spot <= 0:
            logger.warning(f"Cannot detect spot from chain data for {symbol}")
            return self._empty_observation(0, expiry)
        
        # Detect ATM
        atm = self.detect_atm(spot, strike_step)
        window = [c for c in chain_data if abs(c.get("strike", 0) - atm) <= 2 * strike_step]
        
        if not window:
            return self._empty_observation(atm, expiry)
        
        # ==============================================================
        # 1. AGGREGATE OI CHANGES
        # ==============================================================
        call_oi_chg = sum(c.get("call_oi_chg", c.get("ce_oi_change", 0)) for c in window)
        put_oi_chg = sum(c.get("put_oi_chg", c.get("pe_oi_change", 0)) for c in window)
        
        # Calculate current OI for percentage
        current_call_oi = sum(c.get("call_oi", c.get("ce_oi", 0)) for c in window)
        current_put_oi = sum(c.get("put_oi", c.get("pe_oi", 0)) for c in window)
        
        # Percentage changes
        call_oi_pct = self._calculate_oi_change_percent(current_call_oi, call_oi_chg)
        put_oi_pct = self._calculate_oi_change_percent(current_put_oi, put_oi_chg)
        
        # ==============================================================
        # 2. AGGREGATE VOLUME
        # ==============================================================
        call_vol = sum(c.get("call_vol", c.get("ce_vol", 0)) for c in window)
        put_vol = sum(c.get("put_vol", c.get("pe_vol", 0)) for c in window)
        total_vol = call_vol + put_vol
        
        # ==============================================================
        # 3. CALCULATE SPREAD
        # ==============================================================
        spreads = []
        for c in window:
            # Try different field names for spreads
            call_spread = c.get("call_bid_ask", c.get("ce_spread", 1.0))
            put_spread = c.get("put_bid_ask", c.get("pe_spread", 1.0))
            spreads.append(call_spread)
            spreads.append(put_spread)
        avg_spread = np.mean(spreads) if spreads else 1.0
        liquidity_ok = avg_spread < self.THRESHOLDS['spread']['OK']
        
        # ==============================================================
        # 4. DETERMINE DOMINANT SIDE
        # ==============================================================
        if call_oi_chg > put_oi_chg * self.THRESHOLDS['bias_strength']['WEAK']:
            dominant = "CALL_WRITERS"
        elif put_oi_chg > call_oi_chg * self.THRESHOLDS['bias_strength']['WEAK']:
            dominant = "PUT_WRITERS"
        else:
            dominant = "BALANCED"
        
        # ==============================================================
        # 5. DETERMINE OI TREND
        # ==============================================================
        if call_oi_chg > 0 and put_oi_chg > 0:
            oi_trend = "BUILDING"
            fresh = True
        elif call_oi_chg < 0 and put_oi_chg < 0:
            oi_trend = "UNWINDING"
            fresh = False
        else:
            oi_trend = "MIXED"
            fresh = True
        
        # ==============================================================
        # 6. DETERMINE PATTERN
        # ==============================================================
        pattern, pattern_strength = self._determine_pattern(
            call_oi_chg, put_oi_chg, call_oi_pct, put_oi_pct
        )
        
        # ==============================================================
        # 7. DETERMINE DIRECTION BIAS (Pattern → Decision mapping)
        # ==============================================================
        direction_bias = self._determine_direction_bias(
            pattern, pattern_strength, call_oi_chg, put_oi_chg, call_oi_pct, put_oi_pct
        )
        
        # ==============================================================
        # 8. DETERMINE ATM GRAVITY
        # ==============================================================
        atm_gravity = self._determine_atm_gravity(dominant, call_oi_chg, put_oi_chg)
        
        # ==============================================================
        # 9. DETERMINE VOLUME RATIO
        # ==============================================================
        total_oi_change = abs(call_oi_chg) + abs(put_oi_chg)
        vol_ratio = total_vol / max(total_oi_change, 1)
        
        # ==============================================================
        # 10. DETERMINE TRAP RISK
        # ==============================================================
        trap_risk, trap_reason = self._determine_trap_risk(vol_ratio, oi_trend, pattern)
        
        # ==============================================================
        # 11. CALCULATE CONFIDENCE BOOST
        # ==============================================================
        confidence_boost = self._calculate_confidence_boost(
            pattern, pattern_strength, trap_risk, direction_bias
        )
        
        # ==============================================================
        # 12. GENERATE WARNING
        # ==============================================================
        warning = None
        if trap_risk in [TrapRisk.HIGH, TrapRisk.CRITICAL]:
            warning = trap_reason
        elif not liquidity_ok:
            warning = f"Wide spreads ({avg_spread:.1f}%)"
        
        # ==============================================================
        # 13. GENERATE NOTE
        # ==============================================================
        note = self._generate_note(pattern, direction_bias, trap_risk, oi_trend, dominant)
        
        # ==============================================================
        # 14. BUILD RESULT
        # ==============================================================
        observation = ChainObservation(
            atm=atm,
            expiry=expiry,
            call_oi_chg_total=round(call_oi_chg, 2),
            put_oi_chg_total=round(put_oi_chg, 2),
            call_oi_chg_percent=round(call_oi_pct, 2),
            put_oi_chg_percent=round(put_oi_pct, 2),
            call_vol_total=round(call_vol, 2),
            put_vol_total=round(put_vol, 2),
            vol_ratio=round(vol_ratio, 2),
            pattern=pattern,
            direction_bias=direction_bias,
            atm_gravity=atm_gravity,
            dominant_side=dominant,
            fresh_positions=fresh,
            oi_trend=oi_trend,
            trap_risk=trap_risk,
            liquidity_ok=liquidity_ok,
            avg_spread=round(avg_spread, 2),
            confidence_boost=confidence_boost,
            pattern_strength=round(pattern_strength, 3),
            warning=warning,
            note=note,
            raw_metrics={
                "call_oi_chg": call_oi_chg,
                "put_oi_chg": put_oi_chg,
                "call_vol": call_vol,
                "put_vol": put_vol,
                "vol_ratio": vol_ratio,
                "window_size": len(window),
                "strike_step": strike_step,
                "atm": atm
            }
        )
        
        # Log observation
        symbol_str = f" for {symbol}" if symbol else ""
        logger.info(f"🔍 Chain Observer{symbol_str}: {pattern.value} | Bias: {direction_bias.value} | Boost: +{confidence_boost:.2f}")
        
        return observation
    
    # ======================================================================
    # 🔥 LEGACY METHOD: observe() - Kept for backward compatibility
    # ======================================================================
    
    def observe(
        self,
        *,
        spot: float,
        chain: List[Dict],
        strike_step: int,
        expiry: Optional[str] = None
    ) -> ChainObservation:
        """
        LEGACY METHOD: Calls analyze() internally.
        Kept for backward compatibility.
        """
        return self.analyze(
            chain_data=chain,
            spot=spot,
            strike_step=strike_step,
            expiry=expiry
        )
    
    def _empty_observation(self, atm: float, expiry: Optional[str] = None) -> ChainObservation:
        """Return empty observation when no chain data"""
        return ChainObservation(
            atm=atm,
            expiry=expiry,
            pattern=PatternType.NEUTRAL,
            direction_bias=DirectionBias.NEUTRAL,
            trap_risk=TrapRisk.NONE,
            confidence_boost=0.0,
            note="No chain data available for observation",
            warning="Insufficient chain data"
        )
    
    # ======================================================================
    # 🔥 DECISION INTEGRATION METHODS
    # ======================================================================
    
    def get_confidence_adjustment(self, observation: ChainObservation) -> Tuple[float, str]:
        """
        🔥 Get confidence adjustment based on chain observation
        Returns: (adjustment, reason)
        """
        if not observation:
            return 0.0, "No observation data"
        
        adjustment = observation.confidence_boost
        reason = f"Pattern: {observation.pattern.value} | Bias: {observation.direction_bias.value}"
        
        if observation.trap_risk in [TrapRisk.HIGH, TrapRisk.CRITICAL]:
            adjustment -= 0.08
            reason += f" | Trap risk: {observation.trap_risk.value}"
        
        if not observation.liquidity_ok:
            adjustment -= 0.05
            reason += f" | Poor liquidity (spread: {observation.avg_spread:.1f}%)"
        
        return adjustment, reason
    
    def get_direction_bias(self, observation: ChainObservation) -> Tuple[DirectionBias, float]:
        """
        Get directional bias and strength
        """
        if not observation:
            return DirectionBias.NEUTRAL, 0.0
        
        return observation.direction_bias, observation.pattern_strength
    
    def is_trap_detected(self, observation: ChainObservation) -> Tuple[bool, TrapRisk, str]:
        """
        Check if trap is detected
        """
        if not observation:
            return False, TrapRisk.NONE, "No data"
        
        if observation.trap_risk in [TrapRisk.HIGH, TrapRisk.CRITICAL]:
            return True, observation.trap_risk, observation.warning or "Trap detected"
        
        return False, observation.trap_risk, ""
    
    def get_build_up_strength(self, observation: ChainObservation) -> Tuple[float, float]:
        """
        Get build-up strength for calls and puts
        Returns: (call_strength, put_strength)
        """
        if not observation:
            return 0.0, 0.0
        
        call_strength = observation.call_oi_chg_percent / 20 if observation.call_oi_chg_percent > 0 else 0
        put_strength = observation.put_oi_chg_percent / 20 if observation.put_oi_chg_percent > 0 else 0
        
        return min(1.0, call_strength), min(1.0, put_strength)
    
    def get_stats(self) -> Dict[str, Any]:
        """Get observer statistics"""
        return {
            "version": self.version,
            "thresholds": self.THRESHOLDS,
            "confidence_boost_mapping": self.CONFIDENCE_BOOST
        }


# ============================================================================
# GLOBAL INSTANCE
# ============================================================================

chain_observer = OptionChainObserver()