# src/ai/intelligence/strategy_brain/equity_strategy_engine.py

class EquityStrategyEngine:
    """
    Equity Strategy Engine with Liquidity Filter
    6️⃣ Equity Strategy Engine (Liquidity filter)
    """
    
    def select_strategy(self, context, horizon):
        """
        Select equity strategy based on liquidity and time horizon
        
        Args:
            context: Market context including liquidity
            horizon: Time horizon (SCALPING, INTRADAY, SWING)
            
        Returns:
            Strategy name or "NO_TRADE"
        """
        # 🚨 CRITICAL: LIQUIDITY CHECK FIRST
        if not self._is_liquid(context):
            return {
                "action": "NO_TRADE",
                "strategy": "NO_TRADE",
                "reason": "Insufficient liquidity",
                "confidence": 0.0
            }
        
        # Based on horizon
        if horizon == "SCALPING":
            return self._scalping_strategy(context)
        elif horizon == "INTRADAY":
            return self._intraday_strategy(context)
        elif horizon == "SWING":
            return self._swing_strategy(context)
        else:
            return {
                "action": "NO_TRADE",
                "strategy": "NO_TRADE",
                "reason": "Invalid time horizon",
                "confidence": 0.0
            }
    
    def _is_liquid(self, context):
        """
        Check if the stock is liquid enough for trading
        """
        # Multiple liquidity checks
        volume = context.get("volume", 0)
        avg_volume = context.get("avg_volume", 0)
        bid_ask_spread = context.get("bid_ask_spread", 0.0)
        liquid_flag = context.get("liquid", False)
        
        # Rule 1: Explicit flag
        if not liquid_flag:
            return False
            
        # Rule 2: Volume check (minimum 100k shares)
        if volume < 100000:
            return False
            
        # Rule 3: Average volume check (above 50% of average)
        if volume < (avg_volume * 0.5):
            return False
            
        # Rule 4: Bid-ask spread check (max 0.2%)
        if bid_ask_spread > 0.002:
            return False
            
        return True
    
    def _scalping_strategy(self, context):
        """
        High-frequency scalping strategies
        """
        momentum = context.get("momentum", "NEUTRAL")
        volatility = context.get("volatility", "NORMAL")
        
        if momentum == "STRONG" and volatility == "HIGH":
            return {
                "action": "TRADE",
                "strategy": "VWAP_SCALP",
                "style": "SCALPING",
                "instrument": "FUTURES",
                "reason": "Strong momentum with high volatility",
                "confidence": 0.75
            }
        else:
            return {
                "action": "TRADE",
                "strategy": "PRICE_ACTION_SCALP",
                "style": "SCALPING",
                "instrument": "OPTIONS",
                "reason": "Standard price action scalping",
                "confidence": 0.65
            }
    
    def _intraday_strategy(self, context):
        """
        Intraday trading strategies
        """
        breakout_flag = context.get("breakout_setup", False)
        trend = context.get("trend", "SIDEWAYS")
        
        if breakout_flag:
            return {
                "action": "TRADE",
                "strategy": "BREAKOUT_BUY",
                "style": "INTRADAY",
                "instrument": "FUTURES",
                "reason": "Breakout pattern identified",
                "confidence": 0.80
            }
        elif trend == "UPTREND":
            return {
                "action": "TRADE",
                "strategy": "INTRADAY_OPTION",
                "style": "INTRADAY",
                "instrument": "CALL_OPTIONS",
                "reason": "Uptrend continuation",
                "confidence": 0.70
            }
        elif trend == "DOWNTREND":
            return {
                "action": "TRADE",
                "strategy": "INTRADAY_OPTION",
                "style": "INTRADAY",
                "instrument": "PUT_OPTIONS",
                "reason": "Downtrend continuation",
                "confidence": 0.70
            }
        else:
            return {
                "action": "TRADE",
                "strategy": "MEAN_REVERSION",
                "style": "INTRADAY",
                "instrument": "OPTIONS",
                "reason": "Range-bound mean reversion",
                "confidence": 0.60
            }
    
    def _swing_strategy(self, context):
        """
        Swing trading strategies
        """
        earnings_near = context.get("earnings_near", False)
        sector_trend = context.get("sector_trend", "NEUTRAL")
        
        if earnings_near:
            return {
                "action": "TRADE",
                "strategy": "EARNINGS_OR_TECH_SWING",
                "style": "SWING",
                "instrument": "OPTIONS_STRADDLE",
                "reason": "Pre-earnings volatility play",
                "confidence": 0.75
            }
        elif sector_trend == "BULLISH":
            return {
                "action": "TRADE",
                "strategy": "DELIVERY_SWING",
                "style": "SWING",
                "instrument": "CASH_DELIVERY",
                "reason": "Sector bullish swing",
                "confidence": 0.80
            }
        else:
            return {
                "action": "TRADE",
                "strategy": "TECHNICAL_SWING",
                "style": "SWING",
                "instrument": "FUTURES",
                "reason": "Technical pattern swing trade",
                "confidence": 0.70
            }
    
    def decide(self, context, horizon=None):
        """
        Backward compatibility method
        """
        if horizon is None:
            horizon = context.get("horizon", "INTRADAY")
        
        result = self.select_strategy(context, horizon)
        
        # Convert to old format if needed
        if isinstance(result, dict):
            return {
                "name": result["strategy"],
                "structure": result.get("instrument", "UNKNOWN"),
                "confidence": result["confidence"],
                "reason": result["reason"]
            }
        
        return result