# src/ai/intelligence/strategy_brain/commodity_strategy_engine.py

class CommodityStrategyEngine:
    """
    GOLD / SILVER / CRUDE
    Focuses on GLOBAL momentum after Indian market close
    5️⃣ Commodity Strategy Engine (Momentum only)
    UPDATED: Added Commodity Options Support with Strike Selection
    """
    
    def __init__(self):
        self.name = "CommodityStrategyEngine"
        self.confidence = 0.65
    
    def select_strategy(self, context, horizon=None):
        """
        5️⃣ Commodity Strategy Engine (Momentum + Options)
        Select commodity strategy based on global momentum
        
        Args:
            context: Market context including global momentum, volume, etc.
            horizon: Time horizon (optional for backward compatibility)
            
        Returns:
            Strategy dictionary with details
        """
        # Check if it's commodity trading hours (post 5 PM)
        if not self._is_commodity_hours(context):
            return {
                "action": "NO_TRADE",
                "strategy": "NO_TRADE",
                "reason": "Outside commodity trading hours",
                "confidence": 0.0
            }
        
        # 🔥 NEW: Check if we have options data
        options_chain = context.get("options_chain", {})
        if options_chain and options_chain.get("chain"):
            # We have options data - check for options opportunities
            options_strategy = self._evaluate_options(options_chain, context)
            if options_strategy["action"] == "TRADE":
                return options_strategy
        
        # Check global momentum conditions (Version 2 logic)
        if self._has_strong_momentum(context):
            return self._momentum_strategy(context)
        
        # Check range conditions (Version 1 logic)
        if self._is_range_market(context):
            return self._range_strategy(context)
        
        # Default: No trade
        return {
            "action": "NO_TRADE",
            "strategy": "NO_TRADE",
            "reason": "No clear commodity edge",
            "confidence": 0.0
        }
    
    def _is_commodity_hours(self, context):
        """Check if it's commodity trading hours (5 PM to 11:30 PM)"""
        hour = context.get("hour", 0)
        return 17 <= hour <= 23.5  # 5 PM to 11:30 PM
    
    def _has_strong_momentum(self, context):
        """Check for strong global momentum (Version 2 logic)"""
        global_momentum = context.get("global_momentum", False)
        volume_spike = context.get("volume_spike", False)
        trend_strength = context.get("trend_strength", 0)
        us_session = context.get("us_session_open", False)
        
        # Condition 1: Global momentum + Volume spike
        if global_momentum and volume_spike:
            return True
            
        # Condition 2: Strong trend during US session
        if us_session and trend_strength > 0.65:
            return True
            
        # Condition 3: High edge score
        edge_score = self.detect_edge(context)
        if edge_score > 0.7:
            return True
            
        return False
    
    def _is_range_market(self, context):
        """Check for range-bound market (Version 1 logic)"""
        volatility = context.get("volatility", 1.0)
        trend = context.get("trend", "SIDEWAYS")
        global_session = context.get("global_session", False)
        
        # Low volatility range market
        if volatility < 1.2 and trend == "SIDEWAYS":
            return True
            
        # Non-US session (Asian/London)
        if not global_session:
            return True
            
        return False
    
    def _momentum_strategy(self, context):
        """Momentum-based strategies"""
        edge_score = self.detect_edge(context)
        us_session = context.get("us_session_open", False)
        volume_spike = context.get("volume_spike", False)
        
        if edge_score > 0.75 and us_session and volume_spike:
            # Strong breakout momentum
            return {
                "action": "TRADE",
                "strategy": "FUTURE_BREAKOUT",
                "style": "MOMENTUM",
                "instrument": "FUTURES",
                "reason": "Strong global momentum with volume spike",
                "confidence": min(0.9, edge_score + 0.1)
            }
        elif edge_score > 0.6:
            # Standard momentum play
            return {
                "action": "TRADE",
                "strategy": "FUTURES_MOMENTUM",
                "style": "TREND_FOLLOWING",
                "instrument": "FUTURES",
                "reason": "Global momentum detected",
                "confidence": edge_score
            }
        else:
            # Option momentum
            return {
                "action": "TRADE",
                "strategy": "OPTION_BUY",
                "style": "DIRECTIONAL",
                "instrument": "ITM_OPTIONS",
                "reason": "Trend strength supports option buying",
                "confidence": 0.7
            }
    
    def _range_strategy(self, context):
        """Range-bound strategies"""
        volatility = context.get("volatility", 1.0)
        edge_score = self.detect_edge(context)
        
        if volatility < 1.1 and edge_score > 0.55:
            # Very low volatility - theta play
            return {
                "action": "TRADE",
                "strategy": "SHORT_STRANGLE",
                "style": "THETA_SELLING",
                "instrument": "OPTIONS_STRANGLE",
                "reason": "Low volatility range market",
                "confidence": 0.75
            }
        else:
            # Mean reversion play
            return {
                "action": "TRADE",
                "strategy": "MEAN_REVERSION",
                "style": "RANGE_BOUND",
                "instrument": "FUTURES",
                "reason": "Range-bound mean reversion",
                "confidence": 0.65
            }
    
    # ========== NEW: OPTIONS EVALUATION WITH STRIKE SELECTION ==========
    
    def _evaluate_options(self, options_chain, context):
        """Evaluate commodity options for trading opportunities with strike selection"""
        chain = options_chain.get("chain", [])
        spot = options_chain.get("spot", 0)
        symbol = options_chain.get("symbol", "")
        
        if not chain or spot == 0:
            return {"action": "NO_TRADE", "reason": "No options data"}
        
        # Calculate edge based on options data
        edge, direction = self._calculate_options_edge(chain, context)
        
        if edge <= 0.55:
            return {"action": "NO_TRADE", "reason": f"Options edge too low: {edge:.2f}"}
        
        # Use existing strike selector
        strike_data = None
        try:
            # Import the existing strike selector
            from src.ai.intelligence.options.options_strike_selector import strike_selector
            
            # Use the same strike selector that INDEX uses
            strike_data = strike_selector.select_strike(
                spot_price=spot,
                direction=direction,
                asset_class="COMMODITY",
                symbol=symbol,
                options_chain=chain
            )
            
            print(f"🎯 Strike selector suggested: {strike_data}")
            
        except Exception as e:
            print(f"⚠️ Strike selector error: {e}, using fallback")
            # Fallback to ATM strike
            # For GOLD, spot is around 75000-80000, strikes are around 750-800 (divided by 100)
            target_strike = spot / 100 if "GOLD" in symbol.upper() else spot / 100
            atm_strike_data = min(chain, key=lambda x: abs(x['strike'] - target_strike))
            
            strike_data = {
                "atm_strike": atm_strike_data['strike'],
                "suggested_strikes": [atm_strike_data['strike'] - 100, atm_strike_data['strike'], atm_strike_data['strike'] + 100],
                "selected_strike": atm_strike_data['strike'],
                "selected_type": "CE" if direction == "BULLISH" else "PE",
                "option_type": "ATM",
                "all_strikes": [atm_strike_data['strike'] - 200, atm_strike_data['strike'] - 100, 
                               atm_strike_data['strike'], 
                               atm_strike_data['strike'] + 100, atm_strike_data['strike'] + 200],
                "spot": spot,
                "direction": direction
            }
        
        # Build response with strike selection
        return {
            "action": "TRADE",
            "strategy": "COMMODITY_OPTION",
            "style": "DIRECTIONAL",
            "instrument": "OPTIONS",
            "instrument_type": "OPTION",
            "symbol": symbol,
            "strike": strike_data.get("selected_strike") if strike_data else None,
            "option_type": strike_data.get("selected_type") if strike_data else ("CE" if direction == "BULLISH" else "PE"),
            "direction": direction,
            "reason": f"Strong options momentum for {symbol} (edge: {edge:.2f})",
            "confidence": min(0.85, edge),
            "edge": edge,
            "strike_suggestion": strike_data  # This will be used by UI
        }
    
    def _calculate_options_edge(self, chain, context):
        """Calculate edge from options data and determine direction"""
        edge = 0.0
        
        # Calculate total volume and OI
        total_ce_vol = sum(o.get('volume', 0) for o in chain if o.get('type') == 'CE')
        total_pe_vol = sum(o.get('volume', 0) for o in chain if o.get('type') == 'PE')
        total_ce_oi = sum(o.get('oi', 0) for o in chain if o.get('type') == 'CE')
        total_pe_oi = sum(o.get('oi', 0) for o in chain if o.get('type') == 'PE')
        
        # Volume analysis
        if total_ce_vol + total_pe_vol > 10000:
            edge += 0.15
            
        # OI analysis
        if total_ce_oi + total_pe_oi > 20000:
            edge += 0.10
        
        # Volume imbalance (calls vs puts)
        if total_ce_vol > total_pe_vol * 1.5:
            edge += 0.15
            direction = "BULLISH"
        elif total_pe_vol > total_ce_vol * 1.5:
            edge += 0.15
            direction = "BEARISH"
        else:
            direction = "NEUTRAL"
            edge += 0.05
        
        # OI imbalance
        if total_ce_oi > total_pe_oi * 1.5:
            edge += 0.10
            if direction == "NEUTRAL":
                direction = "BULLISH"
        elif total_pe_oi > total_ce_oi * 1.5:
            edge += 0.10
            if direction == "NEUTRAL":
                direction = "BEARISH"
        
        # US session factor
        if context.get("us_session_open", False):
            edge += 0.08
            
        # Volume spike in underlying
        if context.get("volume_spike", False):
            edge += 0.08
            
        return min(edge, 0.85), direction
    
    # ========== BACKWARD COMPATIBILITY ==========
    
    def select(self, context):
        """Backward compatibility - old select method"""
        result = self.select_strategy(context)
        if result["action"] == "TRADE":
            return result["strategy"]
        return "NO_TRADE"
    
    def decide(self, context, horizon=None):
        """Backward compatibility - old decide method"""
        result = self.select_strategy(context, horizon)
        
        # Convert to old format
        if result["action"] == "TRADE":
            response = {
                "name": result["strategy"],
                "structure": result.get("instrument", "FUTURES"),
                "confidence": result["confidence"],
                "reason": result["reason"]
            }
            # Add strike suggestion if available
            if "strike_suggestion" in result:
                response["strike_suggestion"] = result["strike_suggestion"]
            return response
        else:
            return {
                "name": "NO_TRADE",
                "structure": "NONE",
                "confidence": 0.0,
                "reason": result["reason"]
            }
    
    # ========== EXISTING METHODS (KEEP AS IS) ==========
    
    def generate(self, context: dict, edge: float) -> dict:
        """Keep existing generate method"""
        hour = context.get("hour")
        vol = context.get("volatility")
        trend = context.get("trend_bias")

        # ❌ Avoid dead zone
        if hour < 17:
            return {
                "action": "NO_TRADE",
                "reason": "COMMODITY_LOW_VOLUME_PHASE"
            }

        # 🔥 US SESSION TREND MONEY
        if 19 <= hour <= 23 and edge > 0.6:
            return {
                "action": "TRADE",
                "segment": "COMMODITY",
                "style": "INTRADAY_TREND",
                "strategy": "FUTURES_TREND_FOLLOW",
                "reason": "US_SESSION_MOMENTUM"
            }

        # 🔁 Range Play (Theta / Mean Reversion)
        if vol == "LOW" and edge > 0.55:
            return {
                "action": "TRADE",
                "segment": "COMMODITY",
                "style": "RANGE",
                "strategy": "MEAN_REVERSION"
            }

        return {"action": "NO_TRADE"}
    
    def detect_edge(self, commodity_context):
        """Keep existing detect_edge method"""
        score = 0

        if commodity_context.get("global_trend") == "BULLISH":
            score += 0.35

        if commodity_context.get("volume_spike", False):
            score += 0.25

        if commodity_context.get("us_session_open", False):
            score += 0.20

        if commodity_context.get("oi_build_up", False):
            score += 0.20

        return round(score, 2)