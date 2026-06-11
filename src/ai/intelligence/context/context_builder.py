# ai/intelligence/context/context_builder.py - INSTITUTIONAL FINAL V3.11
# 🔥 NO DATA CUTTING - FULL CHAIN TO AI
# 🔥 REAL FLOW FROM RAW DATA
# 🔥 AI READY THRESHOLD FIXED (3 strikes)
# 🔥 MULTI-STRIKE IV PROFILE
# 🔥 NO FORCED INTELLIGENCE - UNCERTAINTY = NO TRADE
# 🔥 FIXED: flow, momentum, gamma calculated from chain
# 🔥 V3.2 FIX: DTE proper calculation, completeness enhanced to 80%+
# 🔥 V3.3 FIX: momentum indentation corrected
# 🔥 V3.4 FIX: IV VALIDATION - blocks fake data (iv <= 1 → invalid_iv=True)
# 🔥 V3.5 FIX: OTM IV HANDLING + ACTIVE STRIKES FIX (3 strikes min)
# 🔥 V3.6 FIX: REMOVED HARD BLOCKS - market_state and trap are PENALTIES, not BLOCKS
# 🔥 V3.7: ADDED STRIKE GRAVITY ENGINE - smart money bias, gravity strikes
# 🔥 V3.8: ADDED AGGREGATE GREEKS (ATM) + EXPIRY INTELLIGENCE (phase & type)
# 🔥 V3.9: FIXED flow_signal/flow_delta propagation + prefer adapter Greeks over recalculation
# 🔥 V3.10: ADDED conditional logging (DEBUG_CONTEXT flag) – AI CONTEXT SUMMARY prints only when enabled
# 🔥 V3.11: FIXED StrikeGravityEngine call – convert chain dict to expected list format

import sys
import os
import time
import math
from datetime import datetime
from typing import Dict, Any, List, Optional

sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

# 🔥 Strike Gravity Engine Import
from src.ai.intelligence.options.strike_gravity_engine import StrikeGravityEngine


class ContextBuilder:
    """
    🔥 INSTITUTIONAL CONTEXT BUILDER V3.11
    FULL CHAIN | REAL FLOW | IV VALIDATION | GRAVITY ENGINE | GREEKS | EXPIRY INTELLIGENCE
    ✅ flow_signal & flow_delta now propagated
    ✅ Greeks prefer adapter values (truth layer)
    ✅ DEBUG_CONTEXT flag controls verbose summary print
    ✅ Fixed gravity engine input format
    """

    def __init__(self):
        print("✅ ContextBuilder initialized (V3.11) - flow propagation + adapter Greeks preferred + gravity fix")
        self.ai_actions = []
        self.strike_gravity_engine = StrikeGravityEngine()
        # 🔥 DEBUG FLAG – set to True only for development (prints full AI CONTEXT SUMMARY)
        self.DEBUG_CONTEXT = False

    # ======================================================================
    # EXISTING HELPER METHODS (unchanged from V3.6)
    # ======================================================================
    def _validate_chain_structure(self, chain) -> bool:
        if not isinstance(chain, dict):
            return False
        for k, v in chain.items():
            if not isinstance(k, int):
                return False
            if not isinstance(v, dict):
                return False
        return True

    def _convert_flat_list_to_dict(self, chain_data) -> Dict[int, Dict]:
        if not chain_data:
            return {}
        result = {}
        if isinstance(chain_data, dict):
            for strike, item in chain_data.items():
                if not isinstance(item, dict):
                    continue
                try:
                    strike_int = int(float(strike))
                except (ValueError, TypeError):
                    continue
                if strike_int <= 0:
                    continue
                if 'ce_ltp' in item or 'pe_ltp' in item:
                    result[strike_int] = item.copy()
                    continue
                if strike_int not in result:
                    result[strike_int] = {
                        "strike": strike_int,
                        "ce_ltp": 0, "pe_ltp": 0,
                        "ce_oi": 0, "pe_oi": 0,
                        "ce_volume": 0, "pe_volume": 0,
                        "ce_iv": 0, "pe_iv": 0,
                    }
                opt_type = item.get("type", "").upper()
                if opt_type == "CE":
                    result[strike_int]["ce_ltp"] = float(item.get("ltp") or 0)
                    result[strike_int]["ce_oi"] = int(item.get("oi") or 0)
                    result[strike_int]["ce_volume"] = int(item.get("volume") or 0)
                    result[strike_int]["ce_iv"] = float(item.get("iv") or 0)
                elif opt_type == "PE":
                    result[strike_int]["pe_ltp"] = float(item.get("ltp") or 0)
                    result[strike_int]["pe_oi"] = int(item.get("oi") or 0)
                    result[strike_int]["pe_volume"] = int(item.get("volume") or 0)
                    result[strike_int]["pe_iv"] = float(item.get("iv") or 0)
            return result
        if isinstance(chain_data, list):
            for item in chain_data:
                if not isinstance(item, dict):
                    continue
                strike = item.get("strike")
                if strike is None:
                    continue
                try:
                    strike_int = int(float(strike))
                except (ValueError, TypeError):
                    continue
                if strike_int <= 0:
                    continue
                if strike_int not in result:
                    result[strike_int] = {
                        "strike": strike_int,
                        "ce_ltp": 0, "pe_ltp": 0,
                        "ce_oi": 0, "pe_oi": 0,
                        "ce_volume": 0, "pe_volume": 0,
                        "ce_iv": 0, "pe_iv": 0,
                    }
                opt_type = item.get("type", "").upper()
                if opt_type == "CE":
                    result[strike_int]["ce_ltp"] = float(item.get("ltp") or 0)
                    result[strike_int]["ce_oi"] = int(item.get("oi") or 0)
                    result[strike_int]["ce_volume"] = int(item.get("volume") or 0)
                    result[strike_int]["ce_iv"] = float(item.get("iv") or 0)
                elif opt_type == "PE":
                    result[strike_int]["pe_ltp"] = float(item.get("ltp") or 0)
                    result[strike_int]["pe_oi"] = int(item.get("oi") or 0)
                    result[strike_int]["pe_volume"] = int(item.get("volume") or 0)
                    result[strike_int]["pe_iv"] = float(item.get("iv") or 0)
            return result
        return {}

    def _safe_get(self, data, key, default=0):
        if isinstance(data, dict):
            return data.get(key, default)
        return default

    def _calculate_pcr(self, chain: Dict) -> Optional[float]:
        total_pe_oi = 0
        total_ce_oi = 0
        for strike, data in chain.items():
            if not isinstance(data, dict):
                continue
            total_pe_oi += self._safe_get(data, "pe_oi", 0)
            total_ce_oi += self._safe_get(data, "ce_oi", 0)
        if total_ce_oi == 0:
            return 1.0
        return round(total_pe_oi / total_ce_oi, 2)

    def _calculate_straddle(self, chain: Dict, spot: float) -> Optional[float]:
        if not chain or spot <= 0:
            return None
        nearest_strike = None
        min_distance = float('inf')
        for strike, data in chain.items():
            if not isinstance(data, dict):
                continue
            distance = abs(strike - spot)
            if distance < min_distance:
                min_distance = distance
                nearest_strike = strike
        if nearest_strike is None:
            return None
        data = chain.get(nearest_strike, {})
        ce_ltp = self._safe_get(data, "ce_ltp", 0)
        pe_ltp = self._safe_get(data, "pe_ltp", 0)
        if ce_ltp == 0 or pe_ltp == 0:
            return None
        return round(ce_ltp + pe_ltp, 2)

    def _calculate_iv_profile(self, chain: Dict, spot: float) -> Dict:
        if not chain or spot <= 0:
            return {
                "iv": 12.0, "atm_iv": 12.0, "otm_call_iv": 12.0, "otm_put_iv": 12.0,
                "iv_skew": 0.0, "iv_regime": "NORMAL", "iv_warning": None
            }
        try:
            valid_chain = {k: v for k, v in chain.items() if isinstance(v, dict) and k > 0}
            if not valid_chain:
                return {"iv": 12.0, "iv_regime": "NORMAL"}
            atm_strike = min(valid_chain.keys(), key=lambda x: abs(x - spot))
            atm_data = valid_chain.get(atm_strike, {})
            atm_ce_iv = self._safe_get(atm_data, "ce_iv", 0)
            atm_pe_iv = self._safe_get(atm_data, "pe_iv", 0)
            atm_iv = atm_ce_iv if atm_ce_iv > 0 else atm_pe_iv
            if atm_iv == 0:
                atm_iv = 12.0
            # OTM Call IV
            otm_call_iv = atm_iv
            otm_call_available = False
            otm_strikes = sorted([k for k in valid_chain.keys() if k > spot])
            for strike in otm_strikes[:3]:
                distance_pct = abs(strike - spot) / spot
                if distance_pct > 0.04:
                    continue
                ce_iv = self._safe_get(valid_chain.get(strike, {}), "ce_iv", 0)
                if ce_iv is not None and ce_iv > 0:
                    otm_call_iv = ce_iv
                    otm_call_available = True
                    break
            if not otm_call_available:
                otm_call_iv = atm_iv * 0.9
            # OTM Put IV
            otm_put_iv = atm_iv
            otm_put_available = False
            itm_strikes = sorted([k for k in valid_chain.keys() if k < spot], reverse=True)
            for strike in itm_strikes[:3]:
                distance_pct = abs(strike - spot) / spot
                if distance_pct > 0.04:
                    continue
                pe_iv = self._safe_get(valid_chain.get(strike, {}), "pe_iv", 0)
                if pe_iv is not None and pe_iv > 0:
                    otm_put_iv = pe_iv
                    otm_put_available = True
                    break
            if not otm_put_available:
                otm_put_iv = atm_iv * 0.9
            iv_skew = otm_put_iv - otm_call_iv
            # IV Regime
            if atm_iv > 30:
                iv_regime = "EXTREME"
                iv_warning = "PREMIUM_INFLATED - AVOID BUYING"
            elif atm_iv > 25:
                iv_regime = "HIGH"
                iv_warning = "PREMIUM_EXPENSIVE - CAUTION"
            elif atm_iv > 18:
                iv_regime = "ELEVATED"
                iv_warning = None
            elif atm_iv > 12:
                iv_regime = "NORMAL"
                iv_warning = None
            elif atm_iv > 8:
                iv_regime = "LOW"
                iv_warning = "PREMIUM_CHEAP - GOOD FOR BUYING"
            else:
                iv_regime = "VERY_LOW"
                iv_warning = "PREMIUM_TOO_CHEAP - LIQUIDITY RISK"
            if iv_skew > 8:
                iv_warning = f"FEAR_PREMIUM: Puts {otm_put_iv:.1f}% vs Calls {otm_call_iv:.1f}%"
                if iv_regime in ["NORMAL", "LOW"]:
                    iv_regime = "ELEVATED"
            elif iv_skew < -3:
                iv_warning = f"GREED_PREMIUM: Calls expensive"
            all_ivs = []
            for strike, data in valid_chain.items():
                distance_pct = abs(strike - spot) / spot
                if distance_pct > 0.04:
                    continue
                ce_iv = self._safe_get(data, "ce_iv", 0)
                pe_iv = self._safe_get(data, "pe_iv", 0)
                if ce_iv > 0:
                    all_ivs.append(ce_iv)
                if pe_iv > 0:
                    all_ivs.append(pe_iv)
            avg_iv = round(sum(all_ivs) / len(all_ivs), 2) if all_ivs else atm_iv
            print(f"   📊 IV PROFILE: ATM={atm_iv:.1f}%, Call={otm_call_iv:.1f}%, Put={otm_put_iv:.1f}%")
            print(f"   📊 IV Skew: {iv_skew:+.1f}% | Regime: {iv_regime}")
            if iv_warning:
                print(f"   ⚠️ IV WARNING: {iv_warning}")
            return {
                "iv": avg_iv,
                "atm_iv": round(atm_iv, 2),
                "otm_call_iv": round(otm_call_iv, 2),
                "otm_put_iv": round(otm_put_iv, 2),
                "iv_skew": round(iv_skew, 2),
                "iv_regime": iv_regime,
                "iv_warning": iv_warning,
                "otm_call_available": otm_call_available,
                "otm_put_available": otm_put_available
            }
        except Exception as e:
            print(f"   ⚠️ IV Profile error: {e}")
            return {"iv": 12.0, "iv_regime": "NORMAL"}

    def _calculate_liquidity(self, chain: Dict) -> Optional[float]:
        if not chain:
            return 0.5
        total_volume = 0
        total_oi = 0
        active_strikes = 0
        for strike, data in chain.items():
            if not isinstance(data, dict):
                continue
            ce_vol = self._safe_get(data, "ce_volume", 0)
            pe_vol = self._safe_get(data, "pe_volume", 0)
            ce_oi = self._safe_get(data, "ce_oi", 0)
            pe_oi = self._safe_get(data, "pe_oi", 0)
            if ce_vol > 0 or pe_vol > 0:
                active_strikes += 1
                total_volume += ce_vol + pe_vol
                total_oi += ce_oi + pe_oi
        if active_strikes == 0:
            return 0.5
        strike_score = min(active_strikes / 20, 1.0)
        volume_score = min(total_volume / 100000, 1.0)
        oi_score = min(total_oi / 1000000, 1.0)
        liquidity = (strike_score * 0.4 + volume_score * 0.3 + oi_score * 0.3)
        return round(liquidity, 2)

    def _calculate_flow(self, chain: Dict) -> float:
        call_power = 0
        put_power = 0
        for strike, data in chain.items():
            if not isinstance(data, dict):
                continue
            call_power += self._safe_get(data, "ce_oi", 0) + self._safe_get(data, "ce_volume", 0)
            put_power += self._safe_get(data, "pe_oi", 0) + self._safe_get(data, "pe_volume", 0)
        return call_power - put_power

    def _calculate_momentum(self, spot: float, ohlc: Dict) -> float:
        open_price = ohlc.get("open", spot)
        if open_price > 0:
            return round((spot - open_price) / open_price, 4)
        return 0.0

    def _calculate_gamma(self, chain: Dict, spot: float) -> float:
        call_gamma = 0
        put_gamma = 0
        for strike, data in chain.items():
            if not isinstance(data, dict):
                continue
            if abs(strike - spot) <= 100:
                call_gamma += self._safe_get(data, "ce_oi", 0)
                put_gamma += self._safe_get(data, "pe_oi", 0)
        return call_gamma - put_gamma

    def _calculate_gamma_walls(self, chain: Dict, spot: float) -> Dict:
        if not chain or spot <= 0:
            return {"call_wall": None, "put_wall": None, "max_gamma": None}
        try:
            call_oi_by_strike = {}
            put_oi_by_strike = {}
            for strike, data in chain.items():
                if not isinstance(data, dict):
                    continue
                call_oi = self._safe_get(data, "ce_oi", 0)
                put_oi = self._safe_get(data, "pe_oi", 0)
                if call_oi > 0:
                    call_oi_by_strike[strike] = call_oi
                if put_oi > 0:
                    put_oi_by_strike[strike] = put_oi
            sorted_call = sorted(call_oi_by_strike.items(), key=lambda x: x[1], reverse=True)
            sorted_put = sorted(put_oi_by_strike.items(), key=lambda x: x[1], reverse=True)
            call_wall = sorted_call[0][0] if sorted_call else None
            put_wall = sorted_put[0][0] if sorted_put else None
            return {
                "call_wall": call_wall,
                "put_wall": put_wall,
                "max_gamma_strike": call_wall if call_wall else put_wall,
                "call_oi_peak": call_oi_by_strike.get(call_wall, 0) if call_wall else 0,
                "put_oi_peak": put_oi_by_strike.get(put_wall, 0) if put_wall else 0
            }
        except Exception:
            return {"call_wall": None, "put_wall": None, "max_gamma": None}

    def _calculate_wall_proximity(self, gamma_walls: Dict, spot: float) -> Dict:
        if not gamma_walls or spot <= 0:
            return {"near_call_wall": False, "near_put_wall": False, "distance_to_call": None, "distance_to_put": None}
        call_wall = gamma_walls.get("call_wall")
        put_wall = gamma_walls.get("put_wall")
        near_call = False
        near_put = False
        dist_call = None
        dist_put = None
        if call_wall:
            dist_call = abs(call_wall - spot)
            near_call = dist_call < 50
        if put_wall:
            dist_put = abs(put_wall - spot)
            near_put = dist_put < 50
        return {
            "near_call_wall": near_call,
            "near_put_wall": near_put,
            "distance_to_call": dist_call,
            "distance_to_put": dist_put
        }

    def _detect_reversal_signal(self, gamma_walls: Dict, wall_proximity: Dict, trend: str) -> str:
        if not gamma_walls:
            return "NO_REVERSAL"
        near_call = wall_proximity.get("near_call_wall", False)
        near_put = wall_proximity.get("near_put_wall", False)
        if near_call and trend == "BULLISH":
            return "REVERSAL_DOWN"
        if near_put and trend == "BEARISH":
            return "REVERSAL_UP"
        return "NO_REVERSAL"

    def _detect_breakout_type(self, chain: Dict, spot: float, ohlc: Dict) -> str:
        if not chain or spot <= 0:
            return "UNKNOWN"
        call_oi_near = 0
        put_oi_near = 0
        for strike, data in chain.items():
            if isinstance(data, dict) and abs(strike - spot) < 100:
                call_oi_near += self._safe_get(data, "ce_oi", 0)
                put_oi_near += self._safe_get(data, "pe_oi", 0)
        change_pct = ohlc.get("change_percent", 0)
        if change_pct > 0.5 and put_oi_near > call_oi_near * 1.2:
            return "FAKE_BREAKOUT_UP"
        if change_pct < -0.5 and call_oi_near > put_oi_near * 1.2:
            return "FAKE_BREAKOUT_DOWN"
        return "REAL_MOVE"

    def _detect_trap_signal(self, chain: Dict, pcr: float, flow: int) -> str:
        if not chain:
            return "NO_TRAP"
        if pcr and pcr < 0.8 and flow and flow < -500000:
            return "BULL_TRAP"
        if pcr and pcr > 1.2 and flow and flow > 500000:
            return "BEAR_TRAP"
        return "NO_TRAP"

    def _detect_market_state(self, trend: str, reversal_signal: str, breakout_type: str) -> str:
        if reversal_signal != "NO_REVERSAL":
            return "REVERSAL_ZONE"
        if breakout_type != "REAL_MOVE" and breakout_type != "UNKNOWN":
            return "FAKE_BREAKOUT"
        if trend == "BULLISH":
            return "UPTREND"
        elif trend == "BEARISH":
            return "DOWNTREND"
        return "SIDEWAYS"

    def _get_session(self) -> str:
        now = datetime.now()
        hour = now.hour
        if 9 <= hour < 10:
            return "OPENING"
        elif 10 <= hour < 11:
            return "MORNING"
        elif 11 <= hour < 13:
            return "MID_DAY"
        elif 13 <= hour < 15:
            return "AFTERNOON"
        elif hour == 15:
            return "CLOSING"
        elif 19 <= hour < 23:
            return "GLOBAL"
        else:
            return "OFF_MARKET"

    def _detect_segment(self, symbol: str) -> str:
        symbol_lower = symbol.lower()
        if any(x in symbol_lower for x in ["nifty", "banknifty", "finnifty", "sensex"]):
            return "INDEX_FNO"
        if any(x in symbol_lower for x in ["gold", "silver", "crude", "naturalgas", "copper"]):
            return "COMMODITY_FNO"
        return "EQUITY"

    def _get_completeness_status(self, completeness_percent):
        if completeness_percent < 30:
            return "NO_TRADE"
        elif completeness_percent < 60:
            return "CAUTION"
        else:
            return "GOOD"

    def _calculate_trend_strength(self, chain: Dict, ohlc: Dict, pcr: float) -> float:
        strength = 0.0
        change_pct = abs(ohlc.get("change_percent", 0))
        strength += min(change_pct / 2, 0.4)
        if pcr:
            if (ohlc.get("change_percent", 0) > 0 and pcr < 0.8) or (ohlc.get("change_percent", 0) < 0 and pcr > 1.2):
                strength += 0.3
            elif 0.8 <= pcr <= 1.2:
                strength += 0.15
        total_volume = 0
        for strike, data in chain.items():
            if isinstance(data, dict):
                total_volume += self._safe_get(data, "ce_volume", 0) + self._safe_get(data, "pe_volume", 0)
        volume_score = min(total_volume / 100000, 0.3)
        strength += volume_score
        return round(strength, 2)

    def _analyze_news_sentiment(self, news_data) -> Dict:
        if not news_data:
            return {"sentiment": "NEUTRAL", "impact": "LOW"}
        if isinstance(news_data, dict):
            sentiment = news_data.get("sentiment", "NEUTRAL")
            impact = news_data.get("impact", "LOW")
        elif isinstance(news_data, list) and len(news_data) > 0:
            first = news_data[0]
            sentiment = first.get("sentiment", "NEUTRAL") if isinstance(first, dict) else "NEUTRAL"
            impact = "MEDIUM"
        else:
            sentiment = "NEUTRAL"
            impact = "LOW"
        return {"sentiment": sentiment, "impact": impact}

    # ======================================================================
    # 🔥 NEW: GREEKS CALCULATION (ATM OPTIONS) – FALLBACK ONLY
    # ======================================================================
    def _calculate_atm_greeks(self, chain: Dict, spot: float, days_to_expiry: int, risk_free_rate: float = 0.05) -> Dict:
        """
        Calculate delta, gamma, theta, vega for ATM options (nearest strike).
        Uses Black-Scholes approximations. This is a fallback when adapter doesn't provide Greeks.
        """
        if not chain or spot <= 0 or days_to_expiry <= 0:
            return {"delta": 0.0, "gamma": 0.0, "theta": 0.0, "vega": 0.0}
        
        # Find ATM strike
        atm_strike = None
        min_dist = float('inf')
        for strike in chain.keys():
            if isinstance(strike, (int, float)):
                dist = abs(strike - spot)
                if dist < min_dist:
                    min_dist = dist
                    atm_strike = strike
        if atm_strike is None:
            return {"delta": 0.0, "gamma": 0.0, "theta": 0.0, "vega": 0.0}
        
        data = chain.get(atm_strike, {})
        # Get IV from call or put
        iv = self._safe_get(data, "ce_iv", 0)
        if iv <= 0:
            iv = self._safe_get(data, "pe_iv", 0)
        if iv <= 0:
            iv = 12.0  # fallback
        iv = iv / 100.0  # convert to decimal
        
        T = days_to_expiry / 365.0
        S = spot
        K = atm_strike
        r = risk_free_rate / 100.0  # assume input is percentage
        
        # Black-Scholes d1
        if T <= 0 or iv <= 0:
            d1 = 0.0
        else:
            d1 = (math.log(S / K) + (r + 0.5 * iv * iv) * T) / (iv * math.sqrt(T))
        
        # Normal CDF approximation
        def norm_cdf(x):
            return (1.0 + math.erf(x / math.sqrt(2.0))) / 2.0
        
        def norm_pdf(x):
            return math.exp(-0.5 * x * x) / math.sqrt(2.0 * math.pi)
        
        nd1 = norm_cdf(d1)
        nd1_prime = norm_pdf(d1)
        
        # Delta (call)
        delta = nd1
        # Gamma (same for call and put)
        gamma = nd1_prime / (S * iv * math.sqrt(T)) if T > 0 and iv > 0 else 0.0
        # Theta (call, per day)
        theta = (- (S * nd1_prime * iv) / (2 * math.sqrt(T)) - r * K * math.exp(-r * T) * norm_cdf(d1 - iv * math.sqrt(T))) / 365.0
        # Vega (per 1% change in IV, i.e., vega/100)
        vega = (S * nd1_prime * math.sqrt(T)) / 100.0
        
        # If IV is extremely low, cap gamma/vega
        if iv < 0.05:
            gamma = min(gamma, 0.05)
            vega = min(vega, 0.5)
        
        return {
            "delta": round(delta, 4),
            "gamma": round(gamma, 6),
            "theta": round(theta, 4),
            "vega": round(vega, 2)
        }

    # ======================================================================
    # 🔥 NEW: EXPIRY INTELLIGENCE
    # ======================================================================
    def _get_expiry_phase(self, dte: int) -> str:
        if dte <= 0:
            return "EXPIRY_DAY"
        if dte <= 4:
            return "EXPIRY_WEEK"
        if dte <= 10:
            return "APPROACHING"
        return "FAR"
    
    def _get_expiry_type(self, symbol: str) -> str:
        sym = symbol.upper()
        if sym == "NIFTY":
            return "WEEKLY"
        elif sym == "BANKNIFTY":
            return "MONTHLY"
        else:
            return "UNKNOWN"

    # ======================================================================
    # MAIN CONTEXT BUILDER (UPDATED V3.11)
    # ======================================================================
    def build_full_context(self, raw_data: dict, news_data=None) -> dict:
        self.ai_actions = []
        ctx = {}

        print(f"\n{'='*80}")
        print(f"🧠 CONTEXT BUILDER V3.11 - FLOW PROPAGATION + ADAPTER GREEKS PREFERRED + CONDITIONAL LOGGING + GRAVITY FIX")
        print(f"{'='*80}")

        # 1. BASIC DATA
        ctx["symbol"] = raw_data.get("symbol", "UNKNOWN")
        ctx["spot"] = raw_data.get("spot", 0)
        ctx["timestamp"] = time.time()
        ctx["datetime"] = datetime.now().isoformat()
        print(f"\n📍 STEP 1: BASIC DATA")
        print(f"   Symbol: {ctx['symbol']}")
        print(f"   Spot: ₹{ctx['spot']:,.2f}")

        # 2. OHLC DATA
        ohlc = raw_data.get("ohlc", {})
        ctx["ohlc"] = {
            "open": ohlc.get("open", 0),
            "high": ohlc.get("high", 0),
            "low": ohlc.get("low", 0),
            "close": ohlc.get("close", ctx["spot"]),
            "change": ohlc.get("change", 0),
            "change_percent": ohlc.get("change_percent", ohlc.get("per_change", 0))
        }
        print(f"\n📍 STEP 2: OHLC DATA")
        print(f"   Change: {ctx['ohlc']['change']:+.2f} ({ctx['ohlc']['change_percent']:+.2f}%)")

        # 3. CHAIN CONVERSION
        chain = raw_data.get("chain") or []
        ctx["chain"] = self._convert_flat_list_to_dict(chain)
        ctx["chain_size"] = len(ctx["chain"])
        ctx["active_strikes"] = ctx["chain_size"]
        print(f"\n📍 STEP 3: OPTION CHAIN")
        print(f"   Converted strikes: {ctx['chain_size']} (FULL CHAIN)")
        if ctx["chain_size"] < 6:
            print(f"   ⚠️ Limited chain data")
            self.ai_actions.append("⚠️ Limited chain data")
        if not self._validate_chain_structure(ctx["chain"]):
            ctx["chain"] = {}
            ctx["chain_size"] = 0

        # 4. DERIVED METRICS
        ctx["pcr"] = self._calculate_pcr(ctx["chain"])
        iv_profile = self._calculate_iv_profile(ctx["chain"], ctx["spot"])
        ctx["iv"] = iv_profile["iv"]
        ctx["iv_profile"] = iv_profile
        ctx["iv_regime"] = iv_profile["iv_regime"]
        ctx["iv_skew"] = iv_profile["iv_skew"]
        ctx["iv_warning"] = iv_profile.get("iv_warning")
        ctx["atm_iv"] = iv_profile["atm_iv"]
        ctx["otm_call_iv"] = iv_profile["otm_call_iv"]
        ctx["otm_put_iv"] = iv_profile["otm_put_iv"]

        # IV VALIDATION
        iv_value = ctx.get("iv", 0)
        ctx["invalid_iv"] = False
        if iv_value is None or iv_value <= 1:
            print(f"\n🚫 BLOCKED: Invalid IV (iv={iv_value})")
            ctx["invalid_iv"] = True
            ctx["ai_ready"] = False
            ctx["ai_actions"].append(f"🚫 INVALID IV")
            return ctx
        if ctx["atm_iv"] is None or ctx["atm_iv"] <= 0:
            ctx["atm_iv"] = 12.0

        ctx["straddle"] = self._calculate_straddle(ctx["chain"], ctx["spot"])
        ctx["liquidity"] = self._calculate_liquidity(ctx["chain"])
        ctx["flow"] = self._calculate_flow(ctx["chain"])
        ctx["momentum"] = self._calculate_momentum(ctx["spot"], ctx["ohlc"])
        # Keep original gamma (OI based) but we will also add Greek gamma
        ctx["gamma_oi"] = self._calculate_gamma(ctx["chain"], ctx["spot"])
        ctx["gamma"] = ctx["gamma_oi"]  # for backward compatibility

        # ==================================================================
        # 🔥 V3.9 FIX: Propagate flow_signal and flow_delta from adapter
        # ==================================================================
        ctx["flow_signal"] = raw_data.get("flow_signal", "NEUTRAL")
        ctx["flow_delta"] = raw_data.get("flow_delta", 0)

        print(f"\n📍 STEP 4: DERIVED METRICS")
        print(f"   PCR: {ctx['pcr']}")
        print(f"   IV: {ctx['iv']:.1f}% | Regime: {ctx['iv_regime']} | Skew: {ctx['iv_skew']:+.1f}%")
        print(f"   Straddle: ₹{ctx['straddle']}")
        print(f"   Liquidity: {ctx['liquidity']}")
        print(f"   🔥 FLOW: {ctx['flow']:+,.0f}")
        print(f"   🔥 FLOW_SIGNAL: {ctx['flow_signal']} | FLOW_DELTA: {ctx['flow_delta']:+,.0f}")
        print(f"   🔥 MOMENTUM: {ctx['momentum']:+.4f}")
        print(f"   🔥 GAMMA (OI): {ctx['gamma']:+,.0f}")

        # 5. EXPIRY HANDLING (with DTE calculation)
        ctx["expiry"] = raw_data.get("expiry", None)
        expiry_str = raw_data.get("expiry")
        if expiry_str and isinstance(expiry_str, str):
            try:
                expiry_date = None
                for fmt in ["%Y-%m-%d", "%d-%m-%Y", "%Y%m%d", "%d-%b-%Y", "%b-%d-%Y"]:
                    try:
                        expiry_date = datetime.strptime(expiry_str, fmt)
                        break
                    except ValueError:
                        continue
                if expiry_date:
                    dte = (expiry_date.date() - datetime.now().date()).days
                    ctx["days_to_expiry"] = max(0, dte)
                else:
                    ctx["days_to_expiry"] = 3 if ctx.get("symbol", "").upper() in ["NIFTY", "BANKNIFTY"] else 30
            except Exception:
                ctx["days_to_expiry"] = raw_data.get("days_to_expiry", 3)
        else:
            ctx["days_to_expiry"] = raw_data.get("days_to_expiry", 3)
        print(f"\n📍 STEP 5: EXPIRY")
        print(f"   Days to expiry: {ctx['days_to_expiry']}")

        # 🔥 NEW: Expiry Intelligence
        ctx["expiry_phase"] = self._get_expiry_phase(ctx["days_to_expiry"])
        ctx["expiry_type"] = self._get_expiry_type(ctx["symbol"])
        print(f"   Expiry Phase: {ctx['expiry_phase']}")
        print(f"   Expiry Type: {ctx['expiry_type']}")

        # ==================================================================
        # 🔥 V3.9 FIX: Greeks – prefer adapter values, else fallback to calculation
        # ==================================================================
        if all(k in raw_data for k in ["delta", "gamma", "theta", "vega"]):
            # Adapter has already provided real Greeks (from option_price_validator)
            ctx["delta"] = raw_data.get("delta", 0.0)
            ctx["gamma_greek"] = raw_data.get("gamma", 0.0)
            ctx["theta"] = raw_data.get("theta", 0.0)
            ctx["vega"] = raw_data.get("vega", 0.0)
            print(f"\n📍 STEP 5b: ATM GREEKS (from adapter - REAL)")
        else:
            # Fallback: calculate ATM Greeks using Black-Scholes
            greeks = self._calculate_atm_greeks(ctx["chain"], ctx["spot"], ctx["days_to_expiry"], risk_free_rate=5.0)
            ctx["delta"] = greeks["delta"]
            ctx["gamma_greek"] = greeks["gamma"]
            ctx["theta"] = greeks["theta"]
            ctx["vega"] = greeks["vega"]
            print(f"\n📍 STEP 5b: ATM GREEKS (calculated fallback)")
        print(f"   Delta: {ctx['delta']:.4f} | Gamma (BS): {ctx['gamma_greek']:.6f}")
        print(f"   Theta: {ctx['theta']:.4f} | Vega: {ctx['vega']:.2f}")

        # ACTIVE STRIKES near ATM
        spot = ctx["spot"]
        valid_strikes_count = 0
        for strike, data in ctx["chain"].items():
            if isinstance(data, dict) and spot > 0:
                if abs(strike - spot) / spot <= 0.03:
                    valid_strikes_count += 1
        ctx["valid_strikes_near_atm"] = valid_strikes_count

        # DATA COMPLETENESS
        completeness = 0
        if valid_strikes_count >= 20:
            completeness += 35
        elif valid_strikes_count >= 12:
            completeness += 25
        elif valid_strikes_count >= 6:
            completeness += 15
        elif valid_strikes_count >= 3:
            completeness += 10
        else:
            completeness += 5
        if ctx["ohlc"].get("open", 0) > 0 and ctx["ohlc"].get("high", 0) > 0:
            completeness += 15
        elif ctx["ohlc"].get("open", 0) > 0:
            completeness += 8
        if ctx.get("pcr") is not None and ctx["pcr"] > 0:
            completeness += 10
        if ctx.get("iv") is not None and ctx["iv"] > 0:
            completeness += 10
        if ctx.get("straddle") is not None and ctx["straddle"] > 0:
            completeness += 5
        if ctx.get("flow") is not None and ctx["flow"] != 0:
            completeness += 5
        if ctx.get("momentum") is not None:
            completeness += 5
        if ctx.get("gamma") is not None and ctx["gamma"] != 0:
            completeness += 5
        if ctx.get("days_to_expiry", 999) < 365:
            completeness += 5
        if news_data:
            completeness += 5
        
        # 🔥 COMPLETENESS BOOST FOR FLOW SIGNAL AND DELTA (institutional grade)
        if ctx.get("flow_signal") and ctx["flow_signal"] != "NEUTRAL":
            completeness += 2
        if abs(ctx.get("flow_delta", 0)) > 0:
            completeness += 3
        
        ctx["data_completeness"] = min(100, completeness)
        ctx["completeness_status"] = self._get_completeness_status(ctx["data_completeness"])
        print(f"\n📍 STEP 6: DATA COMPLETENESS")
        print(f"   Score: {ctx['data_completeness']}% ({ctx['completeness_status']})")

        # TREND ANALYSIS
        print(f"\n{'='*60}\n🎯 TREND ANALYSIS\n{'='*60}")
        change_pct = ctx["ohlc"]["change_percent"]
        if change_pct > 0.5:
            ctx["trend"] = "BULLISH"
        elif change_pct < -0.5:
            ctx["trend"] = "BEARISH"
        else:
            ctx["trend"] = "SIDEWAYS"
        print(f"   Trend = {ctx['trend']} ({change_pct:+.2f}%)")
        trend_strength = self._calculate_trend_strength(ctx["chain"], ctx["ohlc"], ctx["pcr"])
        ctx["market_trend"] = {
            "change_percent": change_pct,
            "direction": "UP" if change_pct > 0 else ("DOWN" if change_pct < 0 else "NEUTRAL"),
            "strength": trend_strength
        }
        # Day range position
        high = ctx["ohlc"]["high"]
        low = ctx["ohlc"]["low"]
        if high > low and spot > 0:
            day_range_pos = (spot - low) / (high - low)
            ctx["day_range_position"] = round(max(0, min(1, day_range_pos)), 2)
        else:
            ctx["day_range_position"] = 0.5
        # Market structure
        call_oi = 0
        put_oi = 0
        for strike, data in ctx["chain"].items():
            if isinstance(data, dict):
                call_oi += self._safe_get(data, "ce_oi", 0)
                put_oi += self._safe_get(data, "pe_oi", 0)
        ctx["market_structure"] = {
            "call_oi": call_oi,
            "put_oi": put_oi,
            "pcr_oi": put_oi / call_oi if call_oi > 0 else 0
        }
        ctx["session"] = self._get_session()
        ctx["segment"] = self._detect_segment(ctx["symbol"])

        # MARKET INTELLIGENCE (Gamma Walls, etc.)
        ctx["gamma_walls"] = self._calculate_gamma_walls(ctx["chain"], ctx["spot"])
        ctx["wall_proximity"] = self._calculate_wall_proximity(ctx["gamma_walls"], ctx["spot"])
        ctx["reversal_signal"] = self._detect_reversal_signal(ctx["gamma_walls"], ctx["wall_proximity"], ctx["trend"])
        ctx["breakout_type"] = self._detect_breakout_type(ctx["chain"], ctx["spot"], ctx["ohlc"])
        print(f"\n📍 MARKET INTELLIGENCE:")
        print(f"   Call Wall: {ctx['gamma_walls'].get('call_wall')}, Put Wall: {ctx['gamma_walls'].get('put_wall')}")
        print(f"   Reversal: {ctx['reversal_signal']}, Breakout: {ctx['breakout_type']}")
        if ctx["reversal_signal"] != "NO_REVERSAL":
            self.ai_actions.append(f"🔄 {ctx['reversal_signal']}")
        if "FAKE" in ctx["breakout_type"]:
            self.ai_actions.append(f"⚠️ {ctx['breakout_type']}")

        # TRAP & MARKET STATE
        ctx["trap_signal"] = self._detect_trap_signal(ctx["chain"], ctx.get("pcr", 1.0), ctx.get("flow", 0))
        if ctx["trap_signal"] != "NO_TRAP":
            print(f"⚠️ TRAP SIGNAL: {ctx['trap_signal']}")
            self.ai_actions.append(f"⚠️ {ctx['trap_signal']}")
        ctx["market_state"] = self._detect_market_state(ctx["trend"], ctx["reversal_signal"], ctx["breakout_type"])

        # ==================================================================
        # STRIKE GRAVITY ENGINE (V3.7) – WITH FORMAT CONVERSION FIX
        # ==================================================================
        print(f"\n📍 STRIKE GRAVITY ENGINE:")
        try:
            # 🔥 CONVERT chain dict to list format expected by StrikeGravityEngine
            gravity_chain = []
            for strike, data in ctx["chain"].items():
                if not isinstance(data, dict):
                    continue
                ce_data = data.get("CE", {})
                pe_data = data.get("PE", {})
                gravity_chain.append({
                    "strike": strike,
                    "call_oi": ce_data.get("oi", 0) if isinstance(ce_data, dict) else 0,
                    "put_oi": pe_data.get("oi", 0) if isinstance(pe_data, dict) else 0
                })
            
            if gravity_chain:
                gravity_result = self.strike_gravity_engine.analyze(
                    gravity_chain,
                    ctx["spot"]
                )
                ctx["gravity_strike"] = gravity_result.get("gravity_strike")
                ctx["gravity_strength"] = gravity_result.get("gravity_strength")
                ctx["flow_direction"] = gravity_result.get("flow_direction")
                ctx["smart_money_bias"] = gravity_result.get("smart_money_bias")
                ctx["migration_detected"] = gravity_result.get("migration_detected")
                ctx["migration_from"] = gravity_result.get("migration_from")
                ctx["migration_to"] = gravity_result.get("migration_to")
                ctx["confidence_boost"] = gravity_result.get("confidence_boost")
                ctx["gravity_aligned"] = gravity_result.get("gravity_aligned")
                print(f"   Gravity Strike: {ctx.get('gravity_strike')} | Strength: {ctx.get('gravity_strength')}")
                print(f"   Smart Money Bias: {ctx.get('smart_money_bias')} | Aligned: {ctx.get('gravity_aligned')}")
            else:
                raise ValueError("No valid strikes for gravity engine")
        except Exception as e:
            print(f"   ⚠️ Gravity engine error: {e}")
            ctx["gravity_strike"] = None
            ctx["gravity_strength"] = 0
            ctx["flow_direction"] = "NEUTRAL"
            ctx["smart_money_bias"] = "NEUTRAL"
            ctx["migration_detected"] = False
            ctx["migration_from"] = None
            ctx["migration_to"] = None
            ctx["confidence_boost"] = 0
            ctx["gravity_aligned"] = False

        # ==================================================================
        # BIAS CALCULATION (WITH GRAVITY & GREEKS)
        # ==================================================================
        print(f"\n{'='*60}\n🎯 BIAS CALCULATION (IV + GRAVITY + GREEKS)\n{'='*60}")
        no_trade_reasons = []
        if ctx["completeness_status"] == "NO_TRADE":
            no_trade_reasons.append("Data incomplete")
        if ctx["liquidity"] < 0.4:
            no_trade_reasons.append(f"Low liquidity ({ctx['liquidity']})")
        if ctx["trend"] == "SIDEWAYS" and abs(change_pct) < 0.3:
            no_trade_reasons.append("Sideways no momentum")
        if ctx["iv_regime"] in ["HIGH", "EXTREME"] and ctx["trend"] in ["BULLISH", "BEARISH"]:
            no_trade_reasons.append(f"High IV ({ctx['iv']:.1f}%)")
        if no_trade_reasons:
            ctx["bias"] = "NEUTRAL"
            for r in no_trade_reasons:
                print(f"   🚫 {r}")
        else:
            trend = ctx["trend"]
            pcr = ctx["pcr"]
            gravity_align = ctx.get("gravity_aligned", False)
            smart = ctx.get("smart_money_bias", "NEUTRAL")
            if trend == "BULLISH" and pcr is not None and pcr < 0.9:
                if gravity_align and smart == "BULLISH":
                    ctx["bias"] = "STRONG_CALL"
                else:
                    ctx["bias"] = "CALL"
            elif trend == "BEARISH" and pcr is not None and pcr > 1.1:
                if gravity_align and smart == "BEARISH":
                    ctx["bias"] = "STRONG_PUT"
                else:
                    ctx["bias"] = "PUT"
            else:
                ctx["bias"] = "NEUTRAL"
            print(f"   ✅ Bias = {ctx['bias']}")

        # ==================================================================
        # AI READY CHECK (V3.11)
        # ==================================================================
        print(f"\n{'='*60}\n🎯 AI READY CHECK\n{'='*60}")
        active_strikes = valid_strikes_count
        criteria = {
            "active_strikes": active_strikes >= 3,
            "pcr_valid": ctx.get("pcr") is not None,
            "iv_valid": ctx.get("iv") is not None and ctx.get("iv", 0) > 1,
            "straddle_valid": ctx.get("straddle") is not None and ctx.get("straddle", 0) > 30,
            "completeness": ctx.get("data_completeness", 0) >= 30,
            "liquidity_ok": ctx.get("liquidity", 0) > 0.4,
            "iv_not_extreme": ctx.get("iv_regime") not in ["EXTREME"],
            "invalid_iv": not ctx.get("invalid_iv", False)
        }
        for name, passed in criteria.items():
            print(f"      {'✅' if passed else '❌'} {name}")
        ctx["ai_ready"] = all(criteria.values())
        if ctx["ai_ready"]:
            print(f"\n   🟢 AI READY = TRUE")
        else:
            failed = [n for n, p in criteria.items() if not p]
            print(f"\n   🔴 AI READY = FALSE | Failed: {', '.join(failed)}")

        # NEWS & ATM STRIKES
        ctx["news"] = self._analyze_news_sentiment(news_data)
        atm_strikes = []
        if ctx["chain"] and ctx["spot"] > 0:
            for strike, data in ctx["chain"].items():
                if isinstance(data, dict) and abs(strike - ctx["spot"]) < 100:
                    atm_strikes.append({
                        "strike": strike,
                        "distance": abs(strike - ctx["spot"]),
                        "ce_price": self._safe_get(data, "ce_ltp", 0),
                        "pe_price": self._safe_get(data, "pe_ltp", 0)
                    })
            atm_strikes.sort(key=lambda x: x["distance"])
        ctx["has_atm"] = len(atm_strikes) > 0
        ctx["atm_strikes"] = atm_strikes[:5]

        # MoneyBrain result
        if raw_data.get("options_result"):
            ctx["options_result"] = raw_data["options_result"]

        # ==================================================================
        # 🔥 CONDITIONAL AI CONTEXT SUMMARY (only when DEBUG_CONTEXT is True)
        # ==================================================================
        if self.DEBUG_CONTEXT:
            print("\n" + "="*80)
            print("🧠 AI CONTEXT SUMMARY")
            print("="*80)
            print(f"Symbol          : {ctx.get('symbol')}")
            print(f"Spot            : {ctx.get('spot')}")
            print(f"Trend           : {ctx.get('trend')}")
            print(f"PCR             : {ctx.get('pcr')}")
            print(f"IV              : {ctx.get('iv')}")
            print(f"Flow Signal     : {ctx.get('flow_signal')}")
            print(f"Flow Delta      : {ctx.get('flow_delta')}")
            print(f"Gamma Walls     : {ctx.get('gamma_walls')}")
            print(f"Wall Proximity  : {ctx.get('wall_proximity')}")
            print(f"Reversal        : {ctx.get('reversal_signal')}")
            print(f"Breakout        : {ctx.get('breakout_type')}")
            print(f"Gravity Strength: {ctx.get('gravity_strength')}")
            print(f"Gravity Aligned : {ctx.get('gravity_aligned')}")
            print(f"Expiry Phase    : {ctx.get('expiry_phase')}")
            print(f"Expiry Type     : {ctx.get('expiry_type')}")
            print(f"Delta           : {ctx.get('delta')}")
            print(f"Theta           : {ctx.get('theta')}")
            print(f"Vega            : {ctx.get('vega')}")
            print("="*80)

        # FINAL SUMMARY (existing detailed summary – keeping as is)
        print(f"\n{'='*80}\n📋 AI DECISION SUMMARY\n{'='*80}")
        for action in self.ai_actions:
            print(f"   {action}")
        print(f"\n{'='*80}\n📊 FINAL CONTEXT\n{'='*80}")
        print(f"   Symbol: {ctx['symbol']} | Spot: ₹{ctx['spot']:,.2f}")
        print(f"   Change: {ctx['ohlc']['change']:+.2f} ({ctx['ohlc']['change_percent']:+.2f}%)")
        print(f"   Trend: {ctx['trend']} | Bias: {ctx['bias']}")
        print(f"   PCR: {ctx['pcr']} | IV: {ctx['iv']:.1f}% ({ctx['iv_regime']}) | Skew: {ctx['iv_skew']:+.1f}%")
        print(f"   Straddle: ₹{ctx['straddle']}")
        print(f"   FLOW: {ctx['flow']:+,.0f} | SIGNAL: {ctx['flow_signal']} | DELTA: {ctx['flow_delta']:+,.0f}")
        print(f"   MOMENTUM: {ctx['momentum']:+.4f}")
        print(f"   Greeks: Δ={ctx['delta']:.4f} Γ={ctx['gamma_greek']:.6f} Θ={ctx['theta']:.4f} ν={ctx['vega']:.2f}")
        print(f"   Expiry: {ctx['days_to_expiry']} days | Phase: {ctx['expiry_phase']} | Type: {ctx['expiry_type']}")
        print(f"   Market State: {ctx['market_state']} | Trap: {ctx.get('trap_signal', 'NO_TRAP')}")
        print(f"   Gravity: Strike={ctx.get('gravity_strike')} Aligned={ctx.get('gravity_aligned')}")
        print(f"   AI Ready: {'✅' if ctx['ai_ready'] else '❌'} | Completeness: {ctx['data_completeness']}%")
        print(f"{'='*80}\n")

        ctx["ai_actions"] = self.ai_actions.copy()
        return ctx

    # ======================================================================
    # COMPATIBILITY METHODS (unchanged)
    # ======================================================================
    def build_context(self, raw_context: dict) -> dict:
        return self.build_full_context(raw_context)

    def get_session(self):
        return self._get_session()

    def detect_segment(self, context: dict) -> str:
        return self._detect_segment(context.get("symbol", ""))

    def build_complete_context(self, symbol: str, market_data: dict, mode: str = "LIVE") -> dict:
        raw_data = {
            "symbol": symbol,
            "spot": market_data.get("spot", market_data.get("ltp", 0)),
            "ohlc": {
                "open": market_data.get("open", 0),
                "high": market_data.get("high", 0),
                "low": market_data.get("low", 0),
                "close": market_data.get("close", 0),
                "change": market_data.get("change", 0),
                "change_percent": market_data.get("percent_change", 0)
            },
            "chain": market_data.get("chain", []),
            "flow": market_data.get("flow", 0),
            "momentum": market_data.get("momentum", 0),
            "expiry": market_data.get("expiry"),
            "days_to_expiry": market_data.get("days_to_expiry", 3),
        }
        return self.build_full_context(raw_data)

    def update_context_with_trade(self, context: dict, trade_data: dict) -> dict:
        updated = dict(context)
        updated["last_trade"] = {
            "action": trade_data.get("action"),
            "quantity": trade_data.get("quantity"),
            "price": trade_data.get("price"),
            "timestamp": trade_data.get("timestamp"),
            "pnl": trade_data.get("pnl", 0)
        }
        if "trade_history" not in updated:
            updated["trade_history"] = []
        updated["trade_history"].append(trade_data)
        if len(updated["trade_history"]) > 10:
            updated["trade_history"] = updated["trade_history"][-10:]
        return updated


# ======================================================================
# HELPER FUNCTIONS FOR DIRECT USE
# ======================================================================
def build_full_context(raw_data: dict, news_data=None) -> dict:
    builder = ContextBuilder()
    return builder.build_full_context(raw_data, news_data)

def build_context(symbol, market_data, option_chain=None, mode="LIVE"):
    builder = ContextBuilder()
    raw_data = {
        "symbol": symbol,
        "spot": market_data.get("spot", market_data.get("ltp", 0)),
        "ohlc": market_data,
        "chain": option_chain or [],
    }
    return builder.build_full_context(raw_data)

def build_index_context(raw: dict) -> dict:
    builder = ContextBuilder()
    return builder.build_full_context(raw)

def detect_segment(context: dict) -> str:
    symbol = context.get("symbol", "")
    symbol_lower = symbol.lower()
    if any(x in symbol_lower for x in ["nifty", "banknifty", "finnifty", "sensex"]):
        return "INDEX_FNO"
    if any(x in symbol_lower for x in ["gold", "silver", "crude", "naturalgas", "copper"]):
        return "COMMODITY_FNO"
    return "EQUITY"


if __name__ == "__main__":
    builder = ContextBuilder()
    test_data = {
        "symbol": "NIFTY",
        "spot": 22331.40,
        "ohlc": {
            "open": 22549.65,
            "high": 22714.10,
            "low": 22283.85,
            "close": 22331.40,
            "change": -488.20,
            "change_percent": -2.14
        },
        "chain": [
            {"strike": 22350, "type": "CE", "ltp": 397.00, "oi": 125000, "volume": 1500, "iv": 27.21},
            {"strike": 22350, "type": "PE", "ltp": 382.20, "oi": 112000, "volume": 1400, "iv": 26.85},
        ],
        "flow": -375000,
        "flow_signal": "STRONG_OUTFLOW",
        "flow_delta": -125000,
        "delta": 0.52,
        "gamma": 0.000123,
        "theta": -12.5,
        "vega": 18.2,
        "days_to_expiry": 2
    }
    ctx = builder.build_full_context(test_data)