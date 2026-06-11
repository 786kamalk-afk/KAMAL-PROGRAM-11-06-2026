"""
STRATEGY SELECTION BRAIN
📍 KYA STRATEGY LENI HAI
"""
class StrategySelectionBrain:
    def __init__(self):
        self.strategies = {
            "CALL_BUY": {"risk": "HIGH", "reward": "HIGH", "timeframe": "INTRADAY"},
            "PUT_BUY": {"risk": "HIGH", "reward": "HIGH", "timeframe": "INTRADAY"},
            "IRON_CONDOR": {"risk": "MEDIUM", "reward": "MEDIUM", "timeframe": "SWING"},
            "STRANGLE": {"risk": "HIGH", "reward": "HIGH", "timeframe": "EVENT"},
            "STRADDLE": {"risk": "HIGH", "reward": "HIGH", "timeframe": "EVENT"},
            "CREDIT_SPREAD": {"risk": "LOW", "reward": "LOW", "timeframe": "SWING"},
            "DEBIT_SPREAD": {"risk": "MEDIUM", "reward": "MEDIUM", "timeframe": "INTRADAY"}
        }
    
    def select_strategy(self, market_mood, edge, regime, time_of_day):
        # RULE BASED STRATEGY SELECTION
        if regime == "GLOBAL_COMMODITY_SESSION":
            return "IRON_CONDOR"
        elif edge > 0.75 and market_mood == "STRONG_TREND":
            return "CALL_BUY" if market_mood == "BULLISH" else "PUT_BUY"
        elif regime == "MID_DAY_RANGE":
            return "CREDIT_SPREAD"
        elif "EVENT" in market_mood:
            return "STRADDLE"
        elif edge > 0.65 and volatility == "HIGH":
            return "STRANGLE"
        else:
            return "IRON_CONDOR"  # Default safe strategy