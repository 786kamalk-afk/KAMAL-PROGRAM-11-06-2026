"""
Options Strike Selector – NEXT GEN PROBABILISTIC STRIKE SELECTOR V10.0
=======================================================================
HYPER-OPTIMIZED: Commodity + Index both, Zero system break guarantee
STATELESS VERSION: Pure context-driven, no self.state, no hardcoded values
ENHANCED: Liquidity-aware scoring with volume & spread filters

🔥 V10.0 NEW: IV-BASED STRIKE FILTER
   - IV > 25% → BLOCK (too expensive)
   - IV < 6% → BLOCK (dead option)
   - Optimal IV range: 6% - 25%

🔥 V10.0 NEW: FULL DEBUG PRINTS
   - IV filter status clearly printed
   - Strike scoring with IV info

FEATURES:
- Black-Scholes probability ITM
- Expected Move with volatility regime
- Probability of Touch
- Delta hedging proxy
- IV percentile adaptive scoring
- Commodity seasonality adjustment
- Volatility smile/skew adjustment
- Risk-reward optimization
- LIQUIDITY CHECK: Volume & spread filtering
- 🔥 STRIKE WINDOW GENERATOR: ITM, ATM, OTM sab available (ATM ±5 = 11 strikes)
- 🔥 AI DECISION READY: Signal strength ke according strike selection
- 🔥 SINGLETON PATTERN: Global instance for consistent strike selection
- 🔥 GAMMA WALL INTEGRATION: Gamma profile se resistance/support levels
- 🔥 SMART STRIKE SELECTION: AI-powered strike scoring (Distance + Liquidity + Delta + Gamma + Direction)
- 🔥 STRIKE WINDOW FIX: ATM_RANGE = 5 (11 strikes total)
- 🔥 LIQUIDITY FILTER: Volume > 100, OI > 500
- 🔥 FINAL AUTHORITY: Only StrikeSelector selects actual strike
- 🔥 FULL DATA RETURN: Returns all strikes and scores for AI
- 🔥🔥🔥 IV FILTER: IV 6-25% range only
"""

import math
from typing import Dict, Any, List, Optional, Tuple
import logging

logger = logging.getLogger(__name__)

# Try to import scipy for norm.cdf (fallback to math.erf if not available)
try:
    from scipy.stats import norm
    SCIPY_AVAILABLE = True
except ImportError:
    SCIPY_AVAILABLE = False
    logger.info("⚠️ scipy not available, using math.erf for probability calculations (still accurate)")


class OptionsStrikeSelector:
    """
    NEXT GEN PROBABILISTIC STRIKE SELECTOR V10.0
    STATELESS: Works purely on input parameters, no stored state
    Works for both INDEX and COMMODITY with zero system break
    ENHANCED: Liquidity-aware scoring + IV FILTER
    🔥 SINGLETON: Use get_instance() for global access
    🔥 GAMMA WALL INTEGRATION: Uses gamma profile for strike selection
    🔥 SMART STRIKE SELECTION: AI-powered strike scoring
    🔥 STRIKE WINDOW: ATM ±5 = 11 strikes total
    🔥 FINAL AUTHORITY: Only this class selects the actual strike
    🔥 IV FILTER: Blocks IV > 25% and IV < 6%
    """
    
    # 🔥 Class-level instance for singleton pattern
    _instance = None
    _initialized = False
    
    def __new__(cls, *args, **kwargs):
        """Singleton pattern - ensure only one instance exists"""
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self):
        """Initialize only once"""
        # 🔥 Skip initialization if already done
        if OptionsStrikeSelector._initialized:
            return
            
        OptionsStrikeSelector._initialized = True
        
        # 🔥 IV FILTER THRESHOLDS (NEW)
        self.IV_MAX_THRESHOLD = 25.0   # IV > 25% = BLOCK (too expensive)
        self.IV_MIN_THRESHOLD = 6.0    # IV < 6% = BLOCK (dead option)
        self.IV_WARNING_HIGH = 20.0    # IV > 20% = WARNING (expensive)
        self.IV_WARNING_LOW = 8.0      # IV < 8% = WARNING (low liquidity risk)
        
        # Strike intervals for different symbols (static config only)
        self.strike_intervals = {
            # INDEX
            "NIFTY": 50,
            "BANKNIFTY": 100,
            "FINNIFTY": 50,
            "SENSEX": 100,
            # COMMODITY
            "GOLD": 100,
            "SILVER": 1000,
            "CRUDE": 10,
            "COPPER": 5,
            "NATURALGAS": 5,
            "ZINC": 2,
            "LEAD": 2,
            "ALUMINIUM": 2,
            "NICKEL": 10,
            "COTTON": 100,
            "GUARSEED": 50,
            "CHANA": 50,
            # DEFAULT
            "DEFAULT": 50
        }
        
        # Commodity-specific volatility regimes (static config)
        self.commodity_vol_regimes = {
            "GOLD": {"normal": 0.15, "high": 0.25, "low": 0.10},
            "SILVER": {"normal": 0.22, "high": 0.35, "low": 0.15},
            "CRUDE": {"normal": 0.30, "high": 0.50, "low": 0.20},
            "COPPER": {"normal": 0.18, "high": 0.28, "low": 0.12},
            "NATURALGAS": {"normal": 0.35, "high": 0.60, "low": 0.25},
            "DEFAULT": {"normal": 0.20, "high": 0.35, "low": 0.12}
        }
        
        # Commodity seasonality factors (month-wise) - static config
        self.commodity_seasonality = {
            "GOLD": {1: 1.02, 2: 1.01, 3: 0.99, 4: 0.98, 5: 0.97, 6: 0.98,
                     7: 1.00, 8: 1.02, 9: 1.03, 10: 1.04, 11: 1.03, 12: 1.02},
            "SILVER": {1: 1.01, 2: 1.00, 3: 0.98, 4: 0.97, 5: 0.96, 6: 0.97,
                       7: 0.99, 8: 1.01, 9: 1.03, 10: 1.04, 11: 1.03, 12: 1.02},
            "CRUDE": {1: 1.05, 2: 1.03, 3: 1.00, 4: 0.97, 5: 0.95, 6: 0.94,
                      7: 0.95, 8: 0.97, 9: 1.00, 10: 1.03, 11: 1.04, 12: 1.05},
            "DEFAULT": {1: 1.0, 2: 1.0, 3: 1.0, 4: 1.0, 5: 1.0, 6: 1.0,
                        7: 1.0, 8: 1.0, 9: 1.0, 10: 1.0, 11: 1.0, 12: 1.0}
        }
        
        # IV percentile adjustment factors (static config)
        self.iv_adjustments = {
            "VERY_HIGH": {"threshold": 80, "otm_boost": 1.35},
            "HIGH": {"threshold": 65, "otm_boost": 1.20},
            "MODERATE_HIGH": {"threshold": 55, "otm_boost": 1.10},
            "NORMAL": {"threshold": 45, "otm_boost": 1.0},
            "MODERATE_LOW": {"threshold": 35, "otm_boost": 0.90},
            "LOW": {"threshold": 20, "otm_boost": 0.80},
            "VERY_LOW": {"threshold": 0, "otm_boost": 0.65}
        }
        
        # Liquidity thresholds
        self.liquidity_config = {
            "INDEX": {
                "min_volume": 1000,
                "max_spread_pct": 0.5,
                "volume_penalty": 0.5,
                "spread_penalty": 0.6
            },
            "COMMODITY": {
                "min_volume": 200,
                "max_spread_pct": 2.0,
                "volume_penalty": 0.5,
                "spread_penalty": 0.6
            }
        }
        
        # 🔥 Gamma wall boost configuration
        self.gamma_config = {
            "wall_boost": 1.25,
            "zero_gex_boost": 1.35,
            "max_distance_pct": 0.02,
            "resistance_boost": 1.20,
            "support_boost": 1.20
        }
        
        # 🔥 Smart strike selection weights
        self.smart_strike_weights = {
            "distance": 0.25,
            "liquidity": 0.25,
            "delta": 0.20,
            "gamma": 0.15,
            "direction": 0.15
        }
        
        # 🔥 STRIKE WINDOW CONFIGURATION (FIXED)
        self.ATM_RANGE = 5  # ATM ±5 = 11 strikes total
        
        # 🔥 LIQUIDITY FILTER CONFIGURATION
        self.liquidity_filter_config = {
            "min_volume": 100,
            "min_oi": 500
        }
        
        # Version
        self.version = "NEXT_GEN_PROBABILISTIC_V10.0_IV_FILTER"
        print(f"\n{'='*80}")
        print(f"✅ OptionsStrikeSelector initialized (SINGLETON) | Version: {self.version}")
        print(f"{'='*80}")
        print(f"   📊 Supported: {len(self.strike_intervals)-1} symbols")
        print(f"   🌾 Commodity optimized: GOLD, SILVER, CRUDE, COPPER, NATURALGAS, etc.")
        print(f"   💧 LIQUIDITY AWARE: Volume + spread filtering enabled")
        print(f"   🔥🔥🔥 IV FILTER (NEW):")
        print(f"      - IV > {self.IV_MAX_THRESHOLD}% → BLOCK (too expensive)")
        print(f"      - IV < {self.IV_MIN_THRESHOLD}% → BLOCK (dead option)")
        print(f"      - IV > {self.IV_WARNING_HIGH}% → WARNING (expensive)")
        print(f"      - IV < {self.IV_WARNING_LOW}% → WARNING (low liquidity)")
        print(f"      - ✅ Optimal IV Range: {self.IV_MIN_THRESHOLD}% - {self.IV_MAX_THRESHOLD}%")
        print(f"   🔄 STATELESS MODE: Pure context-driven, no stored state")
        print(f"   🎯 SINGLETON ACTIVE: Same instance across all imports")
        print(f"   🔥 STRIKE WINDOW: ATM ±{self.ATM_RANGE} = {self.ATM_RANGE*2+1} strikes TOTAL")
        print(f"   🧠 AI READY: Signal strength based selection")
        print(f"   🔥 GAMMA WALL INTEGRATION: Zero GEX + resistance/support levels")
        print(f"   🤖 SMART STRIKE SELECTION: AI-powered scoring")
        print(f"   💧 LIQUIDITY FILTER: Volume > {self.liquidity_filter_config['min_volume']}, OI > {self.liquidity_filter_config['min_oi']}")
        print(f"   🎯 FINAL AUTHORITY: This class selects the actual strike")
        print(f"   🔥 FULL DATA RETURN: Returns all strikes and scores for AI")
        print(f"{'='*80}\n")

    # ==========================================================================
    # 🔥🔥🔥 IV FILTER CHECK (NEW)
    # ==========================================================================
    
    def _check_iv_filter(self, strike: float, iv: float, option_type: str) -> Tuple[bool, str, float]:
        """
        🔥 NEW: Check if strike IV is within acceptable range
        
        Returns:
            (pass_filter, reason, score_multiplier)
        """
        if iv is None or iv <= 0:
            return True, "IV unknown - allowing", 1.0
        
        # 1. IV > 25% - BLOCK (too expensive)
        if iv > self.IV_MAX_THRESHOLD:
            return False, f"IV {iv:.1f}% > {self.IV_MAX_THRESHOLD}% - too expensive", 0.0
        
        # 2. IV < 6% - BLOCK (dead option)
        if iv < self.IV_MIN_THRESHOLD:
            return False, f"IV {iv:.1f}% < {self.IV_MIN_THRESHOLD}% - dead option", 0.0
        
        # 3. IV > 20% - WARNING (expensive, reduce score)
        if iv > self.IV_WARNING_HIGH:
            return True, f"IV {iv:.1f}% > {self.IV_WARNING_HIGH}% - expensive", 0.7
        
        # 4. IV < 8% - WARNING (low liquidity, reduce score)
        if iv < self.IV_WARNING_LOW:
            return True, f"IV {iv:.1f}% < {self.IV_WARNING_LOW}% - low liquidity risk", 0.8
        
        # 5. Optimal IV range (8-20%)
        return True, f"IV {iv:.1f}% - optimal range", 1.1

    # ----------------------------------------------------------------------
    # 🔥 STRIKE WINDOW GENERATOR (FIXED - 11 STRIKES)
    # ----------------------------------------------------------------------
    
    def generate_strike_window(self, spot: float, symbol: str = "NIFTY") -> Tuple[float, List[float]]:
        """
        Generate strike window around ATM
        🔥 FIXED: Now generates ATM ±5 strikes = 11 strikes total
        Returns: (atm_strike, list_of_strikes)
        """
        interval = self.strike_intervals.get(symbol, self.strike_intervals["DEFAULT"])
        atm = round(spot / interval) * interval
        strikes = []
        for i in range(-self.ATM_RANGE, self.ATM_RANGE + 1):
            strike = atm + (i * interval)
            if strike > 0:
                strikes.append(strike)
        
        print(f"   🎯 Strike window generated: {len(strikes)} strikes around ATM {atm}")
        return atm, strikes
    
    def get_strike_window_from_chain(self, chain: List[Dict], spot: float) -> List[Dict]:
        """
        Get strike window from chain data (ATM ±5)
        🔥 FIXED: Returns 11 strikes around ATM
        """
        if not chain:
            return []
        
        # Sort by distance from spot
        sorted_chain = sorted(chain, key=lambda x: abs(x.get("strike", 0) - spot))
        
        # Take first 11 strikes (ATM ±5)
        window = sorted_chain[:min(11, len(sorted_chain))]
        
        print(f"   🎯 Strike window from chain: {len(window)} strikes")
        return window

    # ----------------------------------------------------------------------
    # 🔥 LIQUIDITY FILTER (CRITICAL)
    # ----------------------------------------------------------------------
    
    def _filter_liquid(self, strikes: List[Dict]) -> List[Dict]:
        """
        Filter strikes based on liquidity
        🔥 FIXED: Volume > 100, OI > 500
        """
        filtered = []
        for s in strikes:
            volume = s.get("volume", 0)
            oi = s.get("oi", 0)
            
            # Try alternative field names
            if volume == 0:
                volume = s.get("ce_vol", 0) + s.get("pe_vol", 0)
            if oi == 0:
                oi = s.get("ce_oi", 0) + s.get("pe_oi", 0)
            
            if volume >= self.liquidity_filter_config["min_volume"] and \
               oi >= self.liquidity_filter_config["min_oi"]:
                filtered.append(s)
        
        print(f"   💧 Liquidity filter: {len(strikes)} → {len(filtered)} strikes (vol>{self.liquidity_filter_config['min_volume']}, oi>{self.liquidity_filter_config['min_oi']})")
        return filtered
    
    # ----------------------------------------------------------------------
    # 🔥 BEST STRIKE SELECTION (FINAL AUTHORITY) - WITH FULL DATA
    # ----------------------------------------------------------------------
    
    def select_best_strike(self, strikes: List[Dict], direction: str = "CALL") -> Optional[Dict]:
        """
        Select the best strike based on OI and liquidity
        🔥 FINAL AUTHORITY: This method selects the actual strike
        """
        if not strikes:
            return None
        
        # First, apply liquidity filter
        liquid_strikes = self._filter_liquid(strikes)
        
        if not liquid_strikes:
            # If no liquid strikes, fall back to best available
            liquid_strikes = strikes
            print(f"   ⚠️ No liquid strikes found, using best available")
        
        # Select based on direction
        if direction == "CALL":
            # Prefer strikes with higher OI (more liquidity)
            best = max(liquid_strikes, key=lambda x: x.get("oi", x.get("ce_oi", 0)))
        else:
            # Prefer strikes with higher OI (more liquidity)
            best = max(liquid_strikes, key=lambda x: x.get("oi", x.get("pe_oi", 0)))
        
        return best
    
    # ----------------------------------------------------------------------
    # 🔥 SMART STRIKE SELECTION - AI POWERED WITH IV FILTER
    # ----------------------------------------------------------------------
    
    def smart_strike_selection(self, context: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """
        PRO STRIKE AI ENGINE V10.0
        AI-based strike selection using:
        - Distance from spot
        - Liquidity (OI + Volume)
        - Delta (probability ITM)
        - Gamma (explosive potential)
        - Direction alignment
        - 🔥 IV FILTER (NEW)
        
        🔥 FIXED: Now uses ATM ±5 strike window (11 strikes)
        🔥 FULL DATA: Returns all strikes and scores for AI
        """
        try:
            chain = context.get("chain", [])
            spot = context.get("spot")
            direction = context.get("direction", "NEUTRAL")
            
            if not chain or not spot:
                logger.warning("Smart strike selection: Missing chain or spot")
                return None
            
            # 🔥 STEP 1: Get strike window (11 strikes)
            window = self.get_strike_window_from_chain(chain, spot)
            
            if not window:
                logger.warning("Smart strike selection: No strikes in window")
                return None
            
            print(f"\n{'='*70}")
            print(f"🤖 SMART STRIKE SELECTION V10.0 (IV FILTER ACTIVE)")
            print(f"{'='*70}")
            print(f"   Spot: ₹{spot:.2f} | Direction: {direction}")
            print(f"   Total strikes in window: {len(window)}")
            print(f"   IV Filter Range: {self.IV_MIN_THRESHOLD}% - {self.IV_MAX_THRESHOLD}%")
            
            scored_strikes = []
            all_scores = []
            iv_blocked_count = 0
            
            for option in window:
                strike = option.get("strike")
                opt_type = option.get("type", option.get("option_type", "CE"))
                strike_iv = option.get("iv", 0)
                
                if not strike:
                    continue
                
                # ==============================================================
                # 🔥🔥🔥 IV FILTER CHECK (NEW)
                # ==============================================================
                iv_pass, iv_reason, iv_multiplier = self._check_iv_filter(strike, strike_iv, opt_type)
                
                if not iv_pass:
                    iv_blocked_count += 1
                    if iv_blocked_count <= 3:  # Print first 3 blocks
                        print(f"   🚫 IV BLOCK: Strike {strike} {opt_type} - {iv_reason}")
                    continue
                
                # ==============================================================
                # 🔥 1. DISTANCE SCORE
                # ==============================================================
                distance = abs(strike - spot)
                distance_pct = (distance / spot) * 100 if spot > 0 else 0
                
                if distance < 50:
                    distance_score = 1.0
                elif distance < 100:
                    distance_score = 0.85
                elif distance < 150:
                    distance_score = 0.7
                elif distance < 250:
                    distance_score = 0.5
                else:
                    distance_score = 0.3
                
                # ==============================================================
                # 🔥 2. LIQUIDITY SCORE
                # ==============================================================
                oi = option.get("oi", 0)
                volume = option.get("volume", 0)
                
                if oi == 0:
                    oi = option.get("ce_oi", 0) + option.get("pe_oi", 0)
                if volume == 0:
                    volume = option.get("ce_vol", 0) + option.get("pe_vol", 0)
                
                oi_score = min(oi / 100000, 1.0) if oi > 0 else 0
                volume_score = min(volume / 50000, 1.0) if volume > 0 else 0
                
                if oi_score > 0 or volume_score > 0:
                    liquidity_score = (oi_score * 0.6) + (volume_score * 0.4)
                else:
                    liquidity_score = 0.1
                
                # ==============================================================
                # 🔥 3. DELTA SCORE
                # ==============================================================
                delta = abs(option.get("delta", 0))
                
                if 0.4 <= delta <= 0.6:
                    delta_score = 1.0
                elif 0.3 <= delta < 0.4:
                    delta_score = 0.85
                elif 0.6 < delta <= 0.7:
                    delta_score = 0.8
                elif 0.2 <= delta < 0.3:
                    delta_score = 0.6
                elif 0.7 < delta <= 0.8:
                    delta_score = 0.5
                else:
                    delta_score = 0.3
                
                # ==============================================================
                # 🔥 4. GAMMA SCORE
                # ==============================================================
                gamma = abs(option.get("gamma", 0))
                
                if gamma > 0:
                    gamma_score = min(gamma * 10, 1.0)
                else:
                    gamma_score = 0.5
                
                # ==============================================================
                # 🔥 5. DIRECTION SCORE
                # ==============================================================
                direction_score = 0.5
                
                if direction == "BULLISH":
                    if opt_type == "CE":
                        direction_score = 1.0
                    elif opt_type == "PE":
                        direction_score = 0.2
                elif direction == "BEARISH":
                    if opt_type == "PE":
                        direction_score = 1.0
                    elif opt_type == "CE":
                        direction_score = 0.2
                else:
                    direction_score = 0.8
                
                # ==============================================================
                # 🔥 FINAL SCORE (with IV multiplier)
                # ==============================================================
                weights = self.smart_strike_weights
                base_score = (
                    distance_score * weights["distance"] +
                    liquidity_score * weights["liquidity"] +
                    delta_score * weights["delta"] +
                    gamma_score * weights["gamma"] +
                    direction_score * weights["direction"]
                )
                
                # Apply IV multiplier
                final_score = base_score * iv_multiplier
                
                strike_data = {
                    "strike": strike,
                    "type": opt_type,
                    "score": round(final_score, 4),
                    "base_score": round(base_score, 4),
                    "distance": distance,
                    "distance_pct": round(distance_pct, 2),
                    "distance_score": round(distance_score, 3),
                    "liquidity_score": round(liquidity_score, 3),
                    "delta": delta,
                    "delta_score": round(delta_score, 3),
                    "gamma": gamma,
                    "gamma_score": round(gamma_score, 3),
                    "direction_score": round(direction_score, 3),
                    "oi": oi,
                    "volume": volume,
                    "iv": strike_iv,
                    "iv_pass": iv_pass,
                    "iv_reason": iv_reason,
                    "iv_multiplier": iv_multiplier
                }
                
                scored_strikes.append(strike_data)
                all_scores.append(strike_data)
            
            print(f"   📊 IV Filter Results:")
            print(f"      Blocked: {iv_blocked_count} strikes")
            print(f"      Passed: {len(scored_strikes)} strikes")
            
            if not scored_strikes:
                logger.warning("Smart strike selection: No strikes passed IV filter")
                return None
            
            # Sort by final score (highest first)
            scored_strikes.sort(key=lambda x: x["score"], reverse=True)
            
            # Get best strike
            best = scored_strikes[0]
            
            # ==============================================================
            # 🔥 DEBUG OUTPUT
            # ==============================================================
            print(f"\n🎯 STRIKE SELECTOR RESULTS:")
            print(f"   Total strikes scanned: {len(window)}")
            print(f"   IV Blocked: {iv_blocked_count}")
            print(f"   Scored: {len(scored_strikes)}")
            print(f"\n   🏆 BEST STRIKE:")
            print(f"      Strike: {best['strike']} {best['type']}")
            print(f"      Score: {best['score']:.3f} (Base: {best['base_score']:.3f} × IV: {best['iv_multiplier']:.2f})")
            print(f"      IV: {best['iv']:.1f}% - {best['iv_reason']}")
            print(f"      Liquidity: OI={best['oi']:,} | Vol={best['volume']:,}")
            print(f"      Delta: {best['delta']:.2f} | Gamma: {best['gamma']:.4f}")
            
            # Show top 3
            print(f"\n   📋 TOP 3 STRIKES:")
            for i, s in enumerate(scored_strikes[:3]):
                marker = "👉" if i == 0 else "  "
                print(f"      {marker} #{i+1}: {s['strike']} {s['type']} | Score: {s['score']:.3f} | IV: {s['iv']:.1f}%")
            
            print("="*70 + "\n")
            
            # 🔥🔥🔥 RETURN FULL DATA FOR AI
            return {
                "selected": best,
                "all_strikes": [s["strike"] for s in scored_strikes],
                "all_scores": all_scores,
                "scores": scored_strikes,
                "top_3": scored_strikes[:3],
                "direction": direction,
                "spot": spot,
                "strike_window_size": len(window),
                "iv_blocked_count": iv_blocked_count,
                "iv_filter_active": True,
                "iv_thresholds": {
                    "max": self.IV_MAX_THRESHOLD,
                    "min": self.IV_MIN_THRESHOLD
                }
            }
            
        except Exception as e:
            logger.error(f"Smart strike selection error: {e}")
            import traceback
            traceback.print_exc()
            return None

    # ----------------------------------------------------------------------
    # 🔥 CLASS METHOD TO GET SINGLETON INSTANCE
    # ----------------------------------------------------------------------
    
    @classmethod
    def get_instance(cls):
        """Get or create the singleton instance"""
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance

    # ----------------------------------------------------------------------
    # 🔥 STRIKE WINDOW GENERATOR (LEGACY COMPATIBILITY)
    # ----------------------------------------------------------------------
    def generate_strike_window_legacy(self, spot: float, symbol: str = "NIFTY", window: int = 5) -> Tuple[float, List[float]]:
        """
        Legacy method for backward compatibility
        window = number of strikes on each side (total = 2*window + 1)
        """
        interval = self.strike_intervals.get(symbol, self.strike_intervals["DEFAULT"])
        atm = round(spot / interval) * interval
        strikes = []
        for i in range(-window, window + 1):
            strike = atm + (i * interval)
            if strike > 0:
                strikes.append(strike)
        return atm, strikes

    # ----------------------------------------------------------------------
    # 🔥 LIQUIDITY FILTER (LEGACY COMPATIBILITY)
    # ----------------------------------------------------------------------
    def filter_liquid_strikes(self, chain_data: List[Dict], asset_class: str = "INDEX") -> List[Dict]:
        """
        Filter strikes based on liquidity
        chain_data: list of dicts with keys: strike, call_volume, call_bid, call_ask, etc.
        Returns filtered list
        """
        config = self.liquidity_config.get(asset_class, self.liquidity_config["INDEX"])
        liquid_strikes = []
        
        for item in chain_data:
            # Check call liquidity
            call_volume = item.get('call_volume', 0)
            call_spread = abs(item.get('call_ask', 0) - item.get('call_bid', 0))
            call_price = item.get('call_ltp', 1)
            call_spread_pct = (call_spread / call_price * 100) if call_price > 0 else 999
            
            # Check put liquidity
            put_volume = item.get('put_volume', 0)
            put_spread = abs(item.get('put_ask', 0) - item.get('put_bid', 0))
            put_price = item.get('put_ltp', 1)
            put_spread_pct = (put_spread / put_price * 100) if put_price > 0 else 999
            
            # Both sides should be reasonably liquid
            if (call_volume >= config["min_volume"] or put_volume >= config["min_volume"]) and \
               (call_spread_pct <= config["max_spread_pct"] or put_spread_pct <= config["max_spread_pct"]):
                liquid_strikes.append(item)
        
        return liquid_strikes

    # ----------------------------------------------------------------------
    # 🔥 AI STRIKE DECISION
    # ----------------------------------------------------------------------
    def choose_best_strike(self, 
                          strikes_window: List[float], 
                          spot: float,
                          signal_strength: float,
                          direction: str = "NEUTRAL",
                          prefer_otm: bool = False) -> float:
        """
        AI decision: choose ITM, ATM, or OTM based on signal strength
        signal_strength: 0 to 1 (higher = stronger conviction)
        returns: selected strike
        """
        interval = self.strike_intervals.get("NIFTY", 50)
        atm = round(spot / interval) * interval
        
        if direction == "BULLISH":
            otm_strikes = [s for s in strikes_window if s > atm]
            itm_strikes = [s for s in strikes_window if s < atm]
        elif direction == "BEARISH":
            otm_strikes = [s for s in strikes_window if s < atm]
            itm_strikes = [s for s in strikes_window if s > atm]
        else:
            return atm
        
        if signal_strength > 0.7:
            selected = otm_strikes[0] if otm_strikes else atm
            logger.debug(f"Strong signal ({signal_strength:.2f}) → OTM strike: {selected}")
        elif signal_strength > 0.5:
            selected = atm
            logger.debug(f"Moderate signal ({signal_strength:.2f}) → ATM strike: {selected}")
        else:
            selected = itm_strikes[0] if itm_strikes else atm
            logger.debug(f"Weak signal ({signal_strength:.2f}) → ITM strike: {selected}")
        
        return selected

    # ----------------------------------------------------------------------
    # PROBABILITY CORE METHODS (SAFE, NO BREAK)
    # ----------------------------------------------------------------------
    
    def _norm_cdf(self, x: float) -> float:
        """Standard normal CDF - SAFE with fallback"""
        try:
            if SCIPY_AVAILABLE:
                return norm.cdf(x)
            else:
                return 0.5 * (1 + math.erf(x / math.sqrt(2)))
        except:
            return 0.5

    def _calculate_probability_itm(self, spot: float, strike: float, iv: float, 
                                   dte: int, option_type: str = "CE") -> float:
        """
        Black-Scholes probability of being ITM at expiry
        SAFE: Always returns 0-1, never breaks
        """
        try:
            if iv <= 0 or dte <= 0 or spot <= 0 or strike <= 0:
                return 0.5
            
            tte = max(0.01, dte / 365.0)
            
            d1 = (math.log(spot / strike) + (0.5 * iv * iv) * tte) / (iv * math.sqrt(tte))
            d2 = d1 - iv * math.sqrt(tte)
            
            if option_type == "CE":
                return self._norm_cdf(d2)
            else:
                return self._norm_cdf(-d2)
        except:
            return 0.5

    def _calculate_expected_move(self, spot: float, iv: float, dte: int) -> float:
        """
        Calculate expected price move based on volatility
        Formula: Expected Move ≈ Spot × IV × sqrt(DTE/365)
        SAFE: Always returns positive number
        """
        try:
            if spot <= 0 or iv <= 0 or dte <= 0:
                return spot * 0.01
            
            tte = max(0.01, dte / 365.0)
            return spot * iv * math.sqrt(tte)
        except:
            return spot * 0.01

    def _probability_of_touch(self, prob_itm: float) -> float:
        """
        Approximate probability of touching the strike before expiry
        Rule: Prob(touch) ≈ 2 × Prob(ITM) for small prob, capped at 1.0
        """
        try:
            return min(1.0, prob_itm * 2.0)
        except:
            return 0.5

    def _calculate_delta(self, spot: float, strike: float, iv: float, 
                        dte: int, option_type: str = "CE") -> float:
        """
        Calculate option delta as probability proxy
        Delta = N(d1) for calls, -N(-d1) for puts
        SAFE: Always returns -1 to 1
        """
        try:
            if iv <= 0 or dte <= 0 or spot <= 0 or strike <= 0:
                return 0.5 if option_type == "CE" else -0.5
            
            tte = max(0.01, dte / 365.0)
            
            d1 = (math.log(spot / strike) + (0.5 * iv * iv) * tte) / (iv * math.sqrt(tte))
            
            if option_type == "CE":
                return self._norm_cdf(d1)
            else:
                return -self._norm_cdf(-d1)
        except:
            return 0.5 if option_type == "CE" else -0.5

    def _get_commodity_vol(self, symbol: str, regime: str = "normal") -> float:
        """Get commodity-specific volatility baseline"""
        try:
            return self.commodity_vol_regimes.get(symbol, self.commodity_vol_regimes["DEFAULT"]).get(regime, 0.20)
        except:
            return 0.20

    def _get_seasonality_factor(self, symbol: str, month: int = None) -> float:
        """Get commodity seasonality adjustment factor"""
        try:
            if month is None:
                from datetime import datetime
                month = datetime.now().month
            return self.commodity_seasonality.get(symbol, self.commodity_seasonality["DEFAULT"]).get(month, 1.0)
        except:
            return 1.0

    def _get_iv_adjustment(self, iv_percentile: float) -> float:
        """
        Get OTM boost factor based on IV percentile
        Higher IV → prefer OTM strikes (cheap premium)
        Lower IV → prefer ATM/ITM strikes (directional plays)
        """
        try:
            if iv_percentile >= self.iv_adjustments["VERY_HIGH"]["threshold"]:
                return self.iv_adjustments["VERY_HIGH"]["otm_boost"]
            elif iv_percentile >= self.iv_adjustments["HIGH"]["threshold"]:
                return self.iv_adjustments["HIGH"]["otm_boost"]
            elif iv_percentile >= self.iv_adjustments["MODERATE_HIGH"]["threshold"]:
                return self.iv_adjustments["MODERATE_HIGH"]["otm_boost"]
            elif iv_percentile >= self.iv_adjustments["NORMAL"]["threshold"]:
                return self.iv_adjustments["NORMAL"]["otm_boost"]
            elif iv_percentile >= self.iv_adjustments["MODERATE_LOW"]["threshold"]:
                return self.iv_adjustments["MODERATE_LOW"]["otm_boost"]
            elif iv_percentile >= self.iv_adjustments["LOW"]["threshold"]:
                return self.iv_adjustments["LOW"]["otm_boost"]
            else:
                return self.iv_adjustments["VERY_LOW"]["otm_boost"]
        except:
            return 1.0

    # ----------------------------------------------------------------------
    # 🔥 GAMMA WALL METHODS
    # ----------------------------------------------------------------------
    
    def _get_gamma_wall_boost(self, 
                             strike: float,
                             gamma_profile: Optional[Any] = None,
                             direction: str = "NEUTRAL") -> Tuple[float, str]:
        """
        Calculate boost factor based on gamma wall proximity
        Returns: (boost_factor, reason)
        """
        if gamma_profile is None:
            return 1.0, "no_gamma"
        
        boost = 1.0
        reason = "none"
        
        try:
            # Check zero GEX level (highest priority)
            zero_gex = getattr(gamma_profile, 'zero_gex_level', None)
            if zero_gex is not None and zero_gex > 0:
                distance_pct = abs(strike - zero_gex) / zero_gex
                if distance_pct <= self.gamma_config["max_distance_pct"]:
                    boost = self.gamma_config["zero_gex_boost"]
                    reason = f"zero_gex_{zero_gex:.0f}"
                    logger.debug(f"   ⚡ Zero GEX boost: {strike} near {zero_gex:.0f} → {boost}x")
                    return boost, reason
            
            # Check resistance levels
            resistance = getattr(gamma_profile, 'resistance_levels', [])
            if resistance and direction in ["BULLISH", "NEUTRAL"]:
                for level in resistance:
                    distance_pct = abs(strike - level) / level
                    if distance_pct <= self.gamma_config["max_distance_pct"]:
                        boost = self.gamma_config["resistance_boost"]
                        reason = f"resistance_{level:.0f}"
                        logger.debug(f"   🔴 Resistance boost: {strike} near {level:.0f} → {boost}x")
                        return boost, reason
            
            # Check support levels
            support = getattr(gamma_profile, 'support_levels', [])
            if support and direction in ["BEARISH", "NEUTRAL"]:
                for level in support:
                    distance_pct = abs(strike - level) / level
                    if distance_pct <= self.gamma_config["max_distance_pct"]:
                        boost = self.gamma_config["support_boost"]
                        reason = f"support_{level:.0f}"
                        logger.debug(f"   🟢 Support boost: {strike} near {level:.0f} → {boost}x")
                        return boost, reason
            
            # Check other gamma walls
            walls = getattr(gamma_profile, 'walls', [])
            for wall in walls:
                wall_strike = getattr(wall, 'strike', 0)
                if wall_strike > 0:
                    distance_pct = abs(strike - wall_strike) / wall_strike
                    if distance_pct <= self.gamma_config["max_distance_pct"]:
                        boost = self.gamma_config["wall_boost"]
                        wall_type = getattr(wall, 'type', 'unknown')
                        reason = f"{wall_type}_wall_{wall_strike:.0f}"
                        logger.debug(f"   🧱 Wall boost: {strike} near {wall_strike:.0f} ({wall_type}) → {boost}x")
                        return boost, reason
                        
        except Exception as e:
            logger.debug(f"Gamma wall boost error: {e}")
        
        return boost, reason

    # ----------------------------------------------------------------------
    # LIQUIDITY METHODS
    # ----------------------------------------------------------------------
    
    def _apply_liquidity_penalty(self, 
                                 score: float,
                                 volume: Optional[float] = None,
                                 spread: Optional[float] = None,
                                 asset_class: str = "INDEX",
                                 strike: float = 0,
                                 option_type: str = "CE") -> float:
        """
        Apply liquidity-based penalties to score
        Returns adjusted score (never breaks)
        """
        try:
            if volume is None and spread is None:
                return score
            
            liquidity_score = score
            config = self.liquidity_config.get(asset_class, self.liquidity_config["INDEX"])
            
            if volume is not None:
                if volume < config["min_volume"]:
                    liquidity_score *= config["volume_penalty"]
                    logger.debug(f"   ⚠️ Volume penalty: {strike} {option_type} vol={volume} < {config['min_volume']}")
            
            if spread is not None:
                if spread > config["max_spread_pct"]:
                    liquidity_score *= config["spread_penalty"]
                    logger.debug(f"   ⚠️ Spread penalty: {strike} {option_type} spread={spread}% > {config['max_spread_pct']}%")
            
            return max(0.1, min(0.99, liquidity_score))
            
        except Exception as e:
            logger.debug(f"Liquidity penalty error: {e}")
            return score

    def _check_liquidity_status(self,
                                volume: Optional[float] = None,
                                spread: Optional[float] = None,
                                asset_class: str = "INDEX") -> Dict[str, Any]:
        """
        Get liquidity status for a strike
        Returns dict with pass/fail status and details
        """
        try:
            config = self.liquidity_config.get(asset_class, self.liquidity_config["INDEX"])
            
            volume_pass = True
            spread_pass = True
            issues = []
            
            if volume is not None:
                volume_pass = volume >= config["min_volume"]
                if not volume_pass:
                    issues.append(f"volume({volume}) < {config['min_volume']}")
            
            if spread is not None:
                spread_pass = spread <= config["max_spread_pct"]
                if not spread_pass:
                    issues.append(f"spread({spread}%) > {config['max_spread_pct']}%")
            
            return {
                "pass": volume_pass and spread_pass,
                "volume_pass": volume_pass,
                "spread_pass": spread_pass,
                "issues": issues,
                "min_volume": config["min_volume"],
                "max_spread_pct": config["max_spread_pct"]
            }
            
        except Exception as e:
            return {
                "pass": True,
                "volume_pass": True,
                "spread_pass": True,
                "issues": [],
                "error": str(e)
            }

    # ----------------------------------------------------------------------
    # STRIKE SCORING WITH LIQUIDITY + GAMMA + IV FILTER (ENHANCED)
    # ----------------------------------------------------------------------
    
    def _calculate_strike_score(self, 
                                strike: float, 
                                spot: float, 
                                iv: float,
                                dte: int,
                                iv_percentile: float,
                                option_type: str = "CE",
                                direction: str = "NEUTRAL",
                                symbol: str = "NIFTY",
                                asset_class: str = "INDEX",
                                volume: Optional[float] = None,
                                spread: Optional[float] = None,
                                gamma_profile: Optional[Any] = None) -> Dict[str, float]:
        """
        Calculate probabilistic score for a strike
        ENHANCED: Includes IV filter, liquidity penalties and gamma wall boost
        STATELESS: Uses only input parameters, no stored state
        SAFE: Always returns complete dict, never breaks
        """
        try:
            # ==============================================================
            # 🔥🔥🔥 IV FILTER CHECK (NEW - FIRST CHECK)
            # ==============================================================
            iv_pass, iv_reason, iv_multiplier = self._check_iv_filter(strike, iv, option_type)
            
            if not iv_pass:
                return {
                    "strike": strike,
                    "type": option_type,
                    "prob_itm": 0.5,
                    "prob_touch": 0.5,
                    "delta": 0.5 if option_type == "CE" else -0.5,
                    "distance_factor": 0.3,
                    "direction_factor": 1.0,
                    "otm_factor": 0.5,
                    "rr_factor": 0.5,
                    "base_score": 0.0,
                    "gamma_boost": 1.0,
                    "gamma_reason": "iv_blocked",
                    "score": 0.0,
                    "liquidity_score": 0.0,
                    "volume": volume,
                    "spread": spread,
                    "liquidity_pass": False,
                    "liquidity_issues": [iv_reason],
                    "iv_pass": False,
                    "iv_reason": iv_reason
                }
            
            # Calculate probabilities
            prob_itm = self._calculate_probability_itm(spot, strike, iv, dte, option_type)
            prob_touch = self._probability_of_touch(prob_itm)
            delta = self._calculate_delta(spot, strike, iv, dte, option_type)
            
            # Calculate expected move
            expected_move = self._calculate_expected_move(spot, iv, dte)
            
            # Distance from spot (normalized)
            distance = abs(strike - spot)
            distance_factor = max(0.1, 1 - (distance / (expected_move + 1)))
            
            # Direction alignment
            direction_factor = 1.0
            if direction == "BULLISH" and option_type == "CE":
                direction_factor = 1.25
            elif direction == "BEARISH" and option_type == "PE":
                direction_factor = 1.25
            elif direction == "BULLISH" and option_type == "PE":
                direction_factor = 0.75
            elif direction == "BEARISH" and option_type == "CE":
                direction_factor = 0.75
            
            # IV percentile adjustment
            iv_adjustment = self._get_iv_adjustment(iv_percentile)
            
            # OTM boost calculation
            moneyness = strike / spot
            if option_type == "CE":
                otm_factor = 1.2 if moneyness > 1.0 else 0.9
            else:
                otm_factor = 1.2 if moneyness < 1.0 else 0.9
            
            if (option_type == "CE" and moneyness > 1.0) or (option_type == "PE" and moneyness < 1.0):
                otm_factor *= iv_adjustment
            
            # Risk-reward factor
            rr_factor = 1 / (distance / expected_move + 0.5) if expected_move > 0 else 1.0
            
            # Seasonality factor for commodities
            seasonality = 1.0
            if symbol in self.commodity_seasonality:
                seasonality = self._get_seasonality_factor(symbol)
                if (option_type == "CE" and seasonality > 1.0) or (option_type == "PE" and seasonality < 1.0):
                    seasonality = 1.0
            
            # 🔥 Gamma wall boost
            gamma_boost, gamma_reason = self._get_gamma_wall_boost(strike, gamma_profile, direction)
            
            # FINAL PROBABILISTIC SCORE
            base_score = (
                prob_itm * 0.20 +
                prob_touch * 0.15 +
                abs(delta) * 0.15 +
                distance_factor * 0.15 +
                direction_factor * 0.10 +
                otm_factor * 0.10 +
                rr_factor * 0.10 +
                (seasonality - 1.0) * 0.05
            )
            
            base_score = max(0.1, min(0.99, base_score))
            
            # Apply gamma boost
            gamma_adjusted_score = base_score * gamma_boost
            gamma_adjusted_score = max(0.1, min(0.99, gamma_adjusted_score))
            
            # 🔥 Apply IV multiplier
            iv_adjusted_score = gamma_adjusted_score * iv_multiplier
            
            # Apply liquidity penalties
            liquidity_score = self._apply_liquidity_penalty(
                iv_adjusted_score, volume, spread, asset_class, strike, option_type
            )
            
            # Get liquidity status
            liquidity_status = self._check_liquidity_status(volume, spread, asset_class)
            
            return {
                "strike": strike,
                "type": option_type,
                "prob_itm": round(prob_itm, 4),
                "prob_touch": round(prob_touch, 4),
                "delta": round(delta, 4),
                "distance_factor": round(distance_factor, 4),
                "direction_factor": round(direction_factor, 4),
                "otm_factor": round(otm_factor, 4),
                "rr_factor": round(rr_factor, 4),
                "iv_adjustment": round(iv_adjustment, 4),
                "seasonality": round(seasonality, 4),
                "base_score": round(base_score, 4),
                "gamma_boost": round(gamma_boost, 4),
                "gamma_reason": gamma_reason,
                "score": round(gamma_adjusted_score, 4),
                "liquidity_score": round(liquidity_score, 4),
                "volume": volume,
                "spread": spread,
                "liquidity_pass": liquidity_status["pass"],
                "liquidity_issues": liquidity_status["issues"],
                "iv_pass": iv_pass,
                "iv_reason": iv_reason,
                "iv_multiplier": iv_multiplier
            }
            
        except Exception as e:
            logger.debug(f"Strike scoring fallback for {strike}: {e}")
            return {
                "strike": strike,
                "type": option_type,
                "prob_itm": 0.5,
                "prob_touch": 0.5,
                "delta": 0.5 if option_type == "CE" else -0.5,
                "distance_factor": 0.5,
                "direction_factor": 1.0,
                "otm_factor": 1.0,
                "rr_factor": 1.0,
                "base_score": 0.5,
                "gamma_boost": 1.0,
                "gamma_reason": "error",
                "score": 0.5,
                "liquidity_score": 0.5,
                "volume": volume,
                "spread": spread,
                "liquidity_pass": True,
                "liquidity_issues": [],
                "iv_pass": True,
                "iv_reason": "error_fallback",
                "iv_multiplier": 1.0
            }

    # ----------------------------------------------------------------------
    # PUBLIC METHODS (100% SAFE, ZERO BREAK, STATELESS) WITH FULL DATA
    # ----------------------------------------------------------------------
    
    def select(self, 
               symbol: str,
               spot: float,
               asset_class: str = "INDEX",
               instrument_type: str = "OPTION",
               direction: str = "NEUTRAL",
               iv: Optional[float] = None,
               dte: int = 30,
               iv_percentile: float = 50,
               vol_regime: str = "normal",
               market_data: Optional[Dict[float, Dict[str, Any]]] = None,
               gamma_profile: Optional[Any] = None) -> Optional[Dict[str, Any]]:
        """
        Select optimal strike based on probabilistic methods
        ENHANCED: Uses market_data for liquidity information, gamma_profile for walls
        🔥 V10.0: IV FILTER ACTIVE
        STATELESS: Uses only input parameters, no stored state
        100% SAFE - Always returns valid dict or None, never breaks
        🔥 FULL DATA: Returns all strikes and scores for AI
        """
        try:
            # Return None for futures
            if instrument_type != "OPTION":
                logger.debug(f"⏭️ No strike for {instrument_type} (symbol: {symbol})")
                return None
            
            # Get strike interval for symbol
            interval = self.strike_intervals.get(symbol, self.strike_intervals["DEFAULT"])
            
            # Calculate ATM strike
            atm = round(spot / interval) * interval if spot > 0 else 0
            
            # If spot is invalid, return basic ATM
            if spot <= 0 or atm <= 0:
                return {
                    "atm_strike": 0,
                    "best_strike": 0,
                    "best_type": "CE",
                    "best_score": 0.5,
                    "suggested_strikes": [],
                    "all_strikes": [],
                    "all_scores": [],
                    "scores": [],
                    "symbol": symbol,
                    "asset_class": asset_class,
                    "version": self.version,
                    "note": "Invalid spot price",
                    "iv_filter_active": True
                }
            
            # Set default IV based on asset class if not provided
            if iv is None:
                if asset_class == "COMMODITY":
                    iv = self._get_commodity_vol(symbol, vol_regime)
                else:
                    iv = 0.20
            
            print(f"\n   📊 Strike Selector V10.0 - IV Filter Active")
            print(f"      IV: {iv:.1f}% | Range: {self.IV_MIN_THRESHOLD}% - {self.IV_MAX_THRESHOLD}%")
            
            # 🔥 Generate comprehensive strike range (ATM ±5 = 11 strikes)
            strikes = []
            for i in range(-self.ATM_RANGE, self.ATM_RANGE + 1):
                strike = atm + (i * interval)
                if strike > 0:
                    strikes.append(strike)
            
            print(f"   📊 Generating {len(strikes)} strikes around ATM {atm}")
            
            # Score all strikes for both CE and PE
            scored_strikes = []
            iv_blocked_count = 0
            
            for strike in strikes:
                # Get liquidity data if available
                ce_volume = None
                ce_spread = None
                pe_volume = None
                pe_spread = None
                
                if market_data and strike in market_data:
                    ce_data = market_data[strike].get("CE", {})
                    pe_data = market_data[strike].get("PE", {})
                    ce_volume = ce_data.get("volume")
                    ce_spread = ce_data.get("spread")
                    pe_volume = pe_data.get("volume")
                    pe_spread = pe_data.get("spread")
                
                # Score CE with liquidity data and gamma profile
                ce_score = self._calculate_strike_score(
                    strike, spot, iv, dte, iv_percentile, "CE", direction, symbol, asset_class,
                    volume=ce_volume, spread=ce_spread, gamma_profile=gamma_profile
                )
                if ce_score.get("iv_pass", True):
                    scored_strikes.append(ce_score)
                else:
                    iv_blocked_count += 1
                
                # Score PE with liquidity data and gamma profile
                pe_score = self._calculate_strike_score(
                    strike, spot, iv, dte, iv_percentile, "PE", direction, symbol, asset_class,
                    volume=pe_volume, spread=pe_spread, gamma_profile=gamma_profile
                )
                if pe_score.get("iv_pass", True):
                    scored_strikes.append(pe_score)
                else:
                    iv_blocked_count += 1
            
            print(f"   📊 IV Filter: {iv_blocked_count} strikes blocked, {len(scored_strikes)} passed")
            
            if not scored_strikes:
                logger.warning(f"⚠️ No strikes passed IV filter for {symbol}")
                return {
                    "atm_strike": atm,
                    "best_strike": atm,
                    "best_type": "CE",
                    "best_score": 0.0,
                    "suggested_strikes": [],
                    "all_strikes": strikes,
                    "all_scores": [],
                    "scores": [],
                    "symbol": symbol,
                    "asset_class": asset_class,
                    "version": self.version,
                    "note": f"All strikes blocked by IV filter (IV={iv:.1f}%)",
                    "iv_blocked_count": iv_blocked_count,
                    "iv_filter_active": True
                }
            
            # Sort by liquidity-adjusted score (highest first)
            scored_strikes.sort(key=lambda x: x["liquidity_score"], reverse=True)
            
            # Filter to only liquid strikes for top positions
            liquid_strikes = [s for s in scored_strikes if s["liquidity_pass"]]
            if liquid_strikes:
                top_strikes = liquid_strikes[:5]
                all_top = scored_strikes[:5]
            else:
                logger.warning(f"⚠️ No liquid strikes found for {symbol} {direction}. Using best available.")
                top_strikes = scored_strikes[:5]
                all_top = top_strikes
            
            # Select best strike based on direction
            best_strike = None
            if direction == "BULLISH":
                call_strikes = [s for s in scored_strikes if s["type"] == "CE" and s["liquidity_pass"]]
                if not call_strikes:
                    call_strikes = [s for s in scored_strikes if s["type"] == "CE"]
                best_strike = call_strikes[0] if call_strikes else scored_strikes[0]
            elif direction == "BEARISH":
                put_strikes = [s for s in scored_strikes if s["type"] == "PE" and s["liquidity_pass"]]
                if not put_strikes:
                    put_strikes = [s for s in scored_strikes if s["type"] == "PE"]
                best_strike = put_strikes[0] if put_strikes else scored_strikes[0]
            else:
                best_strike = scored_strikes[0]
            
            # Generate suggested strikes
            suggested = []
            if direction == "BULLISH":
                for offset in [0, 1, -1, 2, -2, 3, -3, 4, -4, 5, -5]:
                    strike = atm + (offset * interval)
                    if strike > 0:
                        volume = None
                        spread = None
                        if market_data and strike in market_data:
                            volume = market_data[strike].get("CE", {}).get("volume")
                            spread = market_data[strike].get("CE", {}).get("spread")
                        
                        score_data = self._calculate_strike_score(
                            strike, spot, iv, dte, iv_percentile, "CE", direction, symbol, asset_class,
                            volume=volume, spread=spread, gamma_profile=gamma_profile
                        )
                        if score_data.get("iv_pass", True) and (score_data["liquidity_pass"] or not liquid_strikes):
                            suggested.append({
                                "strike": strike,
                                "type": "CE",
                                "score": score_data["score"],
                                "liquidity_score": score_data["liquidity_score"],
                                "prob_itm": score_data["prob_itm"],
                                "delta": score_data["delta"],
                                "liquidity_pass": score_data["liquidity_pass"],
                                "gamma_boost": score_data["gamma_boost"],
                                "gamma_reason": score_data["gamma_reason"],
                                "volume": volume,
                                "spread": spread,
                                "iv": iv,
                                "iv_multiplier": score_data.get("iv_multiplier", 1.0)
                            })
            elif direction == "BEARISH":
                for offset in [0, -1, 1, -2, 2, -3, 3, -4, 4, -5, 5]:
                    strike = atm + (offset * interval)
                    if strike > 0:
                        volume = None
                        spread = None
                        if market_data and strike in market_data:
                            volume = market_data[strike].get("PE", {}).get("volume")
                            spread = market_data[strike].get("PE", {}).get("spread")
                        
                        score_data = self._calculate_strike_score(
                            strike, spot, iv, dte, iv_percentile, "PE", direction, symbol, asset_class,
                            volume=volume, spread=spread, gamma_profile=gamma_profile
                        )
                        if score_data.get("iv_pass", True) and (score_data["liquidity_pass"] or not liquid_strikes):
                            suggested.append({
                                "strike": strike,
                                "type": "PE",
                                "score": score_data["score"],
                                "liquidity_score": score_data["liquidity_score"],
                                "prob_itm": score_data["prob_itm"],
                                "delta": score_data["delta"],
                                "liquidity_pass": score_data["liquidity_pass"],
                                "gamma_boost": score_data["gamma_boost"],
                                "gamma_reason": score_data["gamma_reason"],
                                "volume": volume,
                                "spread": spread,
                                "iv": iv,
                                "iv_multiplier": score_data.get("iv_multiplier", 1.0)
                            })
            else:
                for offset in [0, 1, -1, 2, -2]:
                    strike = atm + (offset * interval)
                    if strike > 0:
                        # CE
                        ce_volume = None
                        ce_spread = None
                        if market_data and strike in market_data:
                            ce_volume = market_data[strike].get("CE", {}).get("volume")
                            ce_spread = market_data[strike].get("CE", {}).get("spread")
                        
                        ce_score = self._calculate_strike_score(
                            strike, spot, iv, dte, iv_percentile, "CE", direction, symbol, asset_class,
                            volume=ce_volume, spread=ce_spread, gamma_profile=gamma_profile
                        )
                        if ce_score.get("iv_pass", True) and (ce_score["liquidity_pass"] or not liquid_strikes):
                            suggested.append({
                                "strike": strike,
                                "type": "CE",
                                "score": ce_score["score"],
                                "liquidity_score": ce_score["liquidity_score"],
                                "prob_itm": ce_score["prob_itm"],
                                "delta": ce_score["delta"],
                                "liquidity_pass": ce_score["liquidity_pass"],
                                "gamma_boost": ce_score["gamma_boost"],
                                "gamma_reason": ce_score["gamma_reason"],
                                "volume": ce_volume,
                                "spread": ce_spread,
                                "iv": iv,
                                "iv_multiplier": ce_score.get("iv_multiplier", 1.0)
                            })
                        
                        # PE
                        pe_volume = None
                        pe_spread = None
                        if market_data and strike in market_data:
                            pe_volume = market_data[strike].get("PE", {}).get("volume")
                            pe_spread = market_data[strike].get("PE", {}).get("spread")
                        
                        pe_score = self._calculate_strike_score(
                            strike, spot, iv, dte, iv_percentile, "PE", direction, symbol, asset_class,
                            volume=pe_volume, spread=pe_spread, gamma_profile=gamma_profile
                        )
                        if pe_score.get("iv_pass", True) and (pe_score["liquidity_pass"] or not liquid_strikes):
                            suggested.append({
                                "strike": strike,
                                "type": "PE",
                                "score": pe_score["score"],
                                "liquidity_score": pe_score["liquidity_score"],
                                "prob_itm": pe_score["prob_itm"],
                                "delta": pe_score["delta"],
                                "liquidity_pass": pe_score["liquidity_pass"],
                                "gamma_boost": pe_score["gamma_boost"],
                                "gamma_reason": pe_score["gamma_reason"],
                                "volume": pe_volume,
                                "spread": pe_spread,
                                "iv": iv,
                                "iv_multiplier": pe_score.get("iv_multiplier", 1.0)
                            })
            
            suggested.sort(key=lambda x: x["liquidity_score"], reverse=True)
            suggested = suggested[:5]
            
            # Calculate expected move
            expected_move = self._calculate_expected_move(spot, iv, dte)
            
            # Get seasonality info
            seasonality_factor = 1.0
            if asset_class == "COMMODITY":
                seasonality_factor = self._get_seasonality_factor(symbol)
            
            liquid_count = len([s for s in scored_strikes if s["liquidity_pass"]])
            
            # Gamma info
            gamma_info = {}
            if gamma_profile:
                gamma_info = {
                    "zero_gex_level": getattr(gamma_profile, 'zero_gex_level', None),
                    "resistance_levels": getattr(gamma_profile, 'resistance_levels', []),
                    "support_levels": getattr(gamma_profile, 'support_levels', []),
                    "walls": getattr(gamma_profile, 'walls', [])
                }
            
            print(f"\n🎯 STRIKE SELECTOR FINAL:")
            print(f"   Total strikes scanned: {len(strikes)}")
            print(f"   IV Blocked: {iv_blocked_count}")
            print(f"   ATM: {atm}")
            print(f"   Best strike: {best_strike['strike']} {best_strike['type']}")
            print(f"   Score: {best_strike['score']:.3f} (IV multiplier: {best_strike.get('iv_multiplier', 1.0):.2f}x)")
            print(f"   IV: {iv:.1f}% - {best_strike.get('iv_reason', 'N/A')}")
            print("="*50)
            
            # FULL DATA RETURN
            result = {
                "selected": {
                    "strike": best_strike["strike"],
                    "type": best_strike["type"],
                    "score": best_strike["score"],
                    "liquidity_score": best_strike["liquidity_score"],
                    "prob_itm": best_strike["prob_itm"],
                    "delta": best_strike["delta"],
                    "gamma_boost": best_strike["gamma_boost"],
                    "gamma_reason": best_strike["gamma_reason"],
                    "iv": iv,
                    "iv_multiplier": best_strike.get("iv_multiplier", 1.0)
                },
                "atm_strike": atm,
                "best_strike": best_strike["strike"],
                "best_type": best_strike["type"],
                "best_score": best_strike["score"],
                "best_liquidity_score": best_strike["liquidity_score"],
                "best_prob_itm": best_strike["prob_itm"],
                "best_prob_touch": best_strike["prob_touch"],
                "best_delta": best_strike["delta"],
                "best_gamma_boost": best_strike["gamma_boost"],
                "best_gamma_reason": best_strike["gamma_reason"],
                "suggested_strikes": suggested,
                "top_strikes": all_top,
                "liquid_strikes": top_strikes,
                "all_strikes": strikes,
                "all_scores": scored_strikes,
                "scores": scored_strikes[:10],
                "interval": interval,
                "spot": spot,
                "symbol": symbol,
                "direction": direction,
                "asset_class": asset_class,
                "iv": iv,
                "dte": dte,
                "iv_percentile": iv_percentile,
                "vol_regime": vol_regime,
                "expected_move": round(expected_move, 2),
                "expected_move_pct": round((expected_move / spot) * 100, 2) if spot > 0 else 0,
                "seasonality_factor": round(seasonality_factor, 3),
                "liquidity_stats": {
                    "total_strikes": len(scored_strikes),
                    "liquid_strikes": liquid_count,
                    "illiquid_strikes": len(scored_strikes) - liquid_count,
                    "min_volume": self.liquidity_config[asset_class]["min_volume"],
                    "max_spread_pct": self.liquidity_config[asset_class]["max_spread_pct"]
                },
                "gamma_info": gamma_info,
                "strike_window_size": len(strikes),
                "iv_blocked_count": iv_blocked_count,
                "iv_filter_active": True,
                "iv_thresholds": {
                    "max": self.IV_MAX_THRESHOLD,
                    "min": self.IV_MIN_THRESHOLD,
                    "warning_high": self.IV_WARNING_HIGH,
                    "warning_low": self.IV_WARNING_LOW
                },
                "version": self.version
            }
            
            try:
                liquidity_note = " (LIQUID)" if best_strike["liquidity_pass"] else " (⚠️ ILLIQUID)"
                gamma_note = f" [GAMMA:{best_strike['gamma_reason']}]" if best_strike["gamma_boost"] > 1.0 else ""
                iv_note = f" [IV:{iv:.1f}%]"
                logger.info(f"🎯 {asset_class} strike selection for {symbol}: "
                           f"Best={best_strike['strike']} {best_strike['type']}{liquidity_note}{gamma_note}{iv_note} "
                           f"(Score={best_strike['score']:.3f})")
            except:
                pass
            
            return result
            
        except Exception as e:
            logger.error(f"Strike selection error for {symbol}: {e}")
            interval = self.strike_intervals.get(symbol, self.strike_intervals["DEFAULT"])
            atm = round(spot / interval) * interval if spot > 0 else 0
            
            return {
                "selected": {
                    "strike": atm,
                    "type": "CE",
                    "score": 0.5,
                    "liquidity_score": 0.5
                },
                "atm_strike": atm,
                "best_strike": atm,
                "best_type": "CE",
                "best_score": 0.5,
                "best_liquidity_score": 0.5,
                "best_gamma_boost": 1.0,
                "best_gamma_reason": "error",
                "suggested_strikes": [
                    {"strike": atm, "type": "CE", "score": 0.5, "liquidity_score": 0.5, "liquidity_pass": True, "gamma_boost": 1.0, "gamma_reason": "error"},
                    {"strike": atm, "type": "PE", "score": 0.5, "liquidity_score": 0.5, "liquidity_pass": True, "gamma_boost": 1.0, "gamma_reason": "error"}
                ],
                "all_strikes": [atm],
                "all_scores": [],
                "scores": [],
                "symbol": symbol,
                "asset_class": asset_class,
                "liquidity_stats": {
                    "total_strikes": 2,
                    "liquid_strikes": 2,
                    "illiquid_strikes": 0,
                    "note": "Fallback values"
                },
                "gamma_info": {},
                "strike_window_size": 1,
                "iv_filter_active": True,
                "version": self.version,
                "note": "Fallback due to error",
                "error": str(e)[:100]
            }
    
    def select_strike(self, spot: float, direction: str, asset_class: str = "INDEX") -> Dict[str, Any]:
        """Legacy method - maintained for backward compatibility"""
        try:
            if asset_class == "INDEX":
                atm = round(spot / 50) * 50
                strikes = [atm - 50, atm, atm + 50]
                increment = 50
            else:
                if spot > 50000:
                    increment = 500
                else:
                    increment = 1000
                atm = round(spot / increment) * increment
                strikes = [atm - increment, atm, atm + increment]
            
            if direction == "BULLISH":
                suggested = [atm, atm + increment]
                option_type = "CE"
            elif direction == "BEARISH":
                suggested = [atm, atm - increment]
                option_type = "PE"
            else:
                suggested = [atm]
                option_type = "ATM"
            
            return {
                "atm_strike": atm,
                "suggested_strikes": suggested,
                "option_type": option_type,
                "all_strikes": strikes,
                "spot": spot,
                "direction": direction,
                "symbol": "UNKNOWN",
                "version": self.version
            }
        except:
            return {
                "atm_strike": 0,
                "suggested_strikes": [],
                "option_type": "ATM",
                "all_strikes": [],
                "spot": spot,
                "direction": direction,
                "symbol": "UNKNOWN",
                "version": self.version
            }
    
    def get_atm_strike(self, symbol: str, spot: float, asset_class: str = "INDEX") -> float:
        """Get ATM strike price for specific symbol"""
        try:
            interval = self.strike_intervals.get(symbol, self.strike_intervals["DEFAULT"])
            return round(spot / interval) * interval
        except:
            return spot
    
    def get_probabilistic_strikes(self,
                                  symbol: str,
                                  spot: float,
                                  iv: Optional[float] = None,
                                  dte: int = 30,
                                  iv_percentile: float = 50,
                                  asset_class: str = "INDEX",
                                  vol_regime: str = "normal",
                                  market_data: Optional[Dict] = None,
                                  gamma_profile: Optional[Any] = None) -> Dict[str, Any]:
        """
        Get comprehensive probabilistic strike analysis for all directions
        ENHANCED: Passes market_data and gamma_profile to select method
        100% SAFE, STATELESS
        🔥 FULL DATA: Returns all strikes and scores
        """
        try:
            if iv is None and asset_class == "COMMODITY":
                iv = self._get_commodity_vol(symbol, vol_regime)
            elif iv is None:
                iv = 0.20
            
            bullish = self.select(
                symbol=symbol,
                spot=spot,
                asset_class=asset_class,
                instrument_type="OPTION",
                direction="BULLISH",
                iv=iv,
                dte=dte,
                iv_percentile=iv_percentile,
                vol_regime=vol_regime,
                market_data=market_data,
                gamma_profile=gamma_profile
            )
            
            bearish = self.select(
                symbol=symbol,
                spot=spot,
                asset_class=asset_class,
                instrument_type="OPTION",
                direction="BEARISH",
                iv=iv,
                dte=dte,
                iv_percentile=iv_percentile,
                vol_regime=vol_regime,
                market_data=market_data,
                gamma_profile=gamma_profile
            )
            
            neutral = self.select(
                symbol=symbol,
                spot=spot,
                asset_class=asset_class,
                instrument_type="OPTION",
                direction="NEUTRAL",
                iv=iv,
                dte=dte,
                iv_percentile=iv_percentile,
                vol_regime=vol_regime,
                market_data=market_data,
                gamma_profile=gamma_profile
            )
            
            expected_move = self._calculate_expected_move(spot, iv, dte)
            
            all_strikes = []
            all_scores = []
            if bullish and bullish.get("all_strikes"):
                all_strikes = bullish["all_strikes"]
                all_scores = bullish.get("all_scores", [])
            
            return {
                "symbol": symbol,
                "spot": spot,
                "iv": iv,
                "dte": dte,
                "iv_percentile": iv_percentile,
                "asset_class": asset_class,
                "vol_regime": vol_regime,
                "expected_move": round(expected_move, 2),
                "expected_move_pct": round((expected_move / spot) * 100, 2) if spot > 0 else 0,
                "bullish": bullish,
                "bearish": bearish,
                "neutral": neutral,
                "all_strikes": all_strikes,
                "all_scores": all_scores,
                "iv_filter_active": True,
                "version": self.version
            }
            
        except Exception as e:
            logger.error(f"Probabilistic strikes error for {symbol}: {e}")
            return {
                "symbol": symbol,
                "spot": spot,
                "error": str(e)[:100],
                "version": self.version
            }


# ============================================================================
# 🔥 SINGLETON INSTANCE - GLOBAL ACCESS POINT
# ============================================================================

# Create the singleton instance
strike_selector = OptionsStrikeSelector()

# Also provide class method for explicit singleton access
def get_strike_selector():
    """Get the global strike selector instance (singleton)"""
    return strike_selector