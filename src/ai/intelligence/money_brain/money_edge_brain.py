"""
MONEY EDGE BRAIN
Real edge calculation - Asli paisa banane ka advantage hai ya nahi
🔥 STEP 3: Money Brain Guard - AI readiness only guard
🔥 STEP 4: Edge Fix - Soft risk penalties instead of hard blocks
🔥 FIXED: NEUTRAL bias, trap signals, bad market states now reduce edge instead of blocking
🔥 ADDED: Trend & Flow boosts for strong directional moves
🔥 FIXED: Direction now properly passed from analysis to return (CALL/PUT, not NEUTRAL)
"""

from typing import Dict, Any, Tuple, Optional
import numpy as np

class MoneyEdgeBrain:
    """Calculates the REAL trading edge - not just signals"""
    
    def __init__(self):
        self.edge_thresholds = {
            "NO_TRADE": 0.55,
            "SMALL_TRADE": 0.65,
            "CONVICTION_TRADE": 0.75,
            "MAX_CONVICTION": 0.85
        }
        
        # 🔥 STEP 4: Risk penalty configurations (SOFT penalties - reduce edge, don't block)
        self.risk_penalties = {
            "REVERSAL_ZONE": 0.30,      # Heavy penalty in reversal zones
            "FAKE_BREAKOUT": 0.15,       # Light penalty for fake breakouts (was hard block, now penalized)
            "NEUTRAL_BIAS": 0.20,        # Moderate penalty when no clear bias (was hard block, now penalized)
            "TRAP_SIGNAL": 0.20,         # Moderate penalty for trap signals (was hard block, now penalized)
            "LOW_VOLUME": 0.15,          # Light penalty for low volume
            "HIGH_SPREAD": 0.20          # Penalty for wide spreads
        }
    
    # 🔥 STEP 3: SAFETY GUARD - Only AI readiness is hard block now
    def analyze(self, context: Any) -> Dict[str, Any]:
        """
        🚫 SAFETY GUARD: Only AI readiness is a hard block
        Other conditions reduce edge instead of blocking
        
        Args:
            context: Market context object or dict with trading parameters
            
        Returns:
            Dict with decision and reason if blocked, or full analysis
        """
        # 🚫 GUARD 1: AI Readiness Check (ONLY HARD BLOCK REMAINING)
        if not getattr(context, "ai_ready", True):
            return {
                "decision": "NO_TRADE", 
                "reason": "AI_NOT_READY",
                "edge_score": 0.0,
                "category": "BLOCKED",
                "direction": "NEUTRAL",  # No direction when AI not ready
                "trade_mode": "NO_TRADE"
            }
        
        # ✅ SOFT CHECKS: These now reduce edge instead of blocking
        # (Moved to _apply_risk_penalties method)
        
        # If AI is ready, proceed with normal edge calculation
        edge_score = self.calculate_edge(context)
        category, recommendation = self.get_edge_category(edge_score)
        should_trade = self.should_trade(edge_score)
        
        # 🔥 FIX: Calculate proper direction based on context
        direction = self._calculate_direction(context, edge_score, should_trade)
        trade_mode = self._get_trade_mode(category, direction)
        
        # 🔥 FIXED RETURN WITH PROPER DIRECTION
        return {
            "decision": category,
            "direction": direction,  # ✅ FIXED: Now returns CALL/PUT/SELL_STRADDLE, not NEUTRAL
            "edge": edge_score,
            "confidence": edge_score,
            "trade_mode": trade_mode,
            "reason": recommendation if should_trade else "INSUFFICIENT_EDGE",
            "edge_score": edge_score,
            "category": category,
            "should_trade": should_trade
        }
    
    def _calculate_direction(self, context: Any, edge_score: float, should_trade: bool) -> str:
        """
        Calculate proper trading direction based on market context
        
        Returns:
            "CALL", "PUT", "SELL_STRADDLE", or "NEUTRAL"
        """
        if not should_trade or edge_score < self.edge_thresholds["NO_TRADE"]:
            return "NEUTRAL"
        
        # Extract bias and trend from context
        if isinstance(context, dict):
            bias = context.get("bias", "")
            trend = context.get("trend", "")
            market_state = context.get("market_state", "")
            flow = context.get("flow", 0)
            momentum = context.get("momentum", 0)
            strategy_type = context.get("strategy_type", "")
        else:
            bias = getattr(context, "bias", "")
            trend = getattr(context, "trend", "")
            market_state = getattr(context, "market_state", "")
            flow = getattr(context, "flow", 0)
            momentum = getattr(context, "momentum", 0)
            strategy_type = getattr(context, "strategy_type", "")
        
        # 🔥 Direction logic - based on bias first
        if bias == "BULLISH":
            return "CALL"
        elif bias == "BEARISH":
            return "PUT"
        
        # If bias is NEUTRAL, use trend
        if trend == "BULLISH":
            return "CALL"
        elif trend == "BEARISH":
            return "PUT"
        
        # If still neutral, check for non-directional strategies
        if strategy_type in ["IRON_CONDOR", "STRANGLE", "STRADDLE"]:
            return "SELL_STRADDLE"
        
        # Check for reversal zones - might indicate sell straddle/strangle
        if market_state == "REVERSAL_ZONE" and edge_score > 0.7:
            return "SELL_STRADDLE"
        
        # Flow based direction (large flow indicates direction)
        if flow > 5000000:  # $5M+ flow
            # Need to determine flow direction from context
            call_flow = context.get("call_flow", 0) if isinstance(context, dict) else getattr(context, "call_flow", 0)
            put_flow = context.get("put_flow", 0) if isinstance(context, dict) else getattr(context, "put_flow", 0)
            
            if call_flow > put_flow * 1.5:
                return "CALL"
            elif put_flow > call_flow * 1.5:
                return "PUT"
        
        # Momentum based direction
        if momentum > 0.005:
            return "CALL"
        elif momentum < -0.005:
            return "PUT"
        
        # Default - if we have edge but no clear direction, use non-directional
        if edge_score > 0.65:
            return "SELL_STRADDLE"
        
        return "NEUTRAL"
    
    def _get_trade_mode(self, category: str, direction: str) -> str:
        """Determine trade mode based on category and direction"""
        if category == "NO_TRADE":
            return "NO_TRADE"
        
        # Non-directional strategies
        if direction == "SELL_STRADDLE":
            return "SELL_STRADDLE"
        
        # Directional strategies
        if direction in ["CALL", "PUT"]:
            if category == "MAX_CONVICTION":
                return "BUY"  # High conviction = directional buying
            elif category == "CONVICTION":
                return "BUY"
            elif category == "SMALL_EDGE":
                return "DEBIT_SPREAD"  # Reduced risk with spreads
            else:
                return "CREDIT_SPREAD"
        
        return "NO_TRADE"
    
    def calculate_edge(self, context: Dict[str, Any]) -> float:
        """
        Calculate comprehensive edge score (0.0 to 1.0)
        
        🔥 STEP 4: Risk penalties applied after base calculation
        🔥 ADDED: Trend & Flow boosts for strong directional moves
        
        Edge components:
        1. Volatility mismatch (IV vs HV)
        2. Option chain positioning
        3. Time decay advantage
        4. Structure location (Support/Resistance)
        5. News/event risk
        """
        edge_score = 0.0
        
        # 1. Volatility Edge (30%)
        volatility_edge = self._calculate_volatility_edge(context)
        edge_score += volatility_edge * 0.30
        
        # 2. Positioning Edge (25%)
        positioning_edge = self._calculate_positioning_edge(context)
        edge_score += positioning_edge * 0.25
        
        # 3. Time Edge (20%)
        time_edge = self._calculate_time_edge(context)
        edge_score += time_edge * 0.20
        
        # 4. Structure Edge (15%)
        structure_edge = self._calculate_structure_edge(context)
        edge_score += structure_edge * 0.15
        
        # 5. News Edge (10%)
        news_edge = self._calculate_news_edge(context)
        edge_score += news_edge * 0.10
        
        # Ensure score is between 0 and 1
        edge_score = min(1.0, max(0.0, edge_score))
        
        # 🔥 STRONG TREND BOOST - Reward strong directional moves
        if isinstance(context, dict):
            trend = context.get("trend", "")
            momentum = context.get("momentum", 0)
            flow = context.get("flow", 0)
        else:
            trend = getattr(context, "trend", "")
            momentum = getattr(context, "momentum", 0)
            flow = getattr(context, "flow", 0)
        
        if trend == "BULLISH" and momentum > 0.004:
            edge_score += 0.05
            print(f"🔥 TREND BOOST: +0.05 (BULLISH + momentum={momentum:.4f})")
        
        if flow > 5000000:  # $5M+ flow
            edge_score += 0.05
            print(f"🔥 FLOW BOOST: +0.05 (flow=${flow:,.0f})")
        
        # 🔥 STEP 4: RISK PENALTIES - Apply after base calculation (SOFT PENALTIES)
        edge_score = self._apply_risk_penalties(edge_score, context)
        
        # 🔥 Ensure edge doesn't go below 0 after penalties
        edge_score = max(0.0, edge_score)
        
        # Round to 2 decimal places
        return round(edge_score, 2)
    
    # 🔥 STEP 4: Risk Penalty Application (SOFT - reduces edge, never blocks)
    def _apply_risk_penalties(self, edge: float, context: Dict[str, Any]) -> float:
        """
        Apply SOFT risk penalties based on market conditions
        Penalizes edge scores in dangerous market states
        NEVER blocks trades - just reduces conviction
        
        Changes from previous version:
        - NEUTRAL bias: was NO_TRADE, now -0.20 edge penalty
        - TRAP signal: was NO_TRADE, now -0.20 edge penalty
        - FAKE_BREAKOUT: was NO_TRADE, now -0.15 edge penalty
        """
        penalties_applied = []
        
        # Get market state from context (handle both dict and object)
        if isinstance(context, dict):
            market_state = context.get("market_state", "")
            bias = context.get("bias", "")
            trap_signal = context.get("trap_signal", False)
        else:
            market_state = getattr(context, "market_state", "")
            bias = getattr(context, "bias", "")
            trap_signal = getattr(context, "trap_signal", False)
        
        # ✅ Penalty 1: Neutral Bias (SOFT - -0.20 instead of NO_TRADE)
        if bias == "NEUTRAL":
            edge -= self.risk_penalties["NEUTRAL_BIAS"]
            penalties_applied.append(f"NEUTRAL_BIAS(-{self.risk_penalties['NEUTRAL_BIAS']})")
        
        # ✅ Penalty 2: Trap Signal (SOFT - -0.20 instead of NO_TRADE)
        if trap_signal and trap_signal != "NO_TRAP":
            edge -= self.risk_penalties["TRAP_SIGNAL"]
            penalties_applied.append(f"TRAP_SIGNAL(-{self.risk_penalties['TRAP_SIGNAL']})")
        
        # ✅ Penalty 3: Fake Breakout (SOFT - -0.15 instead of NO_TRADE)
        if market_state == "FAKE_BREAKOUT":
            edge -= self.risk_penalties["FAKE_BREAKOUT"]
            penalties_applied.append(f"FAKE_BREAKOUT(-{self.risk_penalties['FAKE_BREAKOUT']})")
        
        # ✅ Penalty 4: Reversal Zone (still heavy penalty)
        if market_state == "REVERSAL_ZONE":
            edge -= self.risk_penalties["REVERSAL_ZONE"]
            penalties_applied.append(f"REVERSAL_ZONE(-{self.risk_penalties['REVERSAL_ZONE']})")
        
        # Log penalties if any were applied
        if penalties_applied:
            # Calculate original edge for display
            original_edge = edge
            for p in penalties_applied:
                # Extract penalty value from string like "NEUTRAL_BIAS(-0.2)"
                import re
                match = re.search(r'\(-([\d.]+)\)', p)
                if match:
                    original_edge += float(match.group(1))
            print(f"🔥 SOFT RISK PENALTIES APPLIED: {', '.join(penalties_applied)}")
            print(f"   Edge: {original_edge:.2f} → {max(0, edge):.2f} (trade still possible if edge remains above threshold)")
        
        return max(0, edge)
    
    def _calculate_volatility_edge(self, context: Dict[str, Any]) -> float:
        """Implied vs Historical volatility mismatch"""
        if isinstance(context, dict):
            iv = context.get("implied_vol", 0)
            hv = context.get("realized_vol", 0)
        else:
            iv = getattr(context, "implied_vol", 0)
            hv = getattr(context, "realized_vol", 0)
        
        if iv == 0 or hv == 0:
            return 0.0
        
        # IV > HV by 20% = Edge (selling premium)
        if iv > hv * 1.2:
            return 0.9
        # HV > IV by 20% = Edge (buying premium)
        elif hv > iv * 1.2:
            return 0.8
        # Within 20% = No edge
        else:
            return 0.3
    
    def _calculate_positioning_edge(self, context: Dict[str, Any]) -> float:
        """Option chain positioning analysis"""
        if isinstance(context, dict):
            oi_data = context.get("option_chain", {})
            current_price = context.get("current_price", 0)
        else:
            oi_data = getattr(context, "option_chain", {})
            current_price = getattr(context, "current_price", 0)
        
        if not oi_data:
            return 0.0
        
        put_call_ratio = oi_data.get("put_call_ratio", 1.0)
        max_pain = oi_data.get("max_pain", 0)
        
        if current_price == 0:
            return 0.0
        
        edge = 0.5  # Neutral
        
        # PCR analysis
        if put_call_ratio > 1.3:  # Bearish sentiment
            if current_price < max_pain:  # Price below max pain = bullish edge
                edge = 0.8
        elif put_call_ratio < 0.7:  # Bullish sentiment
            if current_price > max_pain:  # Price above max pain = bearish edge
                edge = 0.8
        
        # OI concentration analysis
        oi_concentration = oi_data.get("oi_concentration", 0)
        if oi_concentration > 0.7:  # High concentration at strikes
            edge = max(edge, 0.7)
        
        return edge
    
    def _calculate_time_edge(self, context: Dict[str, Any]) -> float:
        """Time decay (theta) advantage calculation"""
        if isinstance(context, dict):
            days_to_expiry = context.get("days_to_expiry", 7)
            strategy_type = context.get("strategy_type", "NEUTRAL")
        else:
            days_to_expiry = getattr(context, "days_to_expiry", 7)
            strategy_type = getattr(context, "strategy_type", "NEUTRAL")
        
        # Theta decay accelerates in last 7 days
        if days_to_expiry <= 7:
            if strategy_type in ["SELLING", "CREDIT_SPREAD", "IRON_CONDOR"]:
                return 0.9  # High edge for sellers
            else:
                return 0.3  # Low edge for buyers
        elif days_to_expiry <= 14:
            return 0.7 if strategy_type == "SELLING" else 0.5
        else:
            return 0.5  # Neutral
    
    def _calculate_structure_edge(self, context: Dict[str, Any]) -> float:
        """Price location relative to structure"""
        if isinstance(context, dict):
            current_price = context.get("current_price", 0)
            support = context.get("support", 0)
            resistance = context.get("resistance", 0)
        else:
            current_price = getattr(context, "current_price", 0)
            support = getattr(context, "support", 0)
            resistance = getattr(context, "resistance", 0)
        
        if current_price == 0 or support == 0 or resistance == 0:
            return 0.0
        
        range_height = resistance - support
        if range_height == 0:
            return 0.0
        
        # How close to support/resistance (normalized)
        dist_to_support = abs(current_price - support) / range_height
        dist_to_resistance = abs(current_price - resistance) / range_height
        
        # Near structure = higher edge
        if dist_to_support < 0.1:  # Within 10% of support
            return 0.8
        elif dist_to_resistance < 0.1:  # Within 10% of resistance
            return 0.8
        elif dist_to_support < 0.2 or dist_to_resistance < 0.2:
            return 0.6
        else:
            return 0.4  # Middle of range
    
    def _calculate_news_edge(self, context: Dict[str, Any]) -> float:
        """Event/news risk assessment"""
        if isinstance(context, dict):
            has_scheduled_event = context.get("has_scheduled_event", False)
            event_importance = context.get("event_importance", 0)
            time_to_event = context.get("time_to_event_hours", 24)
        else:
            has_scheduled_event = getattr(context, "has_scheduled_event", False)
            event_importance = getattr(context, "event_importance", 0)
            time_to_event = getattr(context, "time_to_event_hours", 24)
        
        if not has_scheduled_event:
            return 0.9  # No event risk = high edge
        
        # High importance event soon = low edge
        if event_importance > 0.7 and time_to_event < 4:
            return 0.2
        elif event_importance > 0.5 and time_to_event < 12:
            return 0.4
        elif event_importance > 0.3 and time_to_event < 24:
            return 0.6
        else:
            return 0.8
    
    def get_edge_category(self, edge_score: float) -> Tuple[str, str]:
        """Get edge category and trading recommendation"""
        if edge_score >= self.edge_thresholds["MAX_CONVICTION"]:
            return "MAX_CONVICTION", "FULL SIZE - STRONG EDGE"
        elif edge_score >= self.edge_thresholds["CONVICTION_TRADE"]:
            return "CONVICTION", "NORMAL SIZE - GOOD EDGE"
        elif edge_score >= self.edge_thresholds["SMALL_TRADE"]:
            return "SMALL_EDGE", "REDUCED SIZE - MODERATE EDGE"
        elif edge_score >= self.edge_thresholds["NO_TRADE"]:
            return "MINIMAL", "VERY SMALL SIZE - MINIMAL EDGE"
        else:
            return "NO_TRADE", "NO TRADE - INSUFFICIENT EDGE"
    
    def should_trade(self, edge_score: float) -> bool:
        """Binary decision: Trade or No Trade"""
        return edge_score >= self.edge_thresholds["NO_TRADE"]
    
    # 🔥 Quick guard check - only AI readiness is hard block
    def quick_guard_check(self, context: Any) -> Tuple[bool, str]:
        """
        Quick safety check without full analysis
        Only AI readiness is a hard block now
        
        Returns:
            Tuple[bool, str]: (passes_guard, reason_if_blocked)
        """
        # AI Readiness (ONLY HARD BLOCK)
        if not getattr(context, "ai_ready", True):
            return False, "AI_NOT_READY"
        
        # All other conditions are soft penalties now
        return True, "GUARDS_PASSED"