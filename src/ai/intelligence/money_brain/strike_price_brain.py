"""
STRIKE PRICE BRAIN
📍 STRIKE + ENTRY + SL + TARGET
"""
class StrikePriceBrain:
    def __init__(self):
        self.option_chain_logic = {
            "ATM": {"delta": 0.5, "premium": "MODERATE"},
            "OTM": {"delta": 0.3, "premium": "LOW"},
            "ITM": {"delta": 0.7, "premium": "HIGH"}
        }
    
    def decide_strike(self, spot_price, strategy, volatility):
        if strategy in ["CALL_BUY", "PUT_BUY"]:
            strike = self._get_directional_strike(spot_price, strategy)
        elif strategy == "IRON_CONDOR":
            strike = self._get_condor_strikes(spot_price)
        elif strategy == "STRADDLE":
            strike = self._get_straddle_strike(spot_price)
        else:
            strike = self._get_default_strike(spot_price)
        
        entry, sl, t1, t2 = self._calculate_levels(strike, strategy, volatility)
        
        return {
            "strike": strike,
            "entry": entry,
            "sl": sl,
            "t1": t1,
            "t2": t2
        }
    
    def _get_directional_strike(self, spot, strategy):
        if strategy == "CALL_BUY":
            return f"{int(spot + 100)} CE"
        else:
            return f"{int(spot - 100)} PE"
    
    def _calculate_levels(self, strike, strategy, volatility):
        base_premium = 100
        if volatility == "HIGH":
            base_premium *= 1.5
        elif volatility == "LOW":
            base_premium *= 0.7
            
        entry = base_premium
        sl = int(base_premium * 0.65)  # 35% stop loss
        t1 = int(base_premium * 1.5)   # 50% target
        t2 = int(base_premium * 2.0)   # 100% target
        
        return entry, sl, t1, t2