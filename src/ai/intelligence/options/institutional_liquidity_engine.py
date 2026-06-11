"""
INSTITUTIONAL LIQUIDITY ENGINE - SMART MONEY TRACKER V2.0
-------------------------------------------------------
ROLE: Tracks where smart money is flowing
Purpose: Detect institutional activity, retail traps, and liquidity clusters

UPGRADED:
- Retail vs Smart money separation
- Confidence boost for decision engines
- Multi-factor liquidity scoring
- Trap detection with strength
- Volume-weighted analysis
"""

import numpy as np
from typing import Dict, Any, List, Optional, Tuple
from dataclasses import dataclass
from enum import Enum
import logging
from collections import deque

logger = logging.getLogger(__name__)


class LiquidityType(Enum):
    """Type of liquidity flow"""
    SMART_MONEY = "SMART_MONEY"      # Institutional / Professional
    RETAIL = "RETAIL"                # Retail / Small traders
    MIXED = "MIXED"                  # Both present
    NEUTRAL = "NEUTRAL"              # No clear signal


class TrapType(Enum):
    """Type of liquidity trap"""
    PUT_TRAP = "PUT_TRAP"            # OI heavy puts, but volume in calls
    CALL_TRAP = "CALL_TRAP"          # OI heavy calls, but volume in puts
    NO_TRAP = "NO_TRAP"              # No trap detected
    WEAK_TRAP = "WEAK_TRAP"          # Weak trap signal
    STRONG_TRAP = "STRONG_TRAP"      # Strong trap signal


@dataclass
class LiquidityAnalysis:
    """Complete liquidity analysis result"""
    pcr: float
    pcr_category: str                # BULLISH / BEARISH / NEUTRAL
    liquidity_pressure: float
    liquidity_score: float
    liquidity_type: LiquidityType
    liquidity_type_confidence: float  # 0-1 confidence in classification
    trap_signal: Optional[TrapType]
    trap_strength: float              # 0-1 strength of trap
    smart_money_bias: str             # BULLISH / BEARISH / NEUTRAL
    institutional_activity: float     # Score 0-1
    retail_activity: float            # Score 0-1
    volume_concentration: float       # % of volume at top strikes
    oi_concentration: float           # % of OI at top strikes
    absorption_levels: List[float]    # Strikes with high volume/oi
    confidence_boost: float           # 0-0.2 boost for decision engines
    warning: Optional[str]
    note: str


class InstitutionalLiquidityEngine:
    """
    Institutional Liquidity Engine - Tracks smart money
    UPGRADED: Strong retail vs smart money separation + confidence integration
    """
    
    def __init__(self, history_length: int = 20):
        self.version = "INSTITUTIONAL_LIQUIDITY_ENGINE_V2.0"
        self.history = deque(maxlen=history_length)
        
        # Thresholds for classification
        self.PCR_THRESHOLDS = {
            'VERY_BULLISH': 0.6,      # <0.6 → very bullish
            'BULLISH': 0.8,           # <0.8 → bullish
            'NEUTRAL_LOW': 0.9,       # 0.9-1.1 → neutral
            'NEUTRAL_HIGH': 1.1,
            'BEARISH': 1.2,           # >1.2 → bearish
            'VERY_BEARISH': 1.4       # >1.4 → very bearish
        }
        
        # Trap thresholds
        self.TRAP_THRESHOLDS = {
            'STRONG': 1.5,            # PCR > 1.5 for put trap
            'MODERATE': 1.2,          # PCR > 1.2 for moderate trap
            'VOLUME_RATIO': 1.3       # Volume ratio for trap confirmation
        }
        
        # Liquidity type thresholds
        self.LIQUIDITY_TYPE_THRESHOLDS = {
            'VOLUME_WEIGHT': 0.3,      # Volume weight for classification
            'OI_WEIGHT': 0.7,          # OI weight for classification
            'SMART_THRESHOLD': 0.6,    # >0.6 → smart money
            'RETAIL_THRESHOLD': 0.4    # <0.4 → retail
        }
        
        # Concentration thresholds
        self.CONCENTRATION_THRESHOLDS = {
            'HIGH': 60,                # >60% concentration
            'MODERATE': 40,            # 40-60%
            'LOW': 20                  # <20%
        }
        
        print(f"\n{'='*55}")
        print(f"💧 INSTITUTIONAL LIQUIDITY ENGINE V2.0 INITIALIZED")
        print(f"   Version: {self.version}")
        print(f"   Smart Money: PCR <0.6 or >1.4 + volume confirmation")
        print(f"   Retail: PCR 0.9-1.1 + low volume")
        print(f"   Confidence Boost: Smart Money +0.1, Retail -0.1")
        print(f"{'='*55}\n")
    
    def analyze(self, chain: List[Dict], spot: float, 
                previous_chain: Optional[List[Dict]] = None,
                order_book_data: Optional[Dict] = None) -> Dict[str, Any]:
        """
        Analyze liquidity with smart money separation
        Returns comprehensive liquidity analysis with confidence boost
        """
        if not chain:
            return self._empty_result()
        
        # ==============================================================
        # 1. AGGREGATE METRICS
        # ==============================================================
        total_call_oi = sum(x.get("call_oi", 0) for x in chain)
        total_put_oi = sum(x.get("put_oi", 0) for x in chain)
        
        call_volume = sum(x.get("call_vol", 0) for x in chain)
        put_volume = sum(x.get("put_vol", 0) for x in chain)
        
        # Handle missing volume fields
        if call_volume == 0:
            call_volume = sum(x.get("call_volume", 0) for x in chain)
        if put_volume == 0:
            put_volume = sum(x.get("put_volume", 0) for x in chain)
        
        total_volume = call_volume + put_volume
        
        # ==============================================================
        # 2. CALCULATE PCR
        # ==============================================================
        pcr = total_put_oi / total_call_oi if total_call_oi > 0 else 1.0
        
        # Determine PCR category
        if pcr < self.PCR_THRESHOLDS['VERY_BULLISH']:
            pcr_category = "VERY_BULLISH"
        elif pcr < self.PCR_THRESHOLDS['BULLISH']:
            pcr_category = "BULLISH"
        elif pcr < self.PCR_THRESHOLDS['NEUTRAL_LOW']:
            pcr_category = "SLIGHTLY_BULLISH"
        elif pcr <= self.PCR_THRESHOLDS['NEUTRAL_HIGH']:
            pcr_category = "NEUTRAL"
        elif pcr <= self.PCR_THRESHOLDS['BEARISH']:
            pcr_category = "SLIGHTLY_BEARISH"
        elif pcr <= self.PCR_THRESHOLDS['VERY_BEARISH']:
            pcr_category = "BEARISH"
        else:
            pcr_category = "VERY_BEARISH"
        
        # ==============================================================
        # 3. CALCULATE LIQUIDITY PRESSURE
        # ==============================================================
        liquidity_pressure = call_volume - put_volume
        liquidity_score = abs(liquidity_pressure) / (total_volume + 1)
        
        # ==============================================================
        # 4. DETECT TRAP WITH STRENGTH
        # ==============================================================
        trap_signal = None
        trap_strength = 0.0
        
        # Put Trap: High OI in puts, but volume in calls
        if pcr > self.TRAP_THRESHOLDS['MODERATE'] and call_volume > put_volume * self.TRAP_THRESHOLDS['VOLUME_RATIO']:
            trap_signal = TrapType.PUT_TRAP
            trap_strength = min(1.0, (pcr - 1.0) / 1.0)
            if pcr > self.TRAP_THRESHOLDS['STRONG']:
                trap_strength = min(1.0, trap_strength + 0.3)
        
        # Call Trap: High OI in calls, but volume in puts
        elif pcr < (1 / self.TRAP_THRESHOLDS['MODERATE']) and put_volume > call_volume * self.TRAP_THRESHOLDS['VOLUME_RATIO']:
            trap_signal = TrapType.CALL_TRAP
            trap_strength = min(1.0, (1.0 - pcr) / 0.5)
            if pcr < (1 / self.TRAP_THRESHOLDS['STRONG']):
                trap_strength = min(1.0, trap_strength + 0.3)
        
        # ==============================================================
        # 5. CALCULATE CONCENTRATION
        # ==============================================================
        # Find top 3 strikes by volume
        strikes_by_volume = sorted(chain, key=lambda x: x.get("call_vol", 0) + x.get("put_vol", 0), reverse=True)
        top_volume_strikes = [s.get("strike", 0) for s in strikes_by_volume[:3]]
        
        # Find top 3 strikes by OI
        strikes_by_oi = sorted(chain, key=lambda x: x.get("call_oi", 0) + x.get("put_oi", 0), reverse=True)
        top_oi_strikes = [s.get("strike", 0) for s in strikes_by_oi[:3]]
        
        # Volume concentration at top strike
        top_volume = strikes_by_volume[0].get("call_vol", 0) + strikes_by_volume[0].get("put_vol", 0) if strikes_by_volume else 0
        volume_concentration = (top_volume / total_volume * 100) if total_volume > 0 else 0
        
        # OI concentration at top strike
        top_oi = strikes_by_oi[0].get("call_oi", 0) + strikes_by_oi[0].get("put_oi", 0) if strikes_by_oi else 0
        oi_concentration = (top_oi / (total_call_oi + total_put_oi) * 100) if (total_call_oi + total_put_oi) > 0 else 0
        
        # Absorption levels (strikes with high OI)
        absorption_levels = top_oi_strikes
        
        # ==============================================================
        # 6. DETERMINE LIQUIDITY TYPE (SMART MONEY VS RETAIL)
        # ==============================================================
        # Smart money characteristics:
        # - High PCR deviation (bullish/bearish extremes)
        # - Volume confirmation with OI
        # - Concentration at specific strikes
        # - OI change > volume change
        
        smart_money_score = 0.0
        retail_score = 0.0
        
        # Factor 1: PCR deviation
        if pcr < self.PCR_THRESHOLDS['VERY_BULLISH'] or pcr > self.PCR_THRESHOLDS['VERY_BEARISH']:
            smart_money_score += 0.4
        elif pcr < self.PCR_THRESHOLDS['BULLISH'] or pcr > self.PCR_THRESHOLDS['BEARISH']:
            smart_money_score += 0.2
        else:
            retail_score += 0.2
        
        # Factor 2: Volume confirmation
        if trap_signal is not None:
            smart_money_score += 0.3
        else:
            retail_score += 0.2
        
        # Factor 3: Concentration
        if volume_concentration > self.CONCENTRATION_THRESHOLDS['HIGH'] or oi_concentration > self.CONCENTRATION_THRESHOLDS['HIGH']:
            smart_money_score += 0.2
        elif volume_concentration < self.CONCENTRATION_THRESHOLDS['LOW']:
            retail_score += 0.2
        
        # Factor 4: Volume-OI ratio analysis
        if total_volume > 0:
            vol_oi_ratio = total_volume / (total_call_oi + total_put_oi) if (total_call_oi + total_put_oi) > 0 else 0
            if vol_oi_ratio > 0.5:  # High volume relative to OI → retail
                retail_score += 0.2
            elif vol_oi_ratio < 0.1:  # Low volume relative to OI → institutional
                smart_money_score += 0.2
        
        # Determine liquidity type
        if smart_money_score > self.LIQUIDITY_TYPE_THRESHOLDS['SMART_THRESHOLD']:
            liquidity_type = LiquidityType.SMART_MONEY
            liquidity_type_confidence = smart_money_score
        elif retail_score > self.LIQUIDITY_TYPE_THRESHOLDS['RETAIL_THRESHOLD']:
            liquidity_type = LiquidityType.RETAIL
            liquidity_type_confidence = retail_score
        elif smart_money_score > 0.3 and retail_score > 0.3:
            liquidity_type = LiquidityType.MIXED
            liquidity_type_confidence = max(smart_money_score, retail_score)
        else:
            liquidity_type = LiquidityType.NEUTRAL
            liquidity_type_confidence = 0.5
        
        # ==============================================================
        # 7. DETERMINE SMART MONEY BIAS
        # ==============================================================
        smart_money_bias = "NEUTRAL"
        institutional_activity = smart_money_score
        retail_activity = retail_score
        
        if pcr < self.PCR_THRESHOLDS['VERY_BULLISH']:
            smart_money_bias = "VERY_BULLISH"
        elif pcr < self.PCR_THRESHOLDS['BULLISH']:
            smart_money_bias = "BULLISH"
        elif pcr > self.PCR_THRESHOLDS['VERY_BEARISH']:
            smart_money_bias = "VERY_BEARISH"
        elif pcr > self.PCR_THRESHOLDS['BEARISH']:
            smart_money_bias = "BEARISH"
        
        # ==============================================================
        # 8. CALCULATE CONFIDENCE BOOST FOR DECISION ENGINES
        # ==============================================================
        confidence_boost = 0.0
        warning = None
        
        # 🔥 SMART MONEY BOOST
        if liquidity_type == LiquidityType.SMART_MONEY:
            confidence_boost = 0.10
            logger.info(f"💧 SMART MONEY detected → +0.10 confidence boost")
            
            # Extra boost for strong trap signals
            if trap_signal is not None and trap_strength > 0.7:
                confidence_boost += 0.05
                logger.info(f"💧 Strong {trap_signal.value} → +0.05 extra boost")
        
        # 🔥 RETAIL PENALTY
        elif liquidity_type == LiquidityType.RETAIL:
            confidence_boost = -0.10
            warning = "Retail dominance - institutional confirmation missing"
            logger.info(f"💧 RETAIL dominance → -0.10 confidence penalty")
        
        # 🔥 MIXED - neutral
        elif liquidity_type == LiquidityType.MIXED:
            confidence_boost = 0.0
            logger.info(f"💧 Mixed liquidity → neutral")
        
        # Limit boost to 0.2
        confidence_boost = max(-0.2, min(0.2, confidence_boost))
        
        # ==============================================================
        # 9. GENERATE NOTE
        # ==============================================================
        note = self._generate_note(pcr, pcr_category, liquidity_type, trap_signal, 
                                   smart_money_bias, volume_concentration, oi_concentration)
        
        # ==============================================================
        # 10. STORE HISTORY
        # ==============================================================
        result = {
            "pcr": round(pcr, 2),
            "pcr_category": pcr_category,
            "liquidity_pressure": round(liquidity_pressure, 2),
            "liquidity_score": round(liquidity_score, 3),
            "liquidity_type": liquidity_type.value,
            "liquidity_type_confidence": round(liquidity_type_confidence, 2),
            "trap_signal": trap_signal.value if trap_signal else None,
            "trap_strength": round(trap_strength, 3),
            "smart_money_bias": smart_money_bias,
            "institutional_activity": round(institutional_activity, 2),
            "retail_activity": round(retail_activity, 2),
            "volume_concentration": round(volume_concentration, 1),
            "oi_concentration": round(oi_concentration, 1),
            "top_volume_strikes": top_volume_strikes,
            "top_oi_strikes": top_oi_strikes,
            "absorption_levels": absorption_levels,
            "confidence_boost": confidence_boost,
            "warning": warning,
            "note": note
        }
        
        self.history.append(result)
        
        return result
    
    def _empty_result(self) -> Dict[str, Any]:
        """Return empty result when no chain data"""
        return {
            "pcr": 1.0,
            "pcr_category": "NEUTRAL",
            "liquidity_pressure": 0,
            "liquidity_score": 0,
            "liquidity_type": LiquidityType.NEUTRAL.value,
            "liquidity_type_confidence": 0,
            "trap_signal": None,
            "trap_strength": 0,
            "smart_money_bias": "NEUTRAL",
            "institutional_activity": 0,
            "retail_activity": 0,
            "volume_concentration": 0,
            "oi_concentration": 0,
            "top_volume_strikes": [],
            "top_oi_strikes": [],
            "absorption_levels": [],
            "confidence_boost": 0.0,
            "warning": "No chain data available",
            "note": "Insufficient data for liquidity analysis"
        }
    
    def _generate_note(self, pcr: float, pcr_category: str, liquidity_type: LiquidityType,
                       trap_signal: Optional[TrapType], smart_money_bias: str,
                       volume_concentration: float, oi_concentration: float) -> str:
        """Generate human-readable note"""
        note = f"PCR: {pcr:.2f} ({pcr_category})"
        
        if liquidity_type == LiquidityType.SMART_MONEY:
            note += f" | Smart money active"
            if trap_signal:
                note += f" | {trap_signal.value} detected"
        elif liquidity_type == LiquidityType.RETAIL:
            note += " | Retail dominant"
        elif liquidity_type == LiquidityType.MIXED:
            note += " | Mixed liquidity"
        
        if smart_money_bias in ["VERY_BULLISH", "BULLISH"]:
            note += " | Smart money bullish"
        elif smart_money_bias in ["VERY_BEARISH", "BEARISH"]:
            note += " | Smart money bearish"
        
        if volume_concentration > 50:
            note += f" | High volume concentration ({volume_concentration:.0f}%)"
        
        return note
    
    # ======================================================================
    # 🔥 DECISION INTEGRATION METHODS
    # ======================================================================
    
    def get_confidence_adjustment(self, liquidity_result: Dict[str, Any],
                                  trade_direction: str) -> Tuple[float, str]:
        """
        🔥 Get confidence adjustment based on liquidity analysis
        Returns: (adjustment, reason)
        """
        if not liquidity_result:
            return 0.0, "No liquidity data"
        
        liquidity_type = liquidity_result.get("liquidity_type", "NEUTRAL")
        smart_money_bias = liquidity_result.get("smart_money_bias", "NEUTRAL")
        trap_signal = liquidity_result.get("trap_signal")
        trap_strength = liquidity_result.get("trap_strength", 0)
        
        adjustment = 0.0
        reason = ""
        
        # 🔥 SMART MONEY BOOST
        if liquidity_type == "SMART_MONEY":
            adjustment += 0.10
            reason += "Smart money active (+0.10)"
            
            # Extra boost for strong trap
            if trap_signal and trap_strength > 0.7:
                adjustment += 0.05
                reason += f" | Strong {trap_signal} (+0.05)"
        
        # 🔥 RETAIL PENALTY
        elif liquidity_type == "RETAIL":
            adjustment -= 0.10
            reason += "Retail dominance (-0.10)"
        
        # 🔥 TRAP WARNING
        if trap_signal and trap_strength > 0.5:
            adjustment -= 0.10
            reason += f" | {trap_signal} detected (-0.10)"
        
        # 🔥 DIRECTION ALIGNMENT
        if trade_direction == "BULLISH" and smart_money_bias in ["VERY_BULLISH", "BULLISH"]:
            adjustment += 0.05
            reason += " | Smart money aligned with bullish trade (+0.05)"
        elif trade_direction == "BEARISH" and smart_money_bias in ["VERY_BEARISH", "BEARISH"]:
            adjustment += 0.05
            reason += " | Smart money aligned with bearish trade (+0.05)"
        elif trade_direction == "BULLISH" and smart_money_bias in ["VERY_BEARISH", "BEARISH"]:
            adjustment -= 0.10
            reason += " ⚠️ Smart money opposite to bullish trade (-0.10)"
        elif trade_direction == "BEARISH" and smart_money_bias in ["VERY_BULLISH", "BULLISH"]:
            adjustment -= 0.10
            reason += " ⚠️ Smart money opposite to bearish trade (-0.10)"
        
        # Limit adjustment
        adjustment = max(-0.3, min(0.3, adjustment))
        
        return round(adjustment, 3), reason
    
    def is_smart_money_active(self, liquidity_result: Dict[str, Any]) -> Tuple[bool, str]:
        """Check if smart money is active"""
        if not liquidity_result:
            return False, "No liquidity data"
        
        liquidity_type = liquidity_result.get("liquidity_type", "NEUTRAL")
        institutional_activity = liquidity_result.get("institutional_activity", 0)
        
        if liquidity_type == "SMART_MONEY" and institutional_activity > 0.5:
            return True, f"Smart money active (score: {institutional_activity:.2f})"
        else:
            return False, f"Smart money not active (type: {liquidity_type})"
    
    def get_trap_warning(self, liquidity_result: Dict[str, Any]) -> Tuple[Optional[TrapType], float, str]:
        """Get trap warning if present"""
        if not liquidity_result:
            return None, 0, "No liquidity data"
        
        trap_signal = liquidity_result.get("trap_signal")
        trap_strength = liquidity_result.get("trap_strength", 0)
        
        if trap_signal:
            if trap_strength > 0.7:
                warning = f"STRONG {trap_signal} - avoid chasing"
            elif trap_strength > 0.4:
                warning = f"{trap_signal} detected - caution"
            else:
                warning = f"Weak {trap_signal} signal"
            return trap_signal, trap_strength, warning
        
        return None, 0, "No trap detected"
    
    def get_absorption_levels(self, liquidity_result: Dict[str, Any]) -> List[float]:
        """Get absorption levels (strikes with high institutional activity)"""
        if not liquidity_result:
            return []
        
        return liquidity_result.get("absorption_levels", [])
    
    def get_liquidity_score(self, liquidity_result: Dict[str, Any]) -> float:
        """Get overall liquidity score (0-1)"""
        if not liquidity_result:
            return 0
        
        return liquidity_result.get("liquidity_score", 0)
    
    def get_stats(self) -> Dict[str, Any]:
        """Get engine statistics"""
        smart_money_count = sum(1 for h in self.history if h.get("liquidity_type") == "SMART_MONEY")
        retail_count = sum(1 for h in self.history if h.get("liquidity_type") == "RETAIL")
        trap_count = sum(1 for h in self.history if h.get("trap_signal") is not None)
        
        return {
            "version": self.version,
            "history_length": len(self.history),
            "smart_money_detections": smart_money_count,
            "retail_detections": retail_count,
            "trap_detections": trap_count,
            "pcr_thresholds": self.PCR_THRESHOLDS,
            "trap_thresholds": self.TRAP_THRESHOLDS
        }


# ============================================================================
# GLOBAL INSTANCE
# ============================================================================

liquidity_engine = InstitutionalLiquidityEngine()