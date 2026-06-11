"""
ACTIVE STRIKE SELECTION AGENT
Picks best strike candidate based on context signals.
UPGRADED: Probabilistic Super AI with Black-Scholes, Expected Move, Probability of Touch
"""

import math
from typing import Dict, Any, List, Optional
from .base_agent import BaseAgent

# Try to import scipy for norm.cdf (fallback to math.erf if not available)
try:
    from scipy.stats import norm
    SCIPY_AVAILABLE = True
except ImportError:
    SCIPY_AVAILABLE = False
    print("⚠️ scipy not available, using math.erf for probability calculations")


class StrikeSelectionAgent(BaseAgent):
    """
    ACTIVE STRIKE SELECTION AGENT
    Picks best strike candidate based on context signals.
    No execution. No structure decision.
    UPGRADED: Probabilistic strike selection with:
    - Black-Scholes probability ITM
    - Expected Move calculation
    - Probability of Touch
    - Risk-adjusted scoring
    - IV percentile conditioning
    """

    def __init__(self):
        super().__init__("StrikeSelectionAgent")
        self.version = "PROBABILISTIC_SUPER_AI_V1.0"

    # ----------------------------------------------------------------------
    # PROBABILITY CORE METHODS
    # ----------------------------------------------------------------------
    
    def _norm_cdf(self, x: float) -> float:
        """Standard normal CDF using scipy or math.erf fallback"""
        if SCIPY_AVAILABLE:
            return norm.cdf(x)
        else:
            # Approximation using error function
            return 0.5 * (1 + math.erf(x / math.sqrt(2)))

    def _calculate_probability_itm(self, spot: float, strike: float, iv: float, 
                                   dte: int, option_type: str = "CE") -> float:
        """
        Black-Scholes probability of being ITM at expiry
        
        Args:
            spot: Current spot price
            strike: Strike price
            iv: Implied volatility (as decimal, e.g., 0.20 for 20%)
            dte: Days to expiry
            option_type: "CE" or "PE"
        
        Returns:
            Probability between 0 and 1
        """
        if iv <= 0 or dte <= 0:
            return 0.5
        
        # Time to expiry in years
        tte = dte / 365.0
        
        # Calculate d1 and d2
        try:
            d1 = (math.log(spot / strike) + (0.5 * iv * iv) * tte) / (iv * math.sqrt(tte))
            d2 = d1 - iv * math.sqrt(tte)
            
            if option_type == "CE":
                return self._norm_cdf(d2)
            else:  # PE
                return self._norm_cdf(-d2)
        except:
            return 0.5

    def _calculate_expected_move(self, spot: float, iv: float, dte: int) -> float:
        """
        Calculate expected price move based on volatility
        
        Formula: Expected Move ≈ Spot × IV × sqrt(DTE/365)
        """
        try:
            return spot * iv * math.sqrt(dte / 365.0)
        except:
            return spot * 0.01  # 1% fallback

    def _probability_of_touch(self, prob_itm: float) -> float:
        """
        Approximate probability of touching the strike before expiry
        
        Rule of thumb: Probability of touch ≈ 2 × Probability ITM (capped at 1.0)
        """
        return min(1.0, prob_itm * 2.0)

    def _calculate_delta(self, spot: float, strike: float, iv: float, 
                        dte: int, option_type: str = "CE") -> float:
        """
        Calculate option delta as probability proxy
        
        Delta = N(d1) for calls, -N(-d1) for puts
        """
        if iv <= 0 or dte <= 0:
            return 0.5 if option_type == "CE" else -0.5
        
        tte = dte / 365.0
        
        try:
            d1 = (math.log(spot / strike) + (0.5 * iv * iv) * tte) / (iv * math.sqrt(tte))
            
            if option_type == "CE":
                return self._norm_cdf(d1)
            else:  # PE
                return -self._norm_cdf(-d1)
        except:
            return 0.5 if option_type == "CE" else -0.5

    def _calculate_iv_percentile_adjustment(self, iv_percentile: float) -> float:
        """
        Adjust strike preference based on IV percentile
        
        High IV (>70%): Prefer OTM strikes (cheap premium)
        Low IV (<30%): Prefer ATM/ITM strikes (directional plays)
        """
        if iv_percentile > 70:
            return 1.2  # Boost OTM strikes
        elif iv_percentile < 30:
            return 0.8  # Favor ATM/ITM
        else:
            return 1.0

    # ----------------------------------------------------------------------
    # CORE METHODS
    # ----------------------------------------------------------------------
    
    def analyze(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """Legacy method for compatibility"""
        return self.run(context)
    
    def _execute(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Input: enriched context from OptionsMoneyBrain
        Output: best strike candidate with probabilistic scoring
        """
        
        # Extract core data
        spot = context.get("spot", 0)
        iv = context.get("iv", 0.20)  # Default 20% IV
        dte = context.get("days_to_expiry", 30)
        iv_percentile = context.get("iv_percentile", 50)
        expected_move = context.get("expected_move", self._calculate_expected_move(spot, iv, dte))
        
        # 🆕 COMMODITY_FNO BLOCK
        if context.get("segment") == "COMMODITY_FNO":
            option_chain = context.get("option_chain", {})
            atm = option_chain.get("atm", 0)
            step = context.get("strike_step", 50)
            
            return {
                "status": "STRIKE_SELECTED",
                "atm": atm,
                "call_strike": atm + step,
                "put_strike": atm - step,
                "strike_step": step,
                "reason": "COMMODITY_FNO fixed strikes",
                "agent": self.name,
                "version": self.version
            }
        
        # EQUITY_FNO block
        if context.get("segment") == "EQUITY_FNO":
            option_chain = context.get("option_chain", {})
            atm = option_chain.get("atm", 0)
            step = context.get("strike_step", 100)
            
            return {
                "status": "STRIKE_SELECTED",
                "atm": atm,
                "call_strike": atm + step,
                "put_strike": atm - step,
                "strike_step": step,
                "reason": "EQUITY_FNO fixed strikes",
                "agent": self.name,
                "version": self.version
            }

        option_chain = context.get("option_chain", {})
        atm = option_chain.get("atm")
        strikes = option_chain.get("strikes", [])

        if not strikes or atm is None:
            return {
                "status": "NO_STRIKE",
                "reason": "Option chain incomplete",
                "agent": self.name,
                "version": self.version
            }

        # --- INTELLIGENCE DATA FOR QUANT SCORING ---
        intel = context.get("intelligence_data", {})
        
        # Get IV percentile adjustment
        iv_adjustment = self._calculate_iv_percentile_adjustment(iv_percentile)
        
        # Calculate expected move if not provided
        if expected_move == 0:
            expected_move = self._calculate_expected_move(spot, iv, dte)

        # --- PROBABILISTIC STRIKE SCORING ---
        candidates = []
        for s in strikes:
            strike_price = s.get("strike", 0)
            option_type = s.get("type", "CE")
            
            # Calculate probabilities
            prob_itm = self._calculate_probability_itm(
                spot, strike_price, iv, dte, option_type
            )
            
            prob_touch = self._probability_of_touch(prob_itm)
            
            delta = self._calculate_delta(
                spot, strike_price, iv, dte, option_type
            )
            
            # Distance from spot (normalized)
            distance = abs(strike_price - spot)
            distance_factor = max(0.1, 1 - (distance / (expected_move + 1)))
            
            # Probability weight (60% ITM, 40% Touch)
            probability_weight = (prob_itm * 0.6) + (prob_touch * 0.4)
            
            # Risk-reward consideration (closer strikes have better RR)
            rr_factor = 1 / (distance / expected_move + 0.5) if expected_move > 0 else 1.0
            
            # 🔥 PROBABILISTIC FINAL SCORE
            final_score = probability_weight * distance_factor * rr_factor * iv_adjustment
            
            # Add quant score if available
            quant_score = self._score_strike_quant(s, intel)
            final_score = final_score * 0.7 + quant_score * 0.3
            
            s["_prob_itm"] = round(prob_itm, 4)
            s["_prob_touch"] = round(prob_touch, 4)
            s["_delta"] = round(delta, 4)
            s["_distance_factor"] = round(distance_factor, 4)
            s["_rr_factor"] = round(rr_factor, 4)
            s["_score"] = round(final_score, 4)
            candidates.append(s)

        # Sort by probabilistic score
        candidates.sort(key=lambda x: x["_score"], reverse=True)
        best = candidates[0] if candidates else None

        if not best or best["_score"] < 0.3:  # Minimum threshold
            return {
                "status": "NO_TRADE",
                "reason": f"No quality strike found (best score: {best['_score'] if best else 0})",
                "agent": self.name,
                "version": self.version
            }

        # Prepare detailed reasoning
        reasoning = [
            f"Prob ITM: {best['_prob_itm']:.1%}",
            f"Prob Touch: {best['_prob_touch']:.1%}",
            f"Delta: {best['_delta']:.3f}",
            f"Expected Move: ₹{expected_move:.2f}",
            f"IV Percentile: {iv_percentile}%"
        ]

        return {
            "status": "STRIKE_SELECTED",
            "strike": best.get("strike"),
            "type": best.get("type"),
            "score": best["_score"],
            "prob_itm": best["_prob_itm"],
            "prob_touch": best["_prob_touch"],
            "delta": best["_delta"],
            "confidence": min(0.95, 0.5 + best["_score"] * 0.5),
            "reason": " | ".join(reasoning),
            "detailed_scores": {
                "prob_itm": best["_prob_itm"],
                "prob_touch": best["_prob_touch"],
                "delta": best["_delta"],
                "distance_factor": best["_distance_factor"],
                "rr_factor": best["_rr_factor"],
                "iv_adjustment": iv_adjustment
            },
            "expected_move": expected_move,
            "agent": self.name,
            "version": self.version
        }
    
    # ----------------------------------------------------------------------
    # QUANT SCORING METHODS
    # ----------------------------------------------------------------------
    
    def _score_strike_quant(self, strike: dict, intel: dict) -> float:
        """Score strike using quant desk methodology"""
        score = 0.5  # Base score
        
        # OI shift (institutional flow)
        oi_shift = strike.get("oi_shift", 0)
        score += min(oi_shift, 3) * 0.1
        
        # Volume (retail participation)
        volume = min(strike.get("volume", 0) / 10000, 5)  # Normalize to 0-5
        score += volume * 0.03
        
        # Theta acceleration (time decay)
        theta_accel = intel.get("theta_accel", 0)
        score += theta_accel * 0.1
        
        # IV lie (implied vs realized volatility gap)
        iv_lie = intel.get("iv_lie", 0)
        score += iv_lie * 0.1
        
        # Crowd pain (maximum pain theory)
        crowd_pain = intel.get("crowd_pain", 0)
        score += crowd_pain * 0.05

        return round(score, 3)
    
    def select_best(self, strikes: list, intel: dict):
        """Legacy method - maintained for compatibility"""
        scored = [(s, self._score_strike_quant(s, intel)) for s in strikes]
        scored.sort(key=lambda x: x[1], reverse=True)
        return scored[0][0] if scored else None