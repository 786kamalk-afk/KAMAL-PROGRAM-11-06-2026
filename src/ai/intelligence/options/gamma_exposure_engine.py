"""
🔥 GAMMA EXPOSURE ENGINE - MASTER INTELLIGENCE MODULE V3.0
===========================================================
📌 LOCATION: src/ai/intelligence/options/gamma_exposure_engine.py
📌 PURPOSE: Calculate and analyze Gamma Exposure (GEX) for market direction prediction
📌 AUTHORITY: Single source for all gamma calculations in the system

🔥 V3.0 NEW: IV + GAMMA COMBINED SIGNAL
   - GAMMA_SQUEEZE detection (High Gamma + High IV)
   - MEAN_REVERSION detection (High Gamma + Low IV)
   - TRENDING_VOLATILE detection (Low Gamma + High IV)
   - TRENDING_CALM detection (Low Gamma + Low IV)
   - IV Regime integration

🔥 V3.0 NEW: FULL DEBUG PRINTS
   - IV + Gamma signal clearly printed
   - Squeeze alerts with reasoning

🔥 CRITICAL FIXES APPLIED:
1. GEX enforcement in decision making
2. Pin strike blocking logic
3. Gamma walls merged with technical levels
4. Mean reversion vs trending bias
5. Confidence adjustment for MoneyBrain
6. gamma_summary method for simplified context injection
7. Output simplified form for MoneyBrain consumption
"""

import numpy as np
import pandas as pd
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple, Any, Union
from dataclasses import dataclass, field
from enum import Enum
import logging
from scipy import stats
from scipy.optimize import brentq
import math
import json
import os
from collections import defaultdict

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("GammaExposureEngine")


class OptionType(Enum):
    """Option type enumeration"""
    CALL = "CE"
    PUT = "PE"


class GammaRegime(Enum):
    """Market regimes based on gamma"""
    LONG_GAMMA_POSITIVE = "LONG_GAMMA_POSITIVE"
    LONG_GAMMA_NEGATIVE = "LONG_GAMMA_NEGATIVE"
    SHORT_GAMMA_POSITIVE = "SHORT_GAMMA_POSITIVE"
    SHORT_GAMMA_NEGATIVE = "SHORT_GAMMA_NEGATIVE"
    NEUTRAL = "NEUTRAL"
    FLIP_ZONE = "FLIP_ZONE"
    
    @property
    def is_high_gamma(self) -> bool:
        """Check if regime indicates high gamma (mean reversion)"""
        return self in [GammaRegime.LONG_GAMMA_POSITIVE, GammaRegime.LONG_GAMMA_NEGATIVE]
    
    @property
    def is_low_gamma(self) -> bool:
        """Check if regime indicates low gamma (trending)"""
        return self in [GammaRegime.SHORT_GAMMA_POSITIVE, GammaRegime.SHORT_GAMMA_NEGATIVE]
    
    @property
    def strategy_bias(self) -> str:
        """Get recommended strategy bias based on gamma regime"""
        if self.is_high_gamma:
            return "SELL_PREMIUM"
        elif self.is_low_gamma:
            return "BUY_PREMIUM"
        else:
            return "NEUTRAL"
    
    @property
    def simplified_name(self) -> str:
        """Get simplified regime name for context"""
        if self.is_high_gamma:
            return "HIGH_GAMMA"
        elif self.is_low_gamma:
            return "LOW_GAMMA"
        elif self == GammaRegime.FLIP_ZONE:
            return "FLIP_ZONE"
        else:
            return "NEUTRAL"


@dataclass
class GammaStrike:
    """Gamma data for a single strike"""
    strike: float
    ce_gamma: float = 0.0
    pe_gamma: float = 0.0
    net_gamma: float = 0.0
    ce_oi: int = 0
    pe_oi: int = 0
    ce_iv: float = 0.0
    pe_iv: float = 0.0
    distance_from_spot: float = 0.0
    gamma_concentration: float = 0.0
    call_gamma_exposure: float = 0.0
    put_gamma_exposure: float = 0.0
    net_gex: float = 0.0
    is_pin_strike: bool = False
    is_gamma_wall: bool = False
    
    def to_dict(self) -> Dict:
        return {
            'strike': self.strike,
            'ce_gamma': round(self.ce_gamma, 2),
            'pe_gamma': round(self.pe_gamma, 2),
            'net_gamma': round(self.net_gamma, 2),
            'ce_oi': self.ce_oi,
            'pe_oi': self.pe_oi,
            'ce_iv': round(self.ce_iv * 100, 2),
            'pe_iv': round(self.pe_iv * 100, 2),
            'distance': round(self.distance_from_spot, 2),
            'concentration': round(self.gamma_concentration * 100, 2),
            'call_gex': round(self.call_gamma_exposure, 2),
            'put_gex': round(self.put_gamma_exposure, 2),
            'net_gex': round(self.net_gex, 2),
            'is_pin': self.is_pin_strike,
            'is_wall': self.is_gamma_wall
        }


@dataclass
class GammaProfile:
    """Complete gamma profile for an underlying"""
    underlying: str
    timestamp: datetime
    spot_price: float
    total_gamma: float = 0.0
    total_call_gamma: float = 0.0
    total_put_gamma: float = 0.0
    net_gamma: float = 0.0
    total_gex: float = 0.0
    call_gex: float = 0.0
    put_gex: float = 0.0
    zero_gex_level: Optional[float] = None
    max_pain: Optional[float] = None
    pin_strikes: List[float] = field(default_factory=list)
    resistance_levels: List[float] = field(default_factory=list)
    support_levels: List[float] = field(default_factory=list)
    regime: GammaRegime = GammaRegime.NEUTRAL
    regime_confidence: float = 0.0
    strikes: Dict[float, GammaStrike] = field(default_factory=dict)
    gamma_ratio: float = 0.0
    vanna_impact: float = 0.0
    charm_impact: float = 0.0
    mean_reversion_strength: float = 0.0
    trending_strength: float = 0.0
    gamma_confidence_adjustment: float = 0.0
    
    # 🔥 NEW: IV integration fields
    iv: float = 12.0
    iv_regime: str = "NORMAL"
    iv_gamma_signal: str = "NEUTRAL"
    gamma_squeeze_alert: bool = False
    
    def to_dict(self) -> Dict:
        return {
            'underlying': self.underlying,
            'timestamp': self.timestamp.isoformat(),
            'spot_price': round(self.spot_price, 2),
            'total_gamma': round(self.total_gamma, 2),
            'total_call_gamma': round(self.total_call_gamma, 2),
            'total_put_gamma': round(self.total_put_gamma, 2),
            'net_gamma': round(self.net_gamma, 2),
            'total_gex': round(self.total_gex, 2),
            'call_gex': round(self.call_gex, 2),
            'put_gex': round(self.put_gex, 2),
            'zero_gex_level': round(self.zero_gex_level, 2) if self.zero_gex_level else None,
            'max_pain': round(self.max_pain, 2) if self.max_pain else None,
            'pin_strikes': self.pin_strikes,
            'resistance_levels': self.resistance_levels,
            'support_levels': self.support_levels,
            'regime': self.regime.value,
            'regime_confidence': round(self.regime_confidence, 2),
            'gamma_ratio': round(self.gamma_ratio, 2),
            'vanna_impact': round(self.vanna_impact, 2),
            'charm_impact': round(self.charm_impact, 2),
            'mean_reversion_strength': round(self.mean_reversion_strength, 3),
            'trending_strength': round(self.trending_strength, 3),
            'gamma_confidence_adjustment': round(self.gamma_confidence_adjustment, 3),
            'strategy_bias': self.regime.strategy_bias,
            'iv': round(self.iv, 1),
            'iv_regime': self.iv_regime,
            'iv_gamma_signal': self.iv_gamma_signal,
            'gamma_squeeze_alert': self.gamma_squeeze_alert
        }
    
    # ==========================================================================
    # 🔥🔥🔥 IV + GAMMA COMBINED SIGNAL (NEW)
    # ==========================================================================
    
    def get_iv_gamma_signal(self) -> str:
        """
        🔥 NEW: Combined IV + Gamma signal
        
        Returns:
            - GAMMA_SQUEEZE: High Gamma + High IV (explosive moves possible)
            - MEAN_REVERSION: High Gamma + Low IV (range bound)
            - TRENDING_VOLATILE: Low Gamma + High IV (trending with volatility)
            - TRENDING_CALM: Low Gamma + Low IV (calm trending)
            - NEUTRAL: No clear signal
        """
        is_high_gamma = self.regime.is_high_gamma
        is_high_iv = self.iv_regime in ["HIGH", "EXTREME", "ELEVATED"]
        is_low_iv = self.iv_regime in ["LOW", "VERY_LOW"]
        
        if is_high_gamma and is_high_iv:
            return "GAMMA_SQUEEZE"
        elif is_high_gamma and is_low_iv:
            return "MEAN_REVERSION"
        elif not is_high_gamma and is_high_iv:
            return "TRENDING_VOLATILE"
        elif not is_high_gamma and is_low_iv:
            return "TRENDING_CALM"
        else:
            return "NEUTRAL"
    
    def check_gamma_squeeze(self) -> bool:
        """Check if gamma squeeze conditions are met"""
        return self.get_iv_gamma_signal() == "GAMMA_SQUEEZE"
    
    def get_gamma_summary(self) -> Dict[str, Any]:
        """
        Get simplified gamma summary with IV integration
        """
        iv_gamma_signal = self.get_iv_gamma_signal()
        gamma_squeeze = self.check_gamma_squeeze()
        
        return {
            # Core regime info
            "regime": self.regime.simplified_name,
            "regime_full": self.regime.name,
            "bias": self.regime.strategy_bias,
            "confidence": round(self.regime_confidence, 3),
            
            # Decision metrics
            "mean_reversion_strength": round(self.mean_reversion_strength, 3),
            "trending_strength": round(self.trending_strength, 3),
            "gamma_confidence_adjustment": round(self.gamma_confidence_adjustment, 3),
            
            # 🔥 NEW: IV + Gamma combined
            "iv": round(self.iv, 1),
            "iv_regime": self.iv_regime,
            "iv_gamma_signal": iv_gamma_signal,
            "gamma_squeeze_alert": gamma_squeeze,
            
            # Key levels
            "zero_gex_level": round(self.zero_gex_level, 2) if self.zero_gex_level else None,
            "max_pain": round(self.max_pain, 2) if self.max_pain else None,
            "pin_strikes": self.pin_strikes[:5] if self.pin_strikes else [],
            "resistance_levels": self.resistance_levels[:5] if self.resistance_levels else [],
            "support_levels": self.support_levels[:5] if self.support_levels else [],
            
            # Flags
            "is_high_gamma": self.regime.is_high_gamma,
            "is_low_gamma": self.regime.is_low_gamma,
            "is_flip_zone": self.regime == GammaRegime.FLIP_ZONE,
            "has_pin_strike": len(self.pin_strikes) > 0,
            
            # Strategy recommendation
            "recommended_strategy": self.regime.strategy_bias,
            "mean_reversion_expected": self.regime.is_high_gamma,
            "trending_expected": self.regime.is_low_gamma,
            
            # GEX values
            "total_gex": round(self.total_gex, 2),
            "call_gex": round(self.call_gex, 2),
            "put_gex": round(self.put_gex, 2),
            "gamma_ratio": round(self.gamma_ratio, 3),
            
            # Timestamp
            "timestamp": self.timestamp.isoformat()
        }
    
    def get_quick_summary(self) -> Dict[str, Any]:
        """Get ultra-simplified summary for quick decision making"""
        return {
            "regime": self.regime.simplified_name,
            "bias": self.regime.strategy_bias,
            "adjustment": round(self.gamma_confidence_adjustment, 3),
            "has_pin": len(self.pin_strikes) > 0,
            "near_pin": False,
            "mean_reversion": self.regime.is_high_gamma,
            "trending": self.regime.is_low_gamma,
            "iv_gamma_signal": self.get_iv_gamma_signal(),
            "gamma_squeeze": self.check_gamma_squeeze()
        }


class GammaExposureEngine:
    """
    🎯 GAMMA EXPOSURE ENGINE - MASTER INTELLIGENCE MODULE V3.0
    
    🔥 NEW FEATURES:
    - IV + Gamma combined signal (GAMMA_SQUEEZE, MEAN_REVERSION, etc.)
    - Gamma squeeze detection (High Gamma + High IV)
    - IV Regime integration
    - Full debug prints for IV + Gamma analysis
    - Gamma regime enforcement in decision making
    - Pin strike blocking logic
    - Gamma walls merged with technical levels
    - Confidence adjustment for MoneyBrain
    """
    
    def __init__(self, config: Dict = None):
        self.config = {
            'risk_free_rate': 0.05,
            'lot_size': 75,
            'contract_multiplier': 1,
            'gex_threshold': 10_000_000,
            'pin_strike_threshold': 0.15,
            'gamma_wall_threshold': 2.0,
            'regime_confidence_threshold': 0.7,
            'cache_size': 100,
            'enable_vanna': True,
            'enable_charm': True,
            'use_spot_for_iv': True,
            'days_to_expiry': 30,
            'min_oi_for_analysis': 100,
            'pin_strike_distance_pct': 0.005,
            'gamma_wall_boost': 0.05,
            'mean_reversion_penalty': -0.10,
            'trending_boost': 0.10,
            'flip_zone_penalty': -0.15,
            # 🔥 NEW: IV + Gamma thresholds
            'gamma_squeeze_iv_threshold': 20.0,  # IV > 20% for squeeze
            'low_iv_threshold': 12.0            # IV < 12% for low IV
        }
        
        if config:
            self.config.update(config)
        
        # Cache for gamma profiles
        self.profile_cache: Dict[str, List[GammaProfile]] = defaultdict(list)
        self.historical_data: Dict[str, List[Dict]] = defaultdict(list)
        self.flip_alerts: List[Dict] = []
        
        print(f"\n{'='*80}")
        print(f"🚀 GAMMA EXPOSURE ENGINE V3.0 INITIALIZED")
        print(f"{'='*80}")
        print(f"   🔥 IV + GAMMA COMBINED SIGNAL ACTIVE")
        print(f"   📊 Signals: GAMMA_SQUEEZE, MEAN_REVERSION, TRENDING_VOLATILE, TRENDING_CALM")
        print(f"   📊 Gamma Squeeze Threshold: IV > {self.config['gamma_squeeze_iv_threshold']}%")
        print(f"   📊 Low IV Threshold: IV < {self.config['low_iv_threshold']}%")
        print(f"   Config: {self.config}")
        print(f"{'='*80}\n")
    
    # =================================================================
    # 🔥 NEW: GAMMA SUMMARY WITH IV INTEGRATION
    # =================================================================
    
    def gamma_summary(self, chain: List[Dict], spot: float, underlying: str = None,
                     days_to_expiry: float = None, technical_levels: Dict = None,
                     iv: float = None, iv_regime: str = None) -> Dict[str, Any]:
        """
        🔥 MAIN ENTRY POINT FOR CONTEXT INJECTION (V3.0)
        Generate simplified gamma summary with IV integration
        
        Args:
            chain: Option chain data
            spot: Current spot price
            underlying: Underlying symbol
            days_to_expiry: Days to expiry
            technical_levels: Technical levels for merging
            iv: Implied volatility (NEW)
            iv_regime: IV regime (NEW)
            
        Returns:
            Simplified gamma summary dict with IV + Gamma signal
        """
        print(f"\n   {'─'*50}")
        print(f"   📊 GAMMA ENGINE V3.0 - GENERATING SUMMARY")
        print(f"   {'─'*50}")
        print(f"      Underlying: {underlying or 'UNKNOWN'}")
        print(f"      Spot: ₹{spot:.2f}")
        print(f"      IV: {iv:.1f}%" if iv else "      IV: N/A")
        print(f"      IV Regime: {iv_regime or 'N/A'}")
        
        if not chain or len(chain) == 0:
            logger.warning("No chain data provided for gamma_summary")
            return self._empty_gamma_summary()
        
        if underlying is None:
            underlying = "UNKNOWN"
        
        try:
            # Generate full profile with IV
            profile = self.generate_gamma_profile(
                underlying=underlying,
                spot_price=spot,
                option_chain=chain,
                days_to_expiry=days_to_expiry,
                technical_levels=technical_levels,
                iv=iv,
                iv_regime=iv_regime
            )
            
            # Get summary
            summary = profile.get_gamma_summary()
            
            # Print IV + Gamma signal
            print(f"\n   {'─'*50}")
            print(f"   🎯 IV + GAMMA COMBINED ANALYSIS")
            print(f"   {'─'*50}")
            print(f"      Gamma Regime: {profile.regime.simplified_name}")
            print(f"      IV Regime: {profile.iv_regime}")
            print(f"      🔥 SIGNAL: {profile.iv_gamma_signal}")
            
            if profile.gamma_squeeze_alert:
                print(f"      🚨🚨🚨 GAMMA SQUEEZE ALERT! Explosive moves possible!")
                summary["block_reason"] = f"GAMMA_SQUEEZE: High Gamma + High IV"
            elif profile.iv_gamma_signal == "MEAN_REVERSION":
                print(f"      📊 Mean Reversion Expected - Range bound market")
            elif profile.iv_gamma_signal == "TRENDING_VOLATILE":
                print(f"      📈 Trending with High Volatility")
            elif profile.iv_gamma_signal == "TRENDING_CALM":
                print(f"      📈 Calm Trending")
            
            print(f"      Confidence Adjustment: {profile.gamma_confidence_adjustment:+.3f}")
            print(f"   {'─'*50}\n")
            
            # Check pin strike
            if profile.pin_strikes:
                should_block, nearest_pin = self.check_pin_strike_block(spot, profile.pin_strikes)
                summary["near_pin_strike"] = should_block
                summary["nearest_pin_strike"] = nearest_pin
                if should_block:
                    summary["block_reason"] = summary.get("block_reason", "") + f" Near pin strike {nearest_pin}"
                    logger.info(f"   🚨 Pin strike detected: {nearest_pin} - BLOCK recommended")
            else:
                summary["near_pin_strike"] = False
                summary["nearest_pin_strike"] = None
            
            logger.info(f"✅ Gamma summary: regime={summary['regime']}, signal={summary['iv_gamma_signal']}")
            return summary
            
        except Exception as e:
            logger.error(f"Error generating gamma summary: {e}")
            import traceback
            traceback.print_exc()
            return self._empty_gamma_summary()
    
    def _empty_gamma_summary(self) -> Dict[str, Any]:
        """Return empty gamma summary when data unavailable"""
        return {
            "regime": "NEUTRAL",
            "regime_full": "NEUTRAL",
            "bias": "NEUTRAL",
            "confidence": 0.5,
            "mean_reversion_strength": 0.5,
            "trending_strength": 0.5,
            "gamma_confidence_adjustment": 0.0,
            "iv": 12.0,
            "iv_regime": "NORMAL",
            "iv_gamma_signal": "NEUTRAL",
            "gamma_squeeze_alert": False,
            "zero_gex_level": None,
            "max_pain": None,
            "pin_strikes": [],
            "resistance_levels": [],
            "support_levels": [],
            "is_high_gamma": False,
            "is_low_gamma": False,
            "is_flip_zone": False,
            "has_pin_strike": False,
            "near_pin_strike": False,
            "nearest_pin_strike": None,
            "recommended_strategy": "NEUTRAL",
            "mean_reversion_expected": False,
            "trending_expected": False,
            "total_gex": 0.0,
            "call_gex": 0.0,
            "put_gex": 0.0,
            "gamma_ratio": 0.0,
            "timestamp": datetime.now().isoformat()
        }
    
    # =================================================================
    # 1️⃣ CORE GREEK CALCULATIONS (Black-Scholes)
    # =================================================================
    
    def _calculate_d1(self, S: float, K: float, T: float, r: float, sigma: float) -> float:
        if T <= 0 or sigma <= 0:
            return 0.0
        return (math.log(S / K) + (r + 0.5 * sigma ** 2) * T) / (sigma * math.sqrt(T))
    
    def _calculate_d2(self, d1: float, sigma: float, T: float) -> float:
        return d1 - sigma * math.sqrt(T)
    
    def _normal_pdf(self, x: float) -> float:
        return math.exp(-x * x / 2.0) / math.sqrt(2.0 * math.pi)
    
    def _normal_cdf(self, x: float) -> float:
        return (1.0 + math.erf(x / math.sqrt(2.0))) / 2.0
    
    def calculate_gamma(self, S: float, K: float, T: float, r: float, sigma: float,
                       option_type: OptionType = None) -> float:
        if T <= 0 or sigma <= 0 or S <= 0:
            return 0.0
        d1 = self._calculate_d1(S, K, T, r, sigma)
        nd1 = self._normal_pdf(d1)
        return nd1 / (S * sigma * math.sqrt(T))
    
    def calculate_gamma_exposure(self, S: float, K: float, T: float, r: float,
                                sigma: float, oi: int, lot_size: int = 75,
                                multiplier: float = 1.0) -> float:
        gamma = self.calculate_gamma(S, K, T, r, sigma)
        return gamma * oi * lot_size * S * multiplier
    
    # =================================================================
    # 2️⃣ GAMMA PROFILE GENERATION (WITH IV INTEGRATION)
    # =================================================================
    
    def generate_gamma_profile(self, underlying: str, spot_price: float,
                              option_chain: List[Dict],
                              days_to_expiry: Optional[float] = None,
                              technical_levels: Dict = None,
                              iv: float = None,
                              iv_regime: str = None) -> GammaProfile:
        """
        Generate complete gamma profile with IV integration
        """
        if days_to_expiry is None:
            days_to_expiry = self.config['days_to_expiry']
        
        T = days_to_expiry / 365.0
        r = self.config['risk_free_rate']
        lot_size = self.config['lot_size']
        multiplier = self.config['contract_multiplier']
        
        profile = GammaProfile(
            underlying=underlying,
            timestamp=datetime.now(),
            spot_price=spot_price
        )
        
        # 🔥 Store IV data
        profile.iv = iv if iv else 12.0
        profile.iv_regime = iv_regime if iv_regime else "NORMAL"
        
        total_gamma = 0.0
        total_call_gamma = 0.0
        total_put_gamma = 0.0
        total_gex = 0.0
        call_gex = 0.0
        put_gex = 0.0
        
        strikes_dict = {}
        call_walls = []
        put_walls = []
        
        # First pass: Calculate all gammas
        for strike_data in option_chain:
            strike = float(strike_data.get('strike', 0))
            if strike == 0:
                continue
                
            ce_oi = int(strike_data.get('ce_oi', 0))
            pe_oi = int(strike_data.get('pe_oi', 0))
            ce_iv = float(strike_data.get('ce_iv', 0.2)) / 100.0
            pe_iv = float(strike_data.get('pe_iv', 0.2)) / 100.0
            
            min_oi = self.config['min_oi_for_analysis']
            if ce_oi < min_oi and pe_oi < min_oi:
                continue
            
            ce_gamma = 0.0
            ce_gamma_value = 0.0
            ce_gex_val = 0.0
            
            if ce_oi > 0 and ce_iv > 0:
                ce_gamma = self.calculate_gamma(spot_price, strike, T, r, ce_iv)
                ce_gamma_value = ce_gamma * ce_oi * lot_size
                total_call_gamma += ce_gamma_value
                total_gamma += ce_gamma_value
                ce_gex_val = self.calculate_gamma_exposure(
                    spot_price, strike, T, r, ce_iv, ce_oi, lot_size, multiplier
                )
                call_gex += ce_gex_val
                total_gex += ce_gex_val
            
            pe_gamma = 0.0
            pe_gamma_value = 0.0
            pe_gex_val = 0.0
            
            if pe_oi > 0 and pe_iv > 0:
                pe_gamma = self.calculate_gamma(spot_price, strike, T, r, pe_iv)
                pe_gamma_value = pe_gamma * pe_oi * lot_size
                total_put_gamma += pe_gamma_value
                total_gamma += pe_gamma_value
                pe_gex_val = self.calculate_gamma_exposure(
                    spot_price, strike, T, r, pe_iv, pe_oi, lot_size, multiplier
                )
                put_gex -= pe_gex_val
                total_gex -= pe_gex_val
            
            net_gamma = ce_gamma_value - pe_gamma_value
            distance = ((strike - spot_price) / spot_price) * 100
            
            gamma_strike = GammaStrike(
                strike=strike,
                ce_gamma=ce_gamma_value,
                pe_gamma=pe_gamma_value,
                net_gamma=net_gamma,
                ce_oi=ce_oi,
                pe_oi=pe_oi,
                ce_iv=ce_iv,
                pe_iv=pe_iv,
                distance_from_spot=distance,
                call_gamma_exposure=ce_gex_val,
                put_gamma_exposure=-pe_gex_val,
                net_gex=ce_gex_val - pe_gex_val
            )
            
            strikes_dict[strike] = gamma_strike
        
        # Calculate concentrations and identify pin strikes/gamma walls
        if total_gamma > 0 and strikes_dict:
            avg_gamma = total_gamma / len(strikes_dict)
            gamma_wall_threshold = avg_gamma * self.config['gamma_wall_threshold']
            
            for strike, gs in strikes_dict.items():
                concentration = abs(gs.net_gamma) / total_gamma
                gs.gamma_concentration = concentration
                
                if concentration > self.config['pin_strike_threshold']:
                    gs.is_pin_strike = True
                    profile.pin_strikes.append(strike)
                
                if abs(gs.net_gamma) > gamma_wall_threshold:
                    gs.is_gamma_wall = True
                    if strike > spot_price:
                        call_walls.append(strike)
                        profile.resistance_levels.append(strike)
                    else:
                        put_walls.append(strike)
                        profile.support_levels.append(strike)
        
        # Merge with technical levels if provided
        if technical_levels:
            tech_resistance = technical_levels.get('resistance', [])
            tech_support = technical_levels.get('support', [])
            
            if tech_resistance:
                profile.resistance_levels = sorted(set(call_walls + tech_resistance))
            if tech_support:
                profile.support_levels = sorted(set(put_walls + tech_support))
        
        # Calculate zero GEX level
        sorted_strikes = sorted(strikes_dict.values(), key=lambda x: x.strike)
        cumulative_gex = 0.0
        prev_strike = None
        prev_cumulative = 0.0
        
        for gs in sorted_strikes:
            cumulative_gex += gs.net_gex
            if prev_strike is not None:
                if (prev_cumulative <= 0 and cumulative_gex >= 0) or \
                   (prev_cumulative >= 0 and cumulative_gex <= 0):
                    ratio = abs(prev_cumulative) / (abs(prev_cumulative) + abs(cumulative_gex))
                    zero_strike = prev_strike + ratio * (gs.strike - prev_strike)
                    profile.zero_gex_level = zero_strike
            prev_strike = gs.strike
            prev_cumulative = cumulative_gex
        
        # Calculate max pain
        profile.max_pain = self.calculate_max_pain(option_chain, spot_price)
        
        # Calculate gamma ratio
        if total_call_gamma > 0:
            profile.gamma_ratio = total_put_gamma / total_call_gamma
        
        # Set profile attributes
        profile.total_gamma = total_gamma
        profile.total_call_gamma = total_call_gamma
        profile.total_put_gamma = total_put_gamma
        profile.net_gamma = total_call_gamma - total_put_gamma
        profile.total_gex = total_gex
        profile.call_gex = call_gex
        profile.put_gex = put_gex
        profile.strikes = strikes_dict
        profile.resistance_levels = sorted(set(profile.resistance_levels))
        profile.support_levels = sorted(set(profile.support_levels))
        
        # Determine gamma regime
        profile.regime, profile.regime_confidence = self.classify_gamma_regime(profile)
        
        # 🔥 Calculate IV + Gamma combined signal
        profile.iv_gamma_signal = profile.get_iv_gamma_signal()
        profile.gamma_squeeze_alert = profile.check_gamma_squeeze()
        
        # Calculate decision-making metrics
        self._calculate_decision_metrics(profile)
        
        # Cache profile
        self._cache_profile(profile)
        self._check_gamma_flip(underlying, profile)
        
        logger.info(f"✅ Gamma profile: regime={profile.regime.value}, IV+Gamma={profile.iv_gamma_signal}")
        
        return profile
    
    # 🔥 NEW: Calculate decision-making metrics with IV
    def _calculate_decision_metrics(self, profile: GammaProfile):
        """Calculate mean reversion strength, trending strength, and confidence adjustment"""
        
        # Base calculation
        if profile.regime.is_high_gamma:
            profile.mean_reversion_strength = min(1.0, profile.regime_confidence + 0.2)
            profile.trending_strength = max(0.0, 1.0 - profile.mean_reversion_strength)
        elif profile.regime.is_low_gamma:
            profile.trending_strength = min(1.0, profile.regime_confidence + 0.2)
            profile.mean_reversion_strength = max(0.0, 1.0 - profile.trending_strength)
        else:
            profile.mean_reversion_strength = 0.5
            profile.trending_strength = 0.5
        
        # 🔥 Adjust based on IV + Gamma signal
        adjustment = 0.0
        
        if profile.regime.is_high_gamma:
            adjustment = self.config['mean_reversion_penalty']
        elif profile.regime.is_low_gamma:
            adjustment = self.config['trending_boost']
        elif profile.regime == GammaRegime.FLIP_ZONE:
            adjustment = self.config['flip_zone_penalty']
        
        # 🔥 Gamma Squeeze adjustment
        if profile.gamma_squeeze_alert:
            adjustment -= 0.10
            logger.info(f"   🚨 Gamma Squeeze detected: additional -0.10 adjustment")
        elif profile.iv_gamma_signal == "MEAN_REVERSION":
            adjustment += 0.05
            logger.info(f"   📊 Mean Reversion signal: +0.05 adjustment")
        elif profile.iv_gamma_signal == "TRENDING_VOLATILE":
            adjustment -= 0.05
            logger.info(f"   📈 Trending Volatile: -0.05 adjustment")
        
        # Pin strike proximity adjustment
        if profile.pin_strikes and profile.spot_price:
            for pin_strike in profile.pin_strikes:
                distance_pct = abs(profile.spot_price - pin_strike) / profile.spot_price
                if distance_pct < self.config['pin_strike_distance_pct']:
                    adjustment -= 0.15
                    profile.mean_reversion_strength += 0.1
        
        # Gamma wall boost
        if profile.resistance_levels or profile.support_levels:
            adjustment += self.config['gamma_wall_boost']
        
        profile.gamma_confidence_adjustment = max(-0.3, min(adjustment, 0.3))
    
    def check_pin_strike_block(self, spot: float, pin_strikes: List[float], 
                               tolerance_pct: float = 0.005) -> Tuple[bool, Optional[float]]:
        """Check if spot is near a pin strike (should block trade)"""
        if not pin_strikes:
            return False, None
        
        for pin_strike in pin_strikes:
            distance_pct = abs(spot - pin_strike) / spot
            if distance_pct < tolerance_pct:
                logger.warning(f"🚨 PIN STRIKE BLOCK: Spot {spot:.2f} near pin {pin_strike:.2f}")
                return True, pin_strike
        
        return False, None
    
    def get_strategy_bias(self, profile: GammaProfile) -> Dict[str, Any]:
        """Get strategy recommendation based on gamma regime"""
        if profile.regime.is_high_gamma:
            return {
                'bias': 'SELL_PREMIUM',
                'confidence_adjustment': self.config['mean_reversion_penalty'],
                'reason': f"High gamma regime ({profile.regime.value}) → mean reversion expected"
            }
        elif profile.regime.is_low_gamma:
            return {
                'bias': 'BUY_PREMIUM',
                'confidence_adjustment': self.config['trending_boost'],
                'reason': f"Low gamma regime ({profile.regime.value}) → trending expected"
            }
        else:
            return {
                'bias': 'NEUTRAL',
                'confidence_adjustment': 0.0,
                'reason': f"Neutral gamma regime ({profile.regime.value})"
            }
    
    def get_gamma_summary(self, profile: GammaProfile = None, underlying: str = None) -> Dict[str, Any]:
        """Get simplified gamma summary for context injection"""
        if profile is None:
            if underlying is not None:
                profile = self.get_latest_profile(underlying)
            if profile is None:
                return self._empty_gamma_summary()
        
        return profile.get_gamma_summary()
    
    def calculate_max_pain(self, option_chain: List[Dict], spot_price: float) -> float:
        pain_by_strike = {}
        
        for strike_data in option_chain:
            strike = float(strike_data.get('strike', 0))
            if strike == 0:
                continue
                
            ce_oi = int(strike_data.get('ce_oi', 0))
            pe_oi = int(strike_data.get('pe_oi', 0))
            
            total_pain = 0.0
            
            for test_strike_data in option_chain:
                test_strike = float(test_strike_data.get('strike', 0))
                if test_strike == 0:
                    continue
                
                if ce_oi > 0:
                    call_value = max(0, test_strike - strike) * ce_oi
                    total_pain += call_value
                
                if pe_oi > 0:
                    put_value = max(0, strike - test_strike) * pe_oi
                    total_pain += put_value
            
            pain_by_strike[strike] = total_pain
        
        if not pain_by_strike:
            return spot_price
        
        return min(pain_by_strike.items(), key=lambda x: x[1])[0]
    
    def classify_gamma_regime(self, profile: GammaProfile) -> Tuple[GammaRegime, float]:
        net_gex = profile.total_gex
        spot = profile.spot_price
        zero_level = profile.zero_gex_level
        
        regime = GammaRegime.NEUTRAL
        confidence = 0.5
        
        if zero_level and abs(spot - zero_level) / spot < 0.005:
            return GammaRegime.FLIP_ZONE, 0.9
        
        notional = spot * self.config['lot_size'] * 100
        norm_gex = net_gex / notional if notional > 0 else 0
        high_threshold = 0.1
        low_threshold = 0.03
        
        if abs(norm_gex) < low_threshold:
            return GammaRegime.NEUTRAL, 0.6
        
        if net_gex > high_threshold * notional:
            if spot > zero_level if zero_level else True:
                regime = GammaRegime.LONG_GAMMA_POSITIVE
                confidence = min(1.0, 0.7 + norm_gex)
            else:
                regime = GammaRegime.LONG_GAMMA_NEGATIVE
                confidence = min(1.0, 0.7 + norm_gex)
        
        elif net_gex < -high_threshold * notional:
            if spot > zero_level if zero_level else True:
                regime = GammaRegime.SHORT_GAMMA_POSITIVE
                confidence = min(1.0, 0.7 + abs(norm_gex))
            else:
                regime = GammaRegime.SHORT_GAMMA_NEGATIVE
                confidence = min(1.0, 0.7 + abs(norm_gex))
        
        if profile.pin_strikes:
            confidence *= 1.2
        
        return regime, min(1.0, confidence)
    
    def get_regime_interpretation(self, regime: GammaRegime) -> Dict[str, str]:
        interpretations = {
            GammaRegime.LONG_GAMMA_POSITIVE: {
                'market_behavior': 'Market stabilizes, mean-reverting',
                'dealer_action': 'Dealers buy dips, sell rips',
                'trading_implication': 'Range-bound, fade extremes',
                'volatility_forecast': 'Volatility decreases',
                'risk_level': 'LOW',
                'strategy': 'SELL_PREMIUM'
            },
            GammaRegime.LONG_GAMMA_NEGATIVE: {
                'market_behavior': 'Market accelerates downward',
                'dealer_action': 'Dealers sell more as market falls',
                'trading_implication': 'Trend-following, sell rallies',
                'volatility_forecast': 'Volatility increases',
                'risk_level': 'HIGH',
                'strategy': 'BUY_PUTS'
            },
            GammaRegime.SHORT_GAMMA_POSITIVE: {
                'market_behavior': 'Market accelerates upward',
                'dealer_action': 'Dealers buy more as market rises',
                'trading_implication': 'Trend-following, buy dips',
                'volatility_forecast': 'Volatility increases',
                'risk_level': 'HIGH',
                'strategy': 'BUY_CALLS'
            },
            GammaRegime.SHORT_GAMMA_NEGATIVE: {
                'market_behavior': 'Market stabilizes, mean-reverting',
                'dealer_action': 'Dealers cover shorts on dips',
                'trading_implication': 'Range-bound, fade extremes',
                'volatility_forecast': 'Volatility decreases',
                'risk_level': 'LOW',
                'strategy': 'SELL_PREMIUM'
            },
            GammaRegime.NEUTRAL: {
                'market_behavior': 'No strong gamma pressure',
                'dealer_action': 'Neutral positioning',
                'trading_implication': 'Follow price action',
                'volatility_forecast': 'Uncertain',
                'risk_level': 'MEDIUM',
                'strategy': 'NEUTRAL'
            },
            GammaRegime.FLIP_ZONE: {
                'market_behavior': 'Gamma flipping, unstable',
                'dealer_action': 'Rapid repositioning',
                'trading_implication': 'Wait for direction',
                'volatility_forecast': 'Very high',
                'risk_level': 'EXTREME',
                'strategy': 'WAIT'
            }
        }
        return interpretations.get(regime, interpretations[GammaRegime.NEUTRAL])
    
    def predict_direction(self, profile: GammaProfile, lookahead: str = '1h') -> Dict[str, Any]:
        prediction = {
            'direction': 'NEUTRAL',
            'confidence': profile.gamma_confidence_adjustment + 0.5,
            'target_levels': [],
            'stop_levels': [],
            'reasoning': [],
            'regime': profile.regime.value,
            'strategy_bias': profile.regime.strategy_bias,
            'mean_reversion_strength': profile.mean_reversion_strength,
            'trending_strength': profile.trending_strength,
            'iv_gamma_signal': profile.iv_gamma_signal,
            'gamma_squeeze_alert': profile.gamma_squeeze_alert
        }
        
        spot = profile.spot_price
        zero_level = profile.zero_gex_level
        resistance = profile.resistance_levels
        support = profile.support_levels
        
        regime_info = self.get_regime_interpretation(profile.regime)
        prediction['reasoning'].append(f"Regime: {regime_info['market_behavior']}")
        prediction['reasoning'].append(f"IV+Gamma: {profile.iv_gamma_signal}")
        
        if profile.regime == GammaRegime.LONG_GAMMA_POSITIVE:
            if resistance and spot > (sum(resistance) / len(resistance)):
                prediction['direction'] = 'SELL'
                prediction['confidence'] = 0.7 + profile.mean_reversion_strength * 0.2
            elif support and spot < (sum(support) / len(support)):
                prediction['direction'] = 'BUY'
                prediction['confidence'] = 0.7 + profile.mean_reversion_strength * 0.2
            else:
                prediction['direction'] = 'RANGE'
                prediction['confidence'] = 0.6
        
        elif profile.regime == GammaRegime.SHORT_GAMMA_POSITIVE:
            prediction['direction'] = 'BUY'
            prediction['confidence'] = 0.8 + profile.trending_strength * 0.15
            if resistance:
                prediction['target_levels'] = resistance[:3]
        
        elif profile.regime == GammaRegime.SHORT_GAMMA_NEGATIVE:
            prediction['direction'] = 'SELL'
            prediction['confidence'] = 0.8 + profile.trending_strength * 0.15
            if support:
                prediction['target_levels'] = support[-3:] if len(support) > 3 else support
        
        elif profile.regime == GammaRegime.FLIP_ZONE:
            prediction['direction'] = 'WAIT'
            prediction['confidence'] = 0.9
        
        # 🔥 Gamma Squeeze override
        if profile.gamma_squeeze_alert:
            prediction['direction'] = 'WAIT'
            prediction['confidence'] = 0.95
            prediction['reasoning'].append("GAMMA SQUEEZE - Wait for resolution")
        
        if zero_level:
            prediction['target_levels'].append(zero_level)
            prediction['reasoning'].append(f"Zero GEX target: {zero_level:.2f}")
        
        if prediction['direction'] == 'BUY' and support:
            prediction['stop_levels'] = [support[0] * 0.995]
        elif prediction['direction'] == 'SELL' and resistance:
            prediction['stop_levels'] = [resistance[-1] * 1.005]
        
        prediction['confidence'] = max(0.0, min(1.0, prediction['confidence']))
        
        return prediction
    
    def _check_gamma_flip(self, underlying: str, profile: GammaProfile):
        if underlying not in self.profile_cache:
            return
        
        cache = self.profile_cache[underlying]
        if len(cache) < 2:
            return
        
        prev_profile = cache[-2]
        
        if prev_profile.regime != profile.regime:
            flip_alert = {
                'underlying': underlying,
                'timestamp': datetime.now(),
                'prev_regime': prev_profile.regime.value,
                'new_regime': profile.regime.value,
                'spot_price': profile.spot_price,
                'zero_gex_level': profile.zero_gex_level,
                'confidence': profile.regime_confidence,
                'strategy_change': f"{prev_profile.regime.strategy_bias} → {profile.regime.strategy_bias}",
                'iv_gamma_signal': profile.iv_gamma_signal
            }
            self.flip_alerts.append(flip_alert)
            logger.warning(f"⚠️ GAMMA FLIP DETECTED: {prev_profile.regime.value} → {profile.regime.value}")
    
    def _cache_profile(self, profile: GammaProfile):
        cache = self.profile_cache[profile.underlying]
        cache.append(profile)
        
        max_size = self.config['cache_size']
        if len(cache) > max_size:
            cache.pop(0)
        
        self.historical_data[profile.underlying].append({
            'timestamp': profile.timestamp.isoformat(),
            'spot_price': profile.spot_price,
            'total_gex': profile.total_gex,
            'regime': profile.regime.value,
            'zero_gex_level': profile.zero_gex_level,
            'mean_reversion_strength': profile.mean_reversion_strength,
            'trending_strength': profile.trending_strength,
            'confidence_adjustment': profile.gamma_confidence_adjustment,
            'iv_gamma_signal': profile.iv_gamma_signal,
            'gamma_squeeze_alert': profile.gamma_squeeze_alert
        })
    
    def get_latest_profile(self, underlying: str) -> Optional[GammaProfile]:
        cache = self.profile_cache.get(underlying, [])
        return cache[-1] if cache else None
    
    def get_recent_flips(self, underlying: Optional[str] = None, minutes: int = 60) -> List[Dict]:
        cutoff = datetime.now() - timedelta(minutes=minutes)
        flips = []
        for alert in self.flip_alerts:
            if alert['timestamp'] > cutoff:
                if underlying is None or alert['underlying'] == underlying:
                    flips.append(alert)
        return flips
    
    def get_status(self) -> Dict[str, Any]:
        return {
            'total_profiles_cached': sum(len(c) for c in self.profile_cache.values()),
            'underlyings_tracked': list(self.profile_cache.keys()),
            'recent_flips': len(self.get_recent_flips(minutes=60)),
            'config': self.config,
            'timestamp': datetime.now().isoformat(),
            'iv_gamma_signals_tracked': True
        }


# =====================================================================
# GLOBAL SINGLETON INSTANCE
# =====================================================================

gamma_engine = GammaExposureEngine()

__all__ = [
    'GammaExposureEngine',
    'gamma_engine',
    'GammaRegime',
    'OptionType',
    'GammaProfile',
    'GammaStrike'
]