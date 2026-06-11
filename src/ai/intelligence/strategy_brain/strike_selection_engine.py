# strike_selection_engine.py

from dataclasses import dataclass
from typing import Dict, List, Optional, Any, Union  # <-- UNION ADDED HERE
import math


@dataclass
class StrikeDecision:
    structure: str
    strikes: Dict[str, int]
    expiry: str
    confidence: float
    reasoning: List[str]
    calculation_method: str  # NEW: Track how strike was calculated


class StrikeSelectionEngine:
    """
    MASTER STRIKE SELECTION ENGINE
    --------------------------------
    Decides EXACT strikes & option legs.
    This is where MONEY is decided.
    
    Supports both IV-based and ATR-based calculations
    """
    
    def __init__(self, segment: str = "INDEX"):
        # Segment-specific strike gaps
        self.strike_gaps = {
            "INDEX": 50,      # NIFTY/BANKNIFTY
            "BANKNIFTY": 100,
            "FINNIFTY": 50,
            "EQUITY": 5,      # Stock options
            "COMMODITY": 10   # Crude/Gold
        }
        self.strike_gap = self.strike_gaps.get(segment, 50)
    
    # -------------------------------------------------
    # MAIN ENTRY POINT (ENHANCED)
    # -------------------------------------------------
    def select(
        self,
        context: Dict,
        strategy: str
    ) -> Union[int, Dict[str, int], StrikeDecision]:
        """
        Flexible entry point - supports both simple and advanced modes
        """
        # Check if context has required data for advanced mode
        if all(key in context for key in ["iv", "realized_vol", "option_chain"]):
            return self.select_advanced(context, strategy)
        else:
            return self.select_simple(context, strategy)
    
    def select_advanced(
        self,
        context: Dict,
        strategy: str
    ) -> StrikeDecision:
        """
        Advanced strike selection with IV-based calculations
        (Your existing code)
        """
        spot = context.get("spot")
        iv = context.get("iv", 0.15)
        realized_vol = context.get("realized_vol", 0.15)
        days_to_expiry = context.get("dte", 5)
        option_chain = context.get("option_chain", {})
        segment = context.get("segment", "INDEX")
        support = context.get("support", spot * 0.98)
        resistance = context.get("resistance", spot * 1.02)
        
        reasons = []
        
        # 🔹 Expiry Type
        expiry = "WEEKLY" if days_to_expiry <= 7 else "MONTHLY"
        
        # 🔹 Expected Move Calculation
        expected_move = spot * iv * math.sqrt(days_to_expiry / 365)
        lower_range = spot - expected_move
        upper_range = spot + expected_move
        
        atm = self._round_to_strike(spot)
        
        # =====================================================
        # 📈 DIRECTIONAL BUY (CALL / PUT)
        # =====================================================
        if strategy in ["CALL_BUY", "PUT_BUY", "ATM_OPTION_SCALP", "ATM_SCALP"]:
            
            # Use ATR if available for scalping strategies
            atr = context.get("atr")
            if atr and strategy in ["ATM_OPTION_SCALP", "ATM_SCALP"]:
                strike = atm
                method = "ATR_BASED_SCALP"
                reasons.append("ATR used for scalping strike selection")
            else:
                strike = atm
                method = "IV_BASED_ATM"
                reasons.append("ATM strike chosen for optimal delta & liquidity")
            
            if strategy in ["CALL_BUY", "ATM_SCALP"]:
                reasons.append("Bullish directional bias")
            elif strategy == "PUT_BUY":
                reasons.append("Bearish directional bias")
            
            return StrikeDecision(
                structure=strategy,
                strikes={"MAIN": strike},
                expiry=expiry,
                confidence=0.72,
                reasoning=reasons,
                calculation_method=method
            )
        
        # =====================================================
        # 🧱 IRON CONDOR (RANGE / THETA)
        # =====================================================
        if strategy == "IRON_CONDOR":
            
            # Use ATR if available, otherwise use IV
            atr = context.get("atr")
            if atr:
                call_sell = self._round_to_strike(spot + 2 * atr)
                put_sell = self._round_to_strike(spot - 2 * atr)
                call_buy = self._round_to_strike(spot + 4 * atr)
                put_buy = self._round_to_strike(spot - 4 * atr)
                method = "ATR_BASED_RANGE"
                reasons.append("ATR-based range calculation")
            else:
                call_sell = self._round_to_strike(upper_range)
                put_sell = self._round_to_strike(lower_range)
                call_buy = self._round_to_strike(call_sell + 200)
                put_buy = self._round_to_strike(put_sell - 200)
                method = "IV_BASED_RANGE"
                reasons.append("IV-based expected move calculation")
            
            reasons.extend([
                "Market expected to stay range-bound",
                "Strikes placed outside expected move",
                "Defined risk via hedge legs",
                "Theta decay advantage"
            ])
            
            return StrikeDecision(
                structure="IRON_CONDOR",
                strikes={
                    "CALL_SELL": call_sell,
                    "CALL_BUY": call_buy,
                    "PUT_SELL": put_sell,
                    "PUT_BUY": put_buy
                },
                expiry=expiry,
                confidence=0.80,
                reasoning=reasons,
                calculation_method=method
            )
        
        # =====================================================
        # 🔗 DIRECTIONAL CALL/PUT (NEW)
        # =====================================================
        if strategy == "DIRECTIONAL_CALL_PUT":
            atr = context.get("atr", spot * 0.004)
            bias = context.get("bias", "NEUTRAL")
            
            if bias == "BULLISH":
                strike = self._round_to_strike(spot + atr)
                reasons.append("Bullish bias - strike above spot")
            else:
                strike = self._round_to_strike(spot - atr)
                reasons.append("Bearish bias - strike below spot")
            
            reasons.append("ATR-based directional strike")
            
            return StrikeDecision(
                structure="DIRECTIONAL_CALL_PUT",
                strikes={"MAIN": strike},
                expiry=expiry,
                confidence=0.70,
                reasoning=reasons,
                calculation_method="ATR_BASED_DIRECTIONAL"
            )
        
        # =====================================================
        # 🔗 STRANGLE (EVENT / IV PLAY)
        # =====================================================
        if strategy == "SHORT_STRANGLE":
            
            # Use ATR if available, otherwise use IV
            atr = context.get("atr")
            if atr:
                call_sell = self._round_to_strike(spot + 3 * atr)
                put_sell = self._round_to_strike(spot - 3 * atr)
                method = "ATR_BASED_STRANGLE"
            else:
                call_sell = self._round_to_strike(spot + expected_move * 1.2)
                put_sell = self._round_to_strike(spot - expected_move * 1.2)
                method = "IV_BASED_STRANGLE"
            
            reasons.extend([
                "High IV environment" if iv > 0.2 else "Normal IV environment",
                "Expecting volatility crush",
                "Wide strikes for safety buffer"
            ])
            
            return StrikeDecision(
                structure="SHORT_STRANGLE",
                strikes={
                    "CALL_SELL": call_sell,
                    "PUT_SELL": put_sell
                },
                expiry=expiry,
                confidence=0.68,
                reasoning=reasons,
                calculation_method=method
            )
        
        # =====================================================
        # 🪙 COMMODITY FUTURES
        # =====================================================
        if strategy == "FUTURES":
            
            reasons.extend([
                "High conviction directional move",
                "Better liquidity in futures than options",
                "Avoiding theta decay"
            ])
            
            return StrikeDecision(
                structure="FUTURES",
                strikes={"ENTRY_PRICE": round(spot, 2)},
                expiry="NA",
                confidence=0.75,
                reasoning=reasons,
                calculation_method="SPOT_PRICE"
            )
        
        # =====================================================
        # ❌ FALLBACK — NO TRADE
        # =====================================================
        return StrikeDecision(
            structure="NO_TRADE",
            strikes={},
            expiry="NA",
            confidence=0.0,
            reasoning=["No safe strike configuration found"],
            calculation_method="NONE"
        )
    
    def select_simple(
        self,
        context: Dict,
        strategy: str
    ) -> Union[int, Dict[str, int]]:
        """
        Simple strike selection for basic contexts
        (Version 2 logic)
        """
        spot = context.get("spot_price", context.get("spot", 0))
        atr = context.get("atr", spot * 0.004)
        
        # Round to nearest strike gap
        def round_strike(price):
            return round(price / self.strike_gap) * self.strike_gap
        
        if strategy in ["ATM_OPTION_SCALP", "ATM_SCALP"]:
            return round_strike(spot)
        
        if strategy == "DIRECTIONAL_CALL_PUT":
            bias = context.get("bias", "NEUTRAL")
            if bias == "BULLISH":
                return round_strike(spot + atr)
            else:
                return round_strike(spot - atr)
        
        if strategy == "IRON_CONDOR":
            return {
                "call_sell": round_strike(spot + 2 * atr),
                "put_sell": round_strike(spot - 2 * atr),
                "call_buy": round_strike(spot + 4 * atr),
                "put_buy": round_strike(spot - 4 * atr)
            }
        
        # Fallback
        return round_strike(spot)
    
    def _round_to_strike(self, price: float) -> int:
        """Round price to nearest strike"""
        return round(price / self.strike_gap) * self.strike_gap
    
    def get_strike_details(
        self,
        strike: int,
        context: Dict
    ) -> Dict[str, Any]:
        """Get detailed information about a strike"""
        spot = context.get("spot", 0)
        iv = context.get("iv", 0.15)
        
        # Calculate moneyness
        if strike > spot:
            moneyness = "OTM" if (strike - spot) > (self.strike_gap * 0.5) else "ATM"
        elif strike < spot:
            moneyness = "OTM" if (spot - strike) > (self.strike_gap * 0.5) else "ATM"
        else:
            moneyness = "ATM"
        
        # Delta approximation
        distance = abs(strike - spot) / spot
        if moneyness == "ATM":
            delta = 0.5
        elif strike > spot:  # OTM Call
            delta = max(0.05, 0.5 - distance * 2)
        else:  # OTM Put
            delta = max(0.05, 0.5 - distance * 2)
        
        return {
            "strike": strike,
            "moneyness": moneyness,
            "approx_delta": round(delta, 2),
            "distance_from_spot": round(abs(strike - spot), 2),
            "distance_percent": round(abs(strike - spot) / spot * 100, 2)
        }