# expiry_intelligence.py
"""
================================================================================
🚀 PRO-DESK EXPIRY & STRIKE INTELLIGENCE ENGINE v3.0
================================================================================
Features:
✅ AI-powered expiry selection (weekly/monthly with liquidity bias)
✅ Smart strike window generation (ATM ± N strikes)
✅ Delta estimation (fast approximation)
✅ Multi-factor strike scoring (liquidity + gamma + delta + OI clusters)
✅ Institutional-grade filters (min OI/volume thresholds)
✅ Configurable weights for different factors
✅ Symbol-specific strike steps (NIFTY:50, BANKNIFTY:100, etc.)
✅ 🔥 NEW: IV Rank (relative volatility scoring) - ENHANCED
✅ 🔥 NEW: IV Regime Integration
✅ 🔥 NEW: PCR Trend (put-call ratio sentiment)
✅ 🔥 NEW: Gamma Bias (explosive move potential)
✅ 🔥 NEW: Event Risk Filter (RBI, Budget, etc.)
✅ 🔥 NEW: Enhanced weighted scoring with 8 factors
✅ 🔥 NEW: FULL DEBUG PRINTS - IV Rank clearly displayed
================================================================================
"""

from datetime import datetime, date, timedelta
from typing import Dict, Any, List, Optional, Tuple
import math
import logging

# Set up logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(message)s')
logger = logging.getLogger("ExpiryStrikeAI")


# ======================================================================
# 🔥 EXPIRY INTELLIGENCE CLASS (GATEKEEPER)
# ======================================================================

class ExpiryIntelligence:
    """
    Expiry Intelligence - Gatekeeper for CentralDecisionBrain
    Determines if expiry is tradable or not
    """
    
    def __init__(self):
        self.version = "EXPIRY_INTELLIGENCE_V1.0"
        self.thresholds = {
            "min_days": 1,
            "max_days": 60,
            "safe_zone": 3,
            "danger_zone": 1
        }
        print(f"✅ ExpiryIntelligence initialized (Gatekeeper) v{self.version}")
    
    def analyze(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Analyze expiry and return decision
        """
        days_to_expiry = context.get("days_to_expiry", 7)
        
        if isinstance(days_to_expiry, str):
            try:
                days_to_expiry = int(days_to_expiry)
            except:
                days_to_expiry = 7
        elif days_to_expiry is None:
            days_to_expiry = 7
        
        is_weekly = days_to_expiry <= 7
        is_monthly = 15 <= days_to_expiry <= 35
        is_expiry_day = days_to_expiry <= 0
        
        print(f"\n   📅 EXPIRY INTELLIGENCE:")
        print(f"      Days to Expiry: {days_to_expiry}")
        
        if is_expiry_day or days_to_expiry <= 0:
            print(f"      🚫 NO_TRADE: Expiry day")
            return {
                "mode": "NO_TRADE",
                "score": 0.0,
                "reason": "Expiry day - high risk, no trades",
                "days_to_expiry": days_to_expiry,
                "is_weekly": False,
                "is_monthly": False,
                "is_expiry_day": True,
                "tradable": False
            }
        elif days_to_expiry == 1:
            print(f"      ⏸️ WAIT: 1 day to expiry")
            return {
                "mode": "WAIT",
                "score": 0.3,
                "reason": "1 day to expiry - high risk, wait for confirmation",
                "days_to_expiry": days_to_expiry,
                "is_weekly": days_to_expiry <= 7,
                "is_monthly": 15 <= days_to_expiry <= 35,
                "is_expiry_day": False,
                "tradable": True
            }
        elif days_to_expiry <= 3:
            print(f"      ✅ ALLOW: {days_to_expiry} days (moderate risk)")
            return {
                "mode": "ALLOW",
                "score": 0.6,
                "reason": f"{days_to_expiry} days to expiry - moderate risk",
                "days_to_expiry": days_to_expiry,
                "is_weekly": days_to_expiry <= 7,
                "is_monthly": 15 <= days_to_expiry <= 35,
                "is_expiry_day": False,
                "tradable": True
            }
        else:
            print(f"      ✅ ALLOW: {days_to_expiry} days (safe zone)")
            return {
                "mode": "ALLOW",
                "score": 0.8,
                "reason": f"{days_to_expiry} days to expiry - safe zone",
                "days_to_expiry": days_to_expiry,
                "is_weekly": days_to_expiry <= 7,
                "is_monthly": 15 <= days_to_expiry <= 35,
                "is_expiry_day": False,
                "tradable": True
            }
    
    def get_expiry_type(self, days_to_expiry: int) -> str:
        if days_to_expiry <= 7:
            return "WEEKLY"
        elif days_to_expiry <= 35:
            return "MONTHLY"
        else:
            return "FAR_MONTH"
    
    def is_safe_to_trade(self, days_to_expiry: int) -> bool:
        return days_to_expiry > self.thresholds["danger_zone"]


# ======================================================================
# 🔥 EXPIRY STRIKE AI - PRO-DESK V3.0
# ======================================================================

class ExpiryStrikeAI:
    """
    Professional prop-desk style expiry and strike selection engine
    🔥 v3.0: Enhanced IV Rank with Regime Integration
    """

    def __init__(self, config: Dict[str, Any] = None):
        self.config = {
            "weekly_days": 7,
            "strike_window": 5,
            "min_oi": 500,
            "min_volume": 100,
            "weekly_bias": 1.1,
            "monthly_bias": 1.0,
            "weights": {
                "liquidity": 0.25,
                "iv": 0.15,
                "theta": 0.15,
                "atm": 0.10,
                "pcr": 0.10,
                "gamma": 0.10,
                "iv_rank": 0.10,
                "event": 0.05
            },
            "delta_sensitivity": 5.0,
            "enable_gamma_scoring": True,
            "enable_delta_targeting": True,
            # 🔥 ENHANCED IV Thresholds
            "iv_low": 10,
            "iv_medium": 20,
            "iv_high": 30,
            "iv_extreme": 35,
            # PCR thresholds
            "pcr_neutral_low": 0.8,
            "pcr_neutral_high": 1.2,
            # Gamma thresholds
            "gamma_low": 0.01,
            "gamma_high": 0.1,
            # Event risk days
            "event_days": ["2024-06-04", "2024-07-23", "2024-02-01"]
        }
        
        if config:
            self.config.update(config)
        
        self.strike_steps = {
            "NIFTY": 50, "BANKNIFTY": 100, "FINNIFTY": 50, "SENSEX": 100,
            "MIDCPNIFTY": 25, "GOLD": 100, "SILVER": 1000, "CRUDEOIL": 10,
            "NATURALGAS": 5, "COPPER": 5, "DEFAULT": 50
        }
        
        self.cache = {}
        self.cache_ttl = 300
        
        print(f"\n{'='*80}")
        print(f"🚀 PRO-DESK EXPIRY & STRIKE AI v3.0 INITIALIZED")
        print(f"{'='*80}")
        print(f"   Weights: Liq={self.config['weights']['liquidity']}, IV={self.config['weights']['iv']}")
        print(f"   Theta={self.config['weights']['theta']}, ATM={self.config['weights']['atm']}")
        print(f"   PCR={self.config['weights']['pcr']}, Gamma={self.config['weights']['gamma']}")
        print(f"   IV_Rank={self.config['weights']['iv_rank']}, Event={self.config['weights']['event']}")
        print(f"   🔥 IV Thresholds: Low<{self.config['iv_low']}, Med<{self.config['iv_medium']}, High<{self.config['iv_high']}, Extreme≥{self.config['iv_extreme']}")
        print(f"   Strike window: ±{self.config['strike_window']} strikes")
        print(f"   Weekly bias: {self.config['weekly_bias']}x")
        print(f"{'='*80}\n")

    # ======================================================================
    # 🔥 PRO-DESK HELPER FUNCTIONS
    # ======================================================================
    
    def _calculate_pcr(self, chain: List[Dict]) -> float:
        try:
            total_call_oi = 0
            total_put_oi = 0
            
            for c in chain:
                call_oi = c.get("ce_oi", 0) or c.get("call_oi", 0) or c.get("oi", 0)
                put_oi = c.get("pe_oi", 0) or c.get("put_oi", 0) or c.get("oi", 0)
                
                opt_type = c.get("type", "")
                if opt_type == "CE":
                    total_call_oi += call_oi
                elif opt_type == "PE":
                    total_put_oi += put_oi
                else:
                    total_call_oi += call_oi / 2
                    total_put_oi += put_oi / 2
            
            if total_call_oi == 0:
                return 1.0
            
            pcr = total_put_oi / total_call_oi
            return min(pcr, 3.0)
        except Exception as e:
            return 1.0
    
    def _gamma_bias(self, chain: List[Dict]) -> float:
        try:
            gammas = []
            for c in chain:
                gamma = c.get("gamma", 0)
                call_gamma = c.get("ce_gamma", 0)
                put_gamma = c.get("pe_gamma", 0)
                
                if gamma > 0:
                    gammas.append(gamma)
                if call_gamma > 0:
                    gammas.append(call_gamma)
                if put_gamma > 0:
                    gammas.append(put_gamma)
            
            if not gammas:
                return 0.5
            
            avg_gamma = sum(gammas) / len(gammas)
            gamma_normalized = min(avg_gamma * 10, 1.0)
            return gamma_normalized
        except Exception as e:
            return 0.5
    
    def _event_risk(self, context: Dict) -> float:
        try:
            if context.get("event_day"):
                return 0.3
            
            today = datetime.now().strftime("%Y-%m-%d")
            if today in self.config["event_days"]:
                return 0.3
            
            today_date = datetime.now()
            if today_date.weekday() == 2 and today_date.day <= 7:
                return 0.4
            
            if today_date.month == 2 and today_date.day == 1:
                return 0.3
            
            return 1.0
        except Exception as e:
            return 1.0
    
    # ==========================================================================
    # 🔥🔥🔥 IV RANK - ENHANCED WITH REGIME (NEW)
    # ==========================================================================
    
    def _iv_rank(self, iv: float, iv_regime: str = None) -> Tuple[float, str]:
        """
        Calculate IV Rank based on absolute IV and regime
        Returns: (score, recommendation)
        """
        try:
            if iv <= 0:
                return 0.5, "Unknown IV"
            
            # Score based on absolute IV
            if iv >= self.config["iv_extreme"]:
                score = 0.2
                rec = f"EXTREME IV ({iv:.1f}%) - AVOID BUYING"
            elif iv >= self.config["iv_high"]:
                score = 0.4
                rec = f"HIGH IV ({iv:.1f}%) - Expensive, prefer selling"
            elif iv >= self.config["iv_medium"]:
                score = 0.7
                rec = f"ELEVATED IV ({iv:.1f}%) - Caution for buyers"
            elif iv >= self.config["iv_low"]:
                score = 1.0
                rec = f"NORMAL IV ({iv:.1f}%) - Balanced"
            elif iv >= 8:
                score = 0.9
                rec = f"LOW IV ({iv:.1f}%) - Good for buying"
            else:
                score = 0.6
                rec = f"VERY LOW IV ({iv:.1f}%) - Cheap but liquidity risk"
            
            # Adjust based on regime if provided
            if iv_regime:
                if iv_regime == "HIGH" and score > 0.5:
                    score *= 0.8
                    rec += " (HIGH regime penalty)"
                elif iv_regime == "LOW" and score < 0.8:
                    score *= 1.1
                    rec += " (LOW regime boost)"
            
            return min(score, 1.0), rec
            
        except Exception as e:
            return 0.5, "Error calculating IV Rank"
    
    def _pcr_score(self, pcr: float) -> float:
        pcr_neutral_low = self.config["pcr_neutral_low"]
        pcr_neutral_high = self.config["pcr_neutral_high"]
        
        if pcr_neutral_low <= pcr <= pcr_neutral_high:
            return 1.0
        else:
            return 0.6
    
    def _gamma_score(self, gamma_bias: float) -> float:
        gamma_low = self.config["gamma_low"]
        gamma_high = self.config["gamma_high"]
        
        if gamma_bias < gamma_low:
            return 0.5
        elif gamma_bias < gamma_high:
            return 0.8
        else:
            return 0.6
    
    def _get_days_to_expiry(self, expiry) -> int:
        try:
            if isinstance(expiry, str):
                expiry_date = datetime.strptime(expiry, "%Y-%m-%d").date()
            elif isinstance(expiry, date):
                expiry_date = expiry
            else:
                return 5
            
            today = datetime.now().date()
            days = (expiry_date - today).days
            return max(days, 0)
        except:
            return 5

    # ======================================================================
    # DELTA ESTIMATION
    # ======================================================================
    
    def estimate_delta(self, strike: float, spot: float, is_call: bool = True) -> float:
        if spot <= 0:
            return 0.5 if is_call else -0.5
        
        moneyness = (spot - strike) / spot
        sensitivity = self.config["delta_sensitivity"]
        
        raw_delta = 0.5 + (moneyness * sensitivity)
        raw_delta = max(min(raw_delta, 0.99), 0.01)
        
        if is_call:
            delta = raw_delta
        else:
            delta = raw_delta - 1.0
        
        return round(delta, 3)
    
    def get_strike_step(self, symbol: str) -> int:
        return self.strike_steps.get(symbol, self.strike_steps["DEFAULT"])

    # ======================================================================
    # EXPIRY SELECTION (ENHANCED WITH IV RANK)
    # ======================================================================
    
    def select_best_expiry(self, option_chain: Dict[str, Any], symbol: str, 
                           current_date: date = None, context: Dict = None) -> Optional[Dict[str, Any]]:
        try:
            if current_date is None:
                current_date = datetime.now().date()
            
            if context is None:
                context = {}
            
            expiries = self._extract_expiries(option_chain)
            
            if not expiries:
                logger.warning(f"No expiries found for {symbol}")
                return None
            
            best_expiry = None
            best_score = -1
            expiry_scores = []
            
            iv_regime = context.get("iv_regime", "NORMAL")
            
            print(f"\n   {'─'*50}")
            print(f"   📅 ANALYZING EXPIRIES FOR {symbol}")
            print(f"   {'─'*50}")
            print(f"   IV Regime: {iv_regime}")
            
            for expiry_data in expiries:
                expiry = expiry_data.get("expiry")
                strikes = expiry_data.get("strikes", [])
                
                if isinstance(expiry, str):
                    try:
                        expiry_date = datetime.strptime(expiry, "%Y-%m-%d").date()
                    except:
                        continue
                else:
                    expiry_date = expiry
                
                days_to_expiry = (expiry_date - current_date).days
                
                if days_to_expiry < 0:
                    continue
                
                # 1. LIQUIDITY SCORE
                total_oi = 0
                total_volume = 0
                strike_count = 0
                
                for strike in strikes:
                    oi = strike.get("oi") or strike.get("ce_oi", 0) + strike.get("pe_oi", 0) or 0
                    volume = strike.get("volume") or strike.get("ce_vol", 0) + strike.get("pe_vol", 0) or 0
                    
                    total_oi += oi
                    total_volume += volume
                    strike_count += 1
                
                if strike_count == 0:
                    continue
                
                oi_score = min(total_oi / (self.config["min_oi"] * 10), 1.0)
                volume_score = min(total_volume / (self.config["min_volume"] * 10), 1.0)
                liquidity_score = (oi_score * 0.6) + (volume_score * 0.4)
                
                # 2. IV SCORE - ENHANCED
                ivs = [s.get("iv", 0) for s in strikes if s.get("iv", 0) > 0]
                avg_iv = sum(ivs) / len(ivs) if ivs else 20.0
                
                iv_rank_score, iv_rec = self._iv_rank(avg_iv, iv_regime)
                
                # 3. THETA SCORE
                if days_to_expiry <= 2:
                    theta_score = 0.4
                elif days_to_expiry <= 5:
                    theta_score = 0.7
                elif days_to_expiry <= 10:
                    theta_score = 0.9
                else:
                    theta_score = 1.0
                
                # 4. ATM SCORE
                step = self.get_strike_step(symbol)
                # Find spot from context or estimate
                spot = context.get("spot", 24000)
                atm_strike = round(spot / step) * step
                
                atm_strikes = [s for s in strikes if abs(s.get("strike", 0) - atm_strike) <= step]
                atm_liquidity = sum(s.get("oi", 0) for s in atm_strikes) if atm_strikes else 0
                
                atm_score = min(atm_liquidity / (self.config["min_oi"] * 5), 1.0)
                
                # 5. PCR SCORE
                pcr = self._calculate_pcr(strikes)
                pcr_score_val = self._pcr_score(pcr)
                
                # 6. GAMMA SCORE
                gamma_bias = self._gamma_bias(strikes)
                gamma_score_val = self._gamma_score(gamma_bias)
                
                # 7. EVENT RISK SCORE
                event_score = self._event_risk(context)
                
                # FINAL SCORE
                weights = self.config["weights"]
                final_score = (
                    liquidity_score * weights["liquidity"] +
                    iv_rank_score * weights["iv"] +  # Using IV Rank instead of raw IV
                    theta_score * weights["theta"] +
                    atm_score * weights["atm"] +
                    pcr_score_val * weights["pcr"] +
                    gamma_score_val * weights["gamma"] +
                    iv_rank_score * weights["iv_rank"] +
                    event_score * weights["event"]
                )
                
                # Apply expiry bias
                if days_to_expiry <= self.config["weekly_days"]:
                    bias = self.config["weekly_bias"]
                    expiry_type = "WEEKLY"
                else:
                    bias = self.config["monthly_bias"]
                    expiry_type = "MONTHLY"
                
                final_score = final_score * bias
                
                print(f"\n      📆 {expiry_date} ({expiry_type}, {days_to_expiry}d)")
                print(f"         OI: {total_oi:,.0f} | Vol: {total_volume:,.0f}")
                print(f"         Avg IV: {avg_iv:.1f}% → IV Rank: {iv_rank_score:.2f}")
                print(f"         {iv_rec}")
                print(f"         Final Score: {final_score:.3f}")
                
                expiry_scores.append({
                    "expiry": expiry_date, "type": expiry_type, "days": days_to_expiry,
                    "score": final_score, "liquidity": liquidity_score, "iv_rank": iv_rank_score,
                    "theta": theta_score, "atm": atm_score, "pcr": pcr_score_val,
                    "gamma": gamma_score_val, "event": event_score, "avg_iv": avg_iv
                })
                
                if final_score > best_score:
                    best_score = final_score
                    best_expiry = {
                        "expiry": expiry_date,
                        "expiry_data": expiry_data,
                        "days_to_expiry": days_to_expiry,
                        "type": expiry_type,
                        "score": final_score,
                        "total_oi": total_oi,
                        "total_volume": total_volume,
                        "avg_iv": avg_iv,
                        "iv_rank_score": iv_rank_score,
                        "iv_rec": iv_rec,
                        "liquidity_score": liquidity_score,
                        "scores": {
                            "liquidity": liquidity_score, "iv_rank": iv_rank_score,
                            "theta": theta_score, "atm": atm_score, "pcr": pcr_score_val,
                            "gamma": gamma_score_val, "event": event_score
                        }
                    }
            
            if best_expiry:
                print(f"\n   {'─'*50}")
                print(f"   ✅ BEST EXPIRY: {best_expiry['expiry']} ({best_expiry['type']})")
                print(f"      Score: {best_score:.3f} | Days: {best_expiry['days_to_expiry']}")
                print(f"      Avg IV: {best_expiry['avg_iv']:.1f}% | IV Rank: {best_expiry['iv_rank_score']:.2f}")
                print(f"      {best_expiry['iv_rec']}")
                print(f"   {'─'*50}\n")
                
                return best_expiry
            
            return None
            
        except Exception as e:
            logger.error(f"Error in select_best_expiry: {e}")
            import traceback
            traceback.print_exc()
            return None

    # ======================================================================
    # STRIKE WINDOW GENERATION
    # ======================================================================
    
    def generate_strike_window(self, expiry_data: Dict[str, Any], symbol: str, 
                               spot: float) -> List[Dict[str, Any]]:
        step = self.get_strike_step(symbol)
        strikes = expiry_data.get("strikes", [])
        
        if not strikes:
            return []
        
        atm = round(spot / step) * step
        
        window = []
        window_size = self.config["strike_window"]
        
        for strike_data in strikes:
            strike = strike_data.get("strike")
            if strike and abs(strike - atm) <= step * window_size:
                window.append(strike_data)
        
        print(f"   🎯 Strike window: {len(window)} strikes around ATM {atm}")
        return window

    # ======================================================================
    # STRIKE SCORING
    # ======================================================================
    
    def score_strike(self, strike_data: Dict[str, Any], spot: float, 
                     symbol: str = None) -> Optional[Dict[str, Any]]:
        strike = strike_data.get("strike")
        if not strike:
            return None
        
        call_oi = strike_data.get("ce_oi", 0)
        put_oi = strike_data.get("pe_oi", 0)
        total_oi = call_oi + put_oi
        
        call_vol = strike_data.get("ce_vol", 0)
        put_vol = strike_data.get("pe_vol", 0)
        total_volume = call_vol + put_vol
        
        if total_oi < self.config["min_oi"]:
            return None
        if total_volume < self.config["min_volume"]:
            return None
        
        gamma = strike_data.get("gamma", 0)
        call_gamma = strike_data.get("ce_gamma", 0)
        put_gamma = strike_data.get("pe_gamma", 0)
        
        if gamma == 0:
            gamma = max(call_gamma, put_gamma)
        
        call_delta = self.estimate_delta(strike, spot, is_call=True)
        put_delta = self.estimate_delta(strike, spot, is_call=False)
        
        oi_score = min(total_oi / (self.config["min_oi"] * 10), 1.0)
        volume_score = min(total_volume / (self.config["min_volume"] * 10), 1.0)
        liquidity_score = (oi_score * 0.6) + (volume_score * 0.4)
        
        gamma_score = min(gamma / 1000, 1.0) if self.config["enable_gamma_scoring"] else 0.5
        
        delta_score = abs(call_delta) if self.config["enable_delta_targeting"] else 0.5
        
        cluster_score = oi_score
        
        weights = self.config["weights"]
        final_score = (
            liquidity_score * weights["liquidity"] +
            gamma_score * weights["gamma"] +
            delta_score * 0.15 +
            cluster_score * 0.10
        )
        
        return {
            "strike": strike,
            "call_oi": call_oi, "put_oi": put_oi, "total_oi": total_oi,
            "call_vol": call_vol, "put_vol": put_vol, "total_volume": total_volume,
            "call_delta": call_delta, "put_delta": put_delta, "gamma": gamma,
            "liquidity_score": liquidity_score, "gamma_score": gamma_score,
            "delta_score": delta_score, "cluster_score": cluster_score,
            "final_score": final_score
        }

    # ======================================================================
    # SMART STRIKE SELECTOR
    # ======================================================================
    
    def select_best_strikes(self, window: List[Dict[str, Any]], spot: float,
                           symbol: str = None, top_n: int = 3) -> List[Dict[str, Any]]:
        scored = []
        
        for strike_data in window:
            result = self.score_strike(strike_data, spot, symbol)
            if result:
                scored.append(result)
        
        scored.sort(key=lambda x: x["final_score"], reverse=True)
        
        if scored:
            print(f"\n   🏆 Top {min(top_n, len(scored))} strikes:")
            for i, s in enumerate(scored[:top_n]):
                print(f"      #{i+1}: Strike {s['strike']} | Score: {s['final_score']:.3f} | OI: {s['total_oi']:,.0f}")
        
        return scored[:top_n]

    # ======================================================================
    # MASTER ANALYSIS
    # ======================================================================
    
    def analyze(self, option_chain: Dict[str, Any], symbol: str, spot: float,
               current_date: date = None, context: Dict = None) -> Optional[Dict[str, Any]]:
        try:
            if current_date is None:
                current_date = datetime.now().date()
            
            if context is None:
                context = {}
            
            print(f"\n{'='*60}")
            print(f"🔍 PRO-DESK MASTER ANALYSIS V3.0 FOR {symbol} @ ₹{spot:.2f}")
            print(f"{'='*60}")
            
            expiry = self.select_best_expiry(option_chain, symbol, current_date, context)
            
            if not expiry:
                logger.warning("❌ No suitable expiry found")
                return None
            
            window = self.generate_strike_window(expiry["expiry_data"], symbol, spot)
            
            if not window:
                logger.warning("❌ No strikes in window")
                return None
            
            best_strikes = self.select_best_strikes(window, spot, symbol, top_n=5)
            
            if not best_strikes:
                logger.warning("❌ No strikes passed filters")
                return None
            
            result = {
                "symbol": symbol,
                "spot": spot,
                "timestamp": datetime.now().isoformat(),
                "selected_expiry": {
                    "date": expiry["expiry"].strftime("%Y-%m-%d"),
                    "days_to_expiry": expiry["days_to_expiry"],
                    "type": expiry["type"],
                    "score": expiry["score"],
                    "total_oi": expiry["total_oi"],
                    "total_volume": expiry["total_volume"],
                    "avg_iv": expiry["avg_iv"],
                    "iv_rank_score": expiry["iv_rank_score"],
                    "iv_rec": expiry["iv_rec"],
                    "scores": expiry.get("scores", {})
                },
                "best_strikes": best_strikes,
                "analysis": {
                    "weights": self.config["weights"],
                    "strike_window": self.config["strike_window"],
                    "min_oi": self.config["min_oi"],
                    "min_volume": self.config["min_volume"],
                    "features_used": ["Liquidity", "IV_Rank", "Theta", "ATM", "PCR", "Gamma", "Event_Risk"]
                }
            }
            
            print(f"\n{'='*60}")
            print(f"✅ PRO-DESK MASTER ANALYSIS COMPLETE")
            print(f"{'='*60}")
            print(f"   Best Expiry: {result['selected_expiry']['date']} ({result['selected_expiry']['type']})")
            print(f"   Score: {result['selected_expiry']['score']:.3f}")
            print(f"   Days: {result['selected_expiry']['days_to_expiry']}")
            print(f"   Avg IV: {result['selected_expiry']['avg_iv']:.1f}%")
            print(f"   Top Strike: {best_strikes[0]['strike']} (Score: {best_strikes[0]['final_score']:.3f})")
            print(f"{'='*60}\n")
            
            return result
            
        except Exception as e:
            logger.error(f"Error in master analysis: {e}")
            import traceback
            traceback.print_exc()
            return None

    # ======================================================================
    # UTILITY METHODS
    # ======================================================================
    
    def _extract_expiries(self, option_chain: Dict[str, Any]) -> List[Dict[str, Any]]:
        expiries = []
        
        if "expiries" in option_chain:
            return option_chain["expiries"]
        
        if "chain" in option_chain:
            chain = option_chain["chain"]
            expiry_map = {}
            
            for item in chain:
                expiry = item.get("expiry")
                if not expiry:
                    continue
                
                if expiry not in expiry_map:
                    expiry_map[expiry] = []
                expiry_map[expiry].append(item)
            
            for expiry, strikes in expiry_map.items():
                expiries.append({"expiry": expiry, "strikes": strikes})
            
            return expiries
        
        for i in range(1, 6):
            expiry_key = f"expiry{i}"
            strikes_key = f"strikes{i}"
            
            if expiry_key in option_chain and strikes_key in option_chain:
                expiries.append({
                    "expiry": option_chain[expiry_key],
                    "strikes": option_chain[strikes_key]
                })
        
        return expiries
    
    def get_recommendations(self, symbol: str, spot: float, 
                           option_chain: Dict[str, Any], context: Dict = None) -> Dict[str, Any]:
        result = self.analyze(option_chain, symbol, spot, context=context)
        
        if not result:
            return {"error": "No recommendations available"}
        
        recommendations = {
            "symbol": symbol,
            "spot": spot,
            "expiry": result["selected_expiry"]["date"],
            "expiry_type": result["selected_expiry"]["type"],
            "expiry_score": result["selected_expiry"]["score"],
            "expiry_days": result["selected_expiry"]["days_to_expiry"],
            "avg_iv": result["selected_expiry"]["avg_iv"],
            "iv_rank_score": result["selected_expiry"]["iv_rank_score"],
            "strikes": []
        }
        
        for strike in result["best_strikes"][:3]:
            recommendations["strikes"].append({
                "strike": strike["strike"],
                "score": strike["final_score"],
                "call_delta": strike["call_delta"],
                "put_delta": strike["put_delta"],
                "call_oi": strike["call_oi"],
                "put_oi": strike["put_oi"],
                "total_oi": strike["total_oi"],
                "total_volume": strike["total_volume"],
                "direction": "CALL" if strike["call_delta"] > 0.5 else "PUT" if strike["put_delta"] < -0.5 else "NEUTRAL"
            })
        
        return recommendations
    
    def clear_cache(self, symbol: str = None):
        if symbol:
            keys = [k for k in self.cache if k.startswith(symbol)]
            for k in keys:
                del self.cache[k]
            print(f"🧹 Cleared cache for {symbol}")
        else:
            self.cache.clear()
            print("🧹 Cleared all cache")
    
    def get_expiry_analysis(self, option_chain: Dict[str, Any], symbol: str, spot: float) -> Dict[str, Any]:
        try:
            expiry = self.select_best_expiry(option_chain, symbol)
            if not expiry:
                return {"error": "No expiry found"}
            
            return {
                "symbol": symbol,
                "spot": spot,
                "best_expiry": expiry["expiry"].strftime("%Y-%m-%d"),
                "expiry_type": expiry["type"],
                "days_to_expiry": expiry["days_to_expiry"],
                "score": expiry["score"],
                "total_oi": expiry["total_oi"],
                "total_volume": expiry["total_volume"],
                "avg_iv": expiry["avg_iv"],
                "iv_rank_score": expiry["iv_rank_score"],
                "iv_rec": expiry["iv_rec"],
                "liquidity_score": expiry["liquidity_score"],
                "scores": expiry.get("scores", {})
            }
        except Exception as e:
            return {"error": str(e)}


# ======================================================================
# SINGLETON INSTANCES
# ======================================================================

expiry_strike_ai = ExpiryStrikeAI()
expiry_intelligence = ExpiryIntelligence()


# ======================================================================
# TEST FUNCTION
# ======================================================================

def test_ai():
    print("\n" + "="*70)
    print("🧪 TESTING PRO-DESK EXPIRY & STRIKE AI v3.0")
    print("🔥 Features: IV Rank + Regime | PCR | Gamma | Event Risk")
    print("="*70)
    
    ai = ExpiryStrikeAI()
    
    from datetime import datetime, timedelta
    today = datetime.now().date()
    
    def generate_strikes(base_oi: int, base_vol: int, step: int = 50) -> List[Dict]:
        strikes = []
        for i in range(-10, 11):
            strike = 24000 + (i * step)
            oi = base_oi + (i * 1000)
            vol = base_vol + (i * 200)
            strikes.append({
                "strike": strike,
                "ce_oi": oi, "pe_oi": oi,
                "ce_vol": vol, "pe_vol": vol,
                "gamma": 500 + (i * 50),
                "iv": 20 + (i * 0.5),
                "type": "CE" if i % 2 == 0 else "PE"
            })
        return strikes
    
    sample_chain = {
        "expiries": [
            {"expiry": (today + timedelta(days=5)).strftime("%Y-%m-%d"), "strikes": generate_strikes(50000, 10000, 50)},
            {"expiry": (today + timedelta(days=12)).strftime("%Y-%m-%d"), "strikes": generate_strikes(30000, 6000, 50)},
            {"expiry": (today + timedelta(days=19)).strftime("%Y-%m-%d"), "strikes": generate_strikes(80000, 15000, 50)},
            {"expiry": (today + timedelta(days=33)).strftime("%Y-%m-%d"), "strikes": generate_strikes(40000, 8000, 50)}
        ]
    }
    
    test_symbols = ["NIFTY", "BANKNIFTY"]
    
    for symbol in test_symbols:
        print(f"\n{'#'*60}")
        print(f"🔍 TESTING {symbol}")
        print(f"{'#'*60}")
        
        spot = 24000 if symbol == "NIFTY" else 50000
        
        result = ai.analyze(sample_chain, symbol, spot, context={"iv_regime": "NORMAL"})
        
        if result:
            print(f"\n✅ Best expiry: {result['selected_expiry']['date']} ({result['selected_expiry']['type']})")
            print(f"   Score: {result['selected_expiry']['score']:.3f}")
            print(f"   Avg IV: {result['selected_expiry']['avg_iv']:.1f}%")
            print(f"   IV Rank: {result['selected_expiry']['iv_rank_score']:.2f}")
            print(f"   Top strike: {result['best_strikes'][0]['strike']}")
    
    print("\n✅ PRO-DESK AI v3.0 Test complete!")


if __name__ == "__main__":
    test_ai()