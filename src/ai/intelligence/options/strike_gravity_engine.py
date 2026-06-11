"""
STRIKE GRAVITY ENGINE - FLOW MAGNET V2.0
---------------------------------------
ROLE: Tracks where smart money is flowing
Purpose: Detect strike attraction zones for directional bias

UPGRADED:
- Strong gravity score calculation
- Migration tracking
- Directional flow detection
- Confidence boost for decision engines
- Opposite flow warning
"""

from typing import Dict, Any, List, Optional, Tuple
from dataclasses import dataclass
from enum import Enum
import logging
import math

logger = logging.getLogger(__name__)


class GravityStrength(Enum):
    """Strength of gravity pull"""
    WEAK = "WEAK"          # < 0.3
    MODERATE = "MODERATE"  # 0.3 - 0.5
    STRONG = "STRONG"      # 0.5 - 0.7
    VERY_STRONG = "VERY_STRONG"  # > 0.7


class FlowDirection(Enum):
    """Direction of smart money flow"""
    TOWARDS_CALL = "TOWARDS_CALL"
    TOWARDS_PUT = "TOWARDS_PUT"
    NEUTRAL = "NEUTRAL"
    CONFLICT = "CONFLICT"


@dataclass
class GravityAnalysis:
    """Complete gravity analysis result"""
    call_wall: float
    put_wall: float
    gravity_strike: float
    gravity_strength: float          # 0-1 score
    gravity_strength_category: GravityStrength
    flow_direction: FlowDirection
    call_oi_concentration: float     # % of total OI in calls
    put_oi_concentration: float      # % of total OI in puts
    call_oi_change: float            # OI change % (if available)
    put_oi_change: float             # OI change % (if available)
    migration_detected: bool
    migration_from: Optional[float]
    migration_to: Optional[float]
    smart_money_bias: str            # BULLISH / BEARISH / NEUTRAL
    gravity_zone_top: float          # Top of gravity zone
    gravity_zone_bottom: float       # Bottom of gravity zone
    confidence_boost: float          # 0-0.2 boost for decision engines
    warning: Optional[str]
    note: str


class StrikeGravityEngine:
    """
    Strike Gravity Engine - Tracks smart money flow
    UPGRADED: Strong gravity detection + decision integration
    """
    
    def __init__(self):
        self.version = "STRIKE_GRAVITY_ENGINE_V2.0"
        self._prev_analysis = {}  # Store previous analysis for migration detection
        
        # Thresholds for gravity strength
        self.STRENGTH_THRESHOLDS = {
            'VERY_STRONG': 0.7,
            'STRONG': 0.5,
            'MODERATE': 0.3,
            'WEAK': 0.0
        }
        
        # Concentration thresholds
        self.CONCENTRATION_THRESHOLDS = {
            'HIGH': 60,      # >60% concentration
            'MODERATE': 40,  # 40-60%
            'LOW': 20        # <20%
        }
        
        # Migration thresholds
        self.MIGRATION_THRESHOLD = 2  # Strike difference for migration detection
        
        print(f"\n{'='*50}")
        print(f"🌍 STRIKE GRAVITY ENGINE V2.0 INITIALIZED")
        print(f"   Version: {self.version}")
        print(f"   Gravity Strength: VERY_STRONG > 0.7 → Confidence +0.1")
        print(f"   Opposite Flow: Penalty -0.2 confidence")
        print(f"{'='*50}\n")
    
    def analyze(self, chain: List[Dict], spot: float, 
                previous_chain: Optional[List[Dict]] = None,
                current_oi_data: Optional[Dict] = None,
                previous_oi_data: Optional[Dict] = None) -> Dict[str, Any]:
        """
        Analyze strike gravity with strong decision integration
        Returns comprehensive gravity analysis with confidence boost
        """
        if not chain:
            return self._empty_result()
        
        # ==============================================================
        # 1. FIND STRONGEST STRIKES BY OI
        # ==============================================================
        strongest_call = max(chain, key=lambda x: x.get("call_oi", 0))
        strongest_put = max(chain, key=lambda x: x.get("put_oi", 0))
        
        call_wall = strongest_call.get("strike", 0)
        put_wall = strongest_put.get("strike", 0)
        call_oi = strongest_call.get("call_oi", 0)
        put_oi = strongest_put.get("put_oi", 0)
        
        # ==============================================================
        # 2. CALCULATE OI CONCENTRATION
        # ==============================================================
        total_oi = 0
        for item in chain:
            total_oi += item.get("call_oi", 0) + item.get("put_oi", 0)
        
        call_oi_concentration = (call_oi / total_oi * 100) if total_oi > 0 else 0
        put_oi_concentration = (put_oi / total_oi * 100) if total_oi > 0 else 0
        
        # ==============================================================
        # 3. CALCULATE OI CHANGE (IF AVAILABLE)
        # ==============================================================
        call_oi_change = 0
        put_oi_change = 0
        
        if previous_chain:
            prev_call = max(previous_chain, key=lambda x: x.get("call_oi", 0)) if previous_chain else None
            prev_put = max(previous_chain, key=lambda x: x.get("put_oi", 0)) if previous_chain else None
            
            if prev_call and prev_call.get("call_oi", 0) > 0:
                call_oi_change = ((call_oi - prev_call.get("call_oi", 0)) / prev_call.get("call_oi", 0)) * 100
            
            if prev_put and prev_put.get("put_oi", 0) > 0:
                put_oi_change = ((put_oi - prev_put.get("put_oi", 0)) / prev_put.get("put_oi", 0)) * 100
        
        # ==============================================================
        # 4. CALCULATE GRAVITY STRIKE
        # ==============================================================
        # Gravity pulls towards stronger wall
        gravity_strike = None
        if call_oi > put_oi:
            gravity_strike = call_wall
        else:
            gravity_strike = put_wall
        
        # ==============================================================
        # 5. CALCULATE GRAVITY STRENGTH
        # ==============================================================
        # Strength based on OI ratio and concentration
        oi_ratio = call_oi / put_oi if put_oi > 0 else 100
        
        # Base strength from OI dominance
        if oi_ratio > 2:
            strength = 0.8
        elif oi_ratio > 1.5:
            strength = 0.6
        elif oi_ratio > 1.2:
            strength = 0.4
        elif oi_ratio > 0.8:
            strength = 0.3
        elif oi_ratio > 0.5:
            strength = 0.2
        else:
            strength = 0.1
        
        # Adjust by concentration
        max_concentration = max(call_oi_concentration, put_oi_concentration)
        if max_concentration > self.CONCENTRATION_THRESHOLDS['HIGH']:
            strength += 0.2
        elif max_concentration > self.CONCENTRATION_THRESHOLDS['MODERATE']:
            strength += 0.1
        
        # Adjust by OI change (momentum)
        if call_oi_change > 10:
            strength += 0.1
        elif put_oi_change > 10:
            strength += 0.1
        
        strength = min(1.0, strength)
        
        # Determine strength category
        if strength >= self.STRENGTH_THRESHOLDS['VERY_STRONG']:
            strength_category = GravityStrength.VERY_STRONG
        elif strength >= self.STRENGTH_THRESHOLDS['STRONG']:
            strength_category = GravityStrength.STRONG
        elif strength >= self.STRENGTH_THRESHOLDS['MODERATE']:
            strength_category = GravityStrength.MODERATE
        else:
            strength_category = GravityStrength.WEAK
        
        # ==============================================================
        # 6. DETECT FLOW DIRECTION
        # ==============================================================
        flow_direction = FlowDirection.NEUTRAL
        
        if call_oi > put_oi * 1.2 and call_oi_change > 5:
            flow_direction = FlowDirection.TOWARDS_CALL
            smart_money_bias = "BULLISH"
        elif put_oi > call_oi * 1.2 and put_oi_change > 5:
            flow_direction = FlowDirection.TOWARDS_PUT
            smart_money_bias = "BEARISH"
        elif abs(call_oi - put_oi) / max(call_oi, put_oi) < 0.2:
            flow_direction = FlowDirection.NEUTRAL
            smart_money_bias = "NEUTRAL"
        else:
            flow_direction = FlowDirection.CONFLICT
            smart_money_bias = "CONFLICT"
        
        # ==============================================================
        # 7. DETECT MIGRATION
        # ==============================================================
        migration_detected = False
        migration_from = None
        migration_to = None
        
        if previous_chain and previous_oi_data:
            prev_call_wall = self._get_prev_call_wall(previous_chain)
            prev_put_wall = self._get_prev_put_wall(previous_chain)
            
            # Check if gravity shifted
            if abs(call_wall - prev_call_wall) > self.MIGRATION_THRESHOLD:
                migration_detected = True
                migration_from = prev_call_wall
                migration_to = call_wall
            elif abs(put_wall - prev_put_wall) > self.MIGRATION_THRESHOLD:
                migration_detected = True
                migration_from = prev_put_wall
                migration_to = put_wall
        
        # ==============================================================
        # 8. CALCULATE GRAVITY ZONE
        # ==============================================================
        # Gravity zone is ±1% around gravity strike
        gravity_zone_bottom = gravity_strike * 0.99 if gravity_strike else spot * 0.99
        gravity_zone_top = gravity_strike * 1.01 if gravity_strike else spot * 1.01
        
        # ==============================================================
        # 9. CALCULATE CONFIDENCE BOOST FOR DECISION ENGINES
        # ==============================================================
        confidence_boost = 0.0
        warning = None
        
        # 🔥 STRONG GRAVITY BOOST
        if strength_category == GravityStrength.VERY_STRONG:
            confidence_boost = 0.15
            logger.info(f"🌍 VERY STRONG gravity at {gravity_strike} → +0.15 confidence boost")
        elif strength_category == GravityStrength.STRONG:
            confidence_boost = 0.10
            logger.info(f"🌍 STRONG gravity at {gravity_strike} → +0.10 confidence boost")
        elif strength_category == GravityStrength.MODERATE:
            confidence_boost = 0.05
            logger.info(f"🌍 MODERATE gravity at {gravity_strike} → +0.05 confidence boost")
        
        # 🔥 MIGRATION DETECTION BOOST
        if migration_detected:
            confidence_boost += 0.05
            logger.info(f"🌍 Migration detected: {migration_from} → {migration_to} → +0.05 confidence boost")
        
        # 🔥 HIGH CONCENTRATION BOOST
        if call_oi_concentration > self.CONCENTRATION_THRESHOLDS['HIGH'] or put_oi_concentration > self.CONCENTRATION_THRESHOLDS['HIGH']:
            confidence_boost += 0.05
            logger.info(f"🌍 High concentration ({max(call_oi_concentration, put_oi_concentration):.0f}%) → +0.05 confidence boost")
        
        # Limit boost to 0.2
        confidence_boost = min(0.2, confidence_boost)
        
        # ==============================================================
        # 10. GENERATE NOTE
        # ==============================================================
        note = self._generate_note(gravity_strike, strength_category, flow_direction, 
                                   call_oi_concentration, put_oi_concentration,
                                   migration_detected)
        
        # ==============================================================
        # 11. RETURN COMPLETE ANALYSIS
        # ==============================================================
        result = {
            "call_wall": call_wall,
            "put_wall": put_wall,
            "gravity_strike": gravity_strike,
            "gravity_strength": round(strength, 3),
            "gravity_strength_category": strength_category.value,
            "flow_direction": flow_direction.value,
            "smart_money_bias": smart_money_bias,
            "call_oi_concentration": round(call_oi_concentration, 1),
            "put_oi_concentration": round(put_oi_concentration, 1),
            "call_oi_change": round(call_oi_change, 1),
            "put_oi_change": round(put_oi_change, 1),
            "migration_detected": migration_detected,
            "migration_from": migration_from,
            "migration_to": migration_to,
            "gravity_zone_top": round(gravity_zone_top, 2),
            "gravity_zone_bottom": round(gravity_zone_bottom, 2),
            "confidence_boost": confidence_boost,
            "warning": warning,
            "note": note,
            
            # 🔥 For decision engine integration
            "preferred_strike": gravity_strike,
            "gravity_aligned": flow_direction != FlowDirection.CONFLICT,
            "gravity_strength_raw": strength
        }
        
        # Store for next analysis
        self._prev_analysis[gravity_strike] = result
        
        return result
    
    def _empty_result(self) -> Dict[str, Any]:
        """Return empty result when no chain data"""
        return {
            "call_wall": 0,
            "put_wall": 0,
            "gravity_strike": 0,
            "gravity_strength": 0.0,
            "gravity_strength_category": GravityStrength.WEAK.value,
            "flow_direction": FlowDirection.NEUTRAL.value,
            "smart_money_bias": "NEUTRAL",
            "call_oi_concentration": 0,
            "put_oi_concentration": 0,
            "call_oi_change": 0,
            "put_oi_change": 0,
            "migration_detected": False,
            "migration_from": None,
            "migration_to": None,
            "gravity_zone_top": 0,
            "gravity_zone_bottom": 0,
            "confidence_boost": 0.0,
            "warning": "No chain data available",
            "note": "Insufficient data for gravity analysis",
            "preferred_strike": 0,
            "gravity_aligned": False,
            "gravity_strength_raw": 0.0
        }
    
    def _get_prev_call_wall(self, prev_chain: List[Dict]) -> float:
        """Get previous call wall"""
        if not prev_chain:
            return 0
        strongest_call = max(prev_chain, key=lambda x: x.get("call_oi", 0))
        return strongest_call.get("strike", 0)
    
    def _get_prev_put_wall(self, prev_chain: List[Dict]) -> float:
        """Get previous put wall"""
        if not prev_chain:
            return 0
        strongest_put = max(prev_chain, key=lambda x: x.get("put_oi", 0))
        return strongest_put.get("strike", 0)
    
    def _generate_note(self, gravity_strike: float, strength_category: GravityStrength,
                       flow_direction: FlowDirection, call_conc: float, put_conc: float,
                       migration_detected: bool) -> str:
        """Generate human-readable note"""
        note = f"Gravity at {gravity_strike} with {strength_category.value.lower()} pull"
        
        if flow_direction == FlowDirection.TOWARDS_CALL:
            note += f" | Smart money flowing towards calls ({call_conc:.0f}% concentration)"
        elif flow_direction == FlowDirection.TOWARDS_PUT:
            note += f" | Smart money flowing towards puts ({put_conc:.0f}% concentration)"
        elif flow_direction == FlowDirection.CONFLICT:
            note += " | Conflicting signals - call and put walls competing"
        
        if migration_detected:
            note += " | Active migration detected"
        
        return note
    
    # ======================================================================
    # 🔥 DECISION INTEGRATION METHODS
    # ======================================================================
    
    def get_confidence_adjustment(self, gravity_result: Dict[str, Any], 
                                  trade_direction: str) -> Tuple[float, str]:
        """
        🔥 Get confidence adjustment based on gravity
        Returns: (adjustment, reason)
        """
        if not gravity_result:
            return 0.0, "No gravity data"
        
        strength = gravity_result.get("gravity_strength", 0.0)
        flow_direction = gravity_result.get("flow_direction", "NEUTRAL")
        gravity_strike = gravity_result.get("gravity_strike", 0)
        smart_money_bias = gravity_result.get("smart_money_bias", "NEUTRAL")
        
        adjustment = 0.0
        reason = ""
        
        # 🔥 STRONG GRAVITY BOOST
        if strength >= self.STRENGTH_THRESHOLDS['VERY_STRONG']:
            adjustment += 0.1
            reason += f"Very strong gravity at {gravity_strike} (+0.10)"
        elif strength >= self.STRENGTH_THRESHOLDS['STRONG']:
            adjustment += 0.05
            reason += f"Strong gravity at {gravity_strike} (+0.05)"
        
        # 🔥 FLOW DIRECTION ALIGNMENT
        if trade_direction == "BULLISH" and flow_direction == FlowDirection.TOWARDS_CALL.value:
            adjustment += 0.05
            reason += " | Smart money aligned with trade (+0.05)"
        elif trade_direction == "BEARISH" and flow_direction == FlowDirection.TOWARDS_PUT.value:
            adjustment += 0.05
            reason += " | Smart money aligned with trade (+0.05)"
        elif trade_direction == "BULLISH" and flow_direction == FlowDirection.TOWARDS_PUT.value:
            adjustment -= 0.15
            reason += " ⚠️ Smart money flowing opposite to trade (-0.15)"
        elif trade_direction == "BEARISH" and flow_direction == FlowDirection.TOWARDS_CALL.value:
            adjustment -= 0.15
            reason += " ⚠️ Smart money flowing opposite to trade (-0.15)"
        
        # 🔥 CONFLICT WARNING
        if flow_direction == FlowDirection.CONFLICT.value:
            adjustment -= 0.10
            reason += " | Conflicting smart money signals (-0.10)"
        
        # Limit adjustment
        adjustment = max(-0.3, min(0.3, adjustment))
        
        return round(adjustment, 3), reason
    
    def get_preferred_strike(self, gravity_result: Dict[str, Any]) -> Optional[float]:
        """Get preferred strike based on gravity"""
        if not gravity_result:
            return None
        
        gravity_strike = gravity_result.get("gravity_strike")
        if gravity_strike and gravity_strike > 0:
            return gravity_strike
        return None
    
    def is_gravity_aligned(self, gravity_result: Dict[str, Any], 
                          strike: float, direction: str) -> Tuple[bool, str]:
        """Check if trade aligns with gravity"""
        if not gravity_result:
            return True, "No gravity data"
        
        gravity_strike = gravity_result.get("gravity_strike", 0)
        flow_direction = gravity_result.get("flow_direction", "NEUTRAL")
        smart_money_bias = gravity_result.get("smart_money_bias", "NEUTRAL")
        
        # Check strike alignment (within 1%)
        strike_aligned = abs(strike - gravity_strike) / gravity_strike < 0.01 if gravity_strike > 0 else True
        
        # Check direction alignment
        if direction == "BULLISH" and flow_direction == FlowDirection.TOWARDS_CALL.value:
            direction_aligned = True
            reason = f"Smart money flowing towards calls, aligning with bullish trade"
        elif direction == "BEARISH" and flow_direction == FlowDirection.TOWARDS_PUT.value:
            direction_aligned = True
            reason = f"Smart money flowing towards puts, aligning with bearish trade"
        elif flow_direction == FlowDirection.NEUTRAL.value:
            direction_aligned = True
            reason = "Smart money neutral, no conflict"
        else:
            direction_aligned = False
            reason = f"⚠️ Smart money flowing {flow_direction.lower()}, opposite to {direction} trade"
        
        aligned = strike_aligned and direction_aligned
        
        if not strike_aligned:
            reason = f"Strike {strike} not aligned with gravity at {gravity_strike}"
        
        return aligned, reason
    
    def get_gravity_zone(self, gravity_result: Dict[str, Any]) -> Tuple[float, float]:
        """Get gravity zone (support/resistance)"""
        if not gravity_result:
            return 0, 0
        
        return (gravity_result.get("gravity_zone_bottom", 0), 
                gravity_result.get("gravity_zone_top", 0))
    
    def get_stats(self) -> Dict[str, Any]:
        """Get engine statistics"""
        return {
            "version": self.version,
            "prev_analysis_count": len(self._prev_analysis),
            "strength_thresholds": self.STRENGTH_THRESHOLDS,
            "concentration_thresholds": self.CONCENTRATION_THRESHOLDS,
            "migration_threshold": self.MIGRATION_THRESHOLD
        }


# ============================================================================
# GLOBAL INSTANCE
# ============================================================================

strike_gravity_engine = StrikeGravityEngine()