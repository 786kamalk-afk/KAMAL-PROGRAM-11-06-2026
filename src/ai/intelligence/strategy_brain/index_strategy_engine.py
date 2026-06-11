# src/ai/intelligence/strategy_brain/index_strategy_engine.py

from typing import Dict, Any, Optional
import logging

# Try to import VWAP strategy (optional)
try:
    from .strategies.vwap_reversal import VWAPReversalStrategy
    VWAP_AVAILABLE = True
except ImportError:
    VWAP_AVAILABLE = False
    print("⚠️ VWAP strategy not available in Index Engine")

logger = logging.getLogger(__name__)


class IndexStrategyEngine:
    """
    Index Strategy Engine - Handles NIFTY, BANKNIFTY, FINNIFTY strategies
    Updated with VWAP support
    """
    
    def __init__(self):
        self.name = "IndexStrategyEngine"
        self.confidence = 0.7  # Base confidence
        
        # Initialize VWAP strategy if available
        self.vwap_strategy = None
        if VWAP_AVAILABLE:
            try:
                self.vwap_strategy = VWAPReversalStrategy()
                print("✅ VWAP strategy integrated in Index Engine")
            except Exception as e:
                print(f"⚠️ Could not initialize VWAP: {e}")
    
    def calculate_edge(self, data):
        """
        Calculate overall edge by combining multiple strategies
        Returns edge value between -1 and 1
        """
        # Base edge calculation
        base_edge = self._calculate_base_edge(data)
        
        # Add VWAP edge if available
        vwap_edge = self.calculate_vwap_edge(data)
        
        # Combine edges (take max of both, but weighted by confidence)
        if abs(vwap_edge) > abs(base_edge):
            # VWAP gives stronger signal
            combined_edge = (vwap_edge * 0.7) + (base_edge * 0.3)
        else:
            # Base strategy is stronger
            combined_edge = (base_edge * 0.7) + (vwap_edge * 0.3)
        
        return combined_edge
    
    def calculate_vwap_edge(self, data):
        """
        Calculate edge using VWAP reversal strategy
        Returns edge between -1 and 1
        """
        if not self.vwap_strategy:
            return 0.0
        
        try:
            # Ensure data has required fields
            enhanced_data = self._enhance_data_for_vwap(data)
            edge = self.vwap_strategy.calculate_edge(enhanced_data)
            return edge
        except Exception as e:
            logger.warning(f"VWAP calculation error: {e}")
            return 0.0
    
    def _enhance_data_for_vwap(self, data):
        """Ensure data has all fields needed for VWAP calculation"""
        enhanced = data.copy() if isinstance(data, dict) else {}
        
        # Add default values if missing
        if "vwap" not in enhanced:
            # Approximate VWAP from price data
            if "high" in enhanced and "low" in enhanced and "close" in enhanced:
                # Simple approximation: (high + low + close) / 3
                enhanced["vwap"] = (enhanced.get("high", 0) + 
                                    enhanced.get("low", 0) + 
                                    enhanced.get("close", 0)) / 3
            else:
                enhanced["vwap"] = enhanced.get("spot", 0) or enhanced.get("close", 0) or 0
        
        return enhanced
    
    def _calculate_base_edge(self, data):
        """Original edge calculation logic"""
        try:
            spot = data.get("spot", 0)
            vix = data.get("vix", 15)
            trend = data.get("trend", "SIDEWAYS")
            range_bound = data.get("range_bound", False)
            
            # Simple edge calculation
            edge = 0.0
            
            if range_bound:
                if vix < 15:
                    edge = 0.3  # Mild positive for range with low volatility
                else:
                    edge = 0.1  # Neutral-positive
            else:
                if trend == "UPTREND":
                    edge = 0.5  # Positive for uptrend
                elif trend == "DOWNTREND":
                    edge = -0.3  # Negative for downtrend (put bias)
                else:
                    edge = 0.0  # Neutral
            
            return edge
        except:
            return 0.0
    
    def generate_signals(self, data):
        """Generate trading signals"""
        edge = self.calculate_edge(data)
        
        if edge > 0.3:
            signal = "BUY"
        elif edge < -0.3:
            signal = "SELL"
        else:
            signal = "NO_TRADE"
        
        return {
            "signal": signal,
            "edge": edge,
            "confidence": self.get_confidence()
        }
    
    def get_confidence(self):
        """Get strategy confidence"""
        return self.confidence
    
    # ========== EXISTING METHODS (Keep as is) ==========
    
    def select_strategy(self, context, horizon=None):
        """
        4️⃣ Index Strategy Engine (WEEKLY EXPIRY-aware)
        Master strategy selection with WEEKLY expiry awareness
        """
        # Check if it's weekly expiry day
        is_expiry_today = self._is_weekly_expiry_day(context)
        
        # If it's expiry day, override horizon to EXPIRY
        if is_expiry_today:
            horizon = "EXPIRY"
            context["weekly_expiry"] = True
            context["expiry_near"] = True
        
        # If horizon is provided, use it
        if horizon:
            return self._horizon_based_strategy(context, horizon, is_expiry_today)
        
        # Otherwise use existing decision logic
        return self.decide(context)
    
    def _horizon_based_strategy(self, context, horizon, is_expiry_today=False):
        """
        Horizon-based strategy selection with WEEKLY EXPIRY handling
        """
        # 🎯 SPECIAL CASE: WEEKLY EXPIRY DAY LOGIC
        if horizon == "EXPIRY" or is_expiry_today:
            return self._weekly_expiry_day_strategy(context)
        
        # Existing horizon logic with WEEKLY expiry awareness
        if horizon == "SCALPING":
            return self._weekly_expiry_aware_scalp(context, is_expiry_today)
        elif horizon == "INTRADAY":
            return self._weekly_expiry_aware_intraday(context, is_expiry_today)
        elif horizon == "SWING":
            return self._weekly_expiry_aware_swing(context, is_expiry_today)
        else:
            return {
                "name": "NO_TRADE",
                "structure": "NONE",
                "confidence": 0.0,
                "reason": f"Unknown horizon: {horizon}",
                "logic_type": "UNKNOWN_HORIZON"
            }
    
    def _weekly_expiry_day_strategy(self, context):
        """
        4️⃣ Index Strategy Engine (WEEKLY EXPIRY-aware)
        Special strategies for WEEKLY expiry day
        """
        range_bound = context.get("range_bound", False)
        vix = context.get("vix", 15)
        time_to_expiry = context.get("time_to_expiry_hours", 6)  # Hours left to expiry
        index_type = context.get("index", "NIFTY")  # NIFTY or BANKNIFTY
        
        # WEEKLY EXPIRY DAY specific logic
        if time_to_expiry < 3:
            # Last 3 hours before expiry - EXTREME CAUTION
            return {
                "name": "ATM_SCALP_ONLY",
                "structure": "ATM OPTION BUY - SMALL SIZE",
                "confidence": 0.55,
                "reason": f"Last {time_to_expiry}h to WEEKLY expiry - extreme gamma risk",
                "logic_type": "WEEKLY_EXPIRY_LAST_HOURS",
                "weekly_expiry": True,
                "max_holding": "15 minutes",
                "size_multiplier": 0.3,  # 30% of normal size
                "risk_note": "EXTREME GAMMA RISK - QUICK SCALPS ONLY"
            }
        
        if range_bound:
            # Range-bound WEEKLY expiry day - premium selling
            if vix < 16:
                return {
                    "name": "WEEKLY_IRON_CONDOR",
                    "structure": "SELL OTM WEEKLY OPTIONS",
                    "confidence": 0.70,
                    "reason": "WEEKLY expiry range-bound with low VIX",
                    "logic_type": "WEEKLY_EXPIRY_RANGE_LOW_VIX",
                    "weekly_expiry": True,
                    "max_holding": "Until expiry",
                    "profit_target": "50% of premium"
                }
            else:
                return {
                    "name": "WEEKLY_STRANGLE",
                    "structure": "SELL ATM WEEKLY OPTIONS",
                    "confidence": 0.65,
                    "reason": "WEEKLY expiry range-bound with moderate VIX",
                    "logic_type": "WEEKLY_EXPIRY_RANGE_MODERATE_VIX",
                    "weekly_expiry": True,
                    "hedge_advice": "Consider long options as hedge"
                }
        else:
            # Trending WEEKLY expiry day
            trend = context.get("trend", "SIDEWAYS")
            
            if trend == "UPTREND":
                return {
                    "name": "WEEKLY_CALL_SPREAD",
                    "structure": "BULL CALL SPREAD (WEEKLY)",
                    "confidence": 0.72,
                    "reason": "WEEKLY expiry in uptrend",
                    "logic_type": "WEEKLY_EXPIRY_UPTREND",
                    "weekly_expiry": True,
                    "strike_selection": "ATM +1 OTM"
                }
            elif trend == "DOWNTREND":
                return {
                    "name": "WEEKLY_PUT_SPREAD",
                    "structure": "BEAR PUT SPREAD (WEEKLY)",
                    "confidence": 0.72,
                    "reason": "WEEKLY expiry in downtrend",
                    "logic_type": "WEEKLY_EXPIRY_DOWNTREND",
                    "weekly_expiry": True,
                    "strike_selection": "ATM -1 OTM"
                }
            else:
                # Sideways but not range-bound
                return {
                    "name": "WEEKLY_ATM_SCALP",
                    "structure": "ATM OPTION BUY",
                    "confidence": 0.68,
                    "reason": "WEEKLY expiry in choppy market",
                    "logic_type": "WEEKLY_EXPIRY_CHOPPY",
                    "weekly_expiry": True,
                    "entry_timing": "Wait for clear breakout"
                }
    
    def _weekly_expiry_aware_scalp(self, context, is_expiry_today):
        """Scalping strategy with WEEKLY expiry awareness"""
        days_to_expiry = context.get("days_to_expiry", 5)
        
        if is_expiry_today:
            # WEEKLY expiry day scalping
            return {
                "name": "WEEKLY_ATM_SCALP",
                "structure": "ATM WEEKLY OPTION",
                "confidence": 0.62,
                "reason": "Scalping on WEEKLY expiry day",
                "logic_type": "SCALPING_WEEKLY_EXPIRY_DAY",
                "weekly_expiry": True,
                "time_preference": "Morning session (less gamma risk)",
                "avoid_time": "Last 2 hours (max gamma)"
            }
        elif days_to_expiry <= 2:
            # Day before expiry
            return {
                "name": "NEAR_EXPIRY_SCALP",
                "structure": "ATM OPTION",
                "confidence": 0.60,
                "reason": f"Scalping {days_to_expiry} days to WEEKLY expiry",
                "logic_type": "SCALPING_NEAR_WEEKLY_EXPIRY",
                "weekly_expiry": True,
                "gamma_warning": "Increasing gamma risk"
            }
        else:
            # Regular scalping (mid-week)
            return self._scalp(context)
    
    def _weekly_expiry_aware_intraday(self, context, is_expiry_today):
        """Intraday strategy with WEEKLY expiry awareness"""
        days_to_expiry = context.get("days_to_expiry", 5)
        vix = context.get("vix", 15)
        
        if is_expiry_today:
            # WEEKLY expiry day intraday
            if vix < 15:
                return {
                    "name": "WEEKLY_THETA_PLAY",
                    "structure": "SELL WEEKLY OPTIONS",
                    "confidence": 0.75,
                    "reason": "WEEKLY expiry day theta decay",
                    "logic_type": "INTRADAY_WEEKLY_EXPIRY_THETA",
                    "weekly_expiry": True,
                    "exit_rule": "Exit by 2 PM (before max gamma)"
                }
            else:
                return {
                    "name": "WEEKLY_SPREAD",
                    "structure": "VERTICAL SPREAD (WEEKLY)",
                    "confidence": 0.68,
                    "reason": "WEEKLY expiry with defined risk",
                    "logic_type": "INTRADAY_WEEKLY_EXPIRY_DEFINED_RISK",
                    "weekly_expiry": True,
                    "strike_distance": "Close strikes (less gamma)"
                }
        elif days_to_expiry <= 1:
            # Day before expiry
            return {
                "name": "PRE_EXPIRY_INTRA",
                "structure": "DEFINED RISK STRATEGIES",
                "confidence": 0.65,
                "reason": f"Intraday {days_to_expiry} day before WEEKLY expiry",
                "logic_type": "INTRADAY_PRE_WEEKLY_EXPIRY",
                "weekly_expiry": True,
                "advice": "Avoid naked options, use spreads"
            }
        else:
            # Regular intraday (early week)
            if vix < 15:
                return self._premium_selling(context)
            else:
                return self._directional_buy(context)
    
    def _weekly_expiry_aware_swing(self, context, is_expiry_today):
        """Swing strategy with WEEKLY expiry awareness"""
        days_to_expiry = context.get("days_to_expiry", 5)
        
        if is_expiry_today:
            # Avoid swing trades on expiry day
            return {
                "name": "NO_TRADE",
                "structure": "NONE",
                "confidence": 0.0,
                "reason": "Avoid swing trades on WEEKLY expiry day",
                "logic_type": "SWING_WEEKLY_EXPIRY_AVOID",
                "weekly_expiry": True
            }
        elif days_to_expiry <= 2:
            # Limited swing near expiry
            return {
                "name": "SHORT_TERM_SWING",
                "structure": "SPREAD STRATEGIES",
                "confidence": 0.65,
                "reason": f"Swing with {days_to_expiry} days to WEEKLY expiry",
                "logic_type": "SWING_NEAR_WEEKLY_EXPIRY",
                "weekly_expiry": True,
                "max_holding": "2 days max",
                "risk_note": "Theta decay accelerates near expiry"
            }
        else:
            # Regular swing (early in week)
            return self._swing_spread(context)
    
    def _is_weekly_expiry_day(self, context):
        """
        Check if today is WEEKLY expiry day
        NIFTY: Every Thursday
        BANKNIFTY: Every Wednesday
        """
        day_of_week = context.get("day_of_week", "").upper()
        index = context.get("index", "NIFTY").upper()
        expiry_near = context.get("expiry_near", False)
        
        # If context explicitly says expiry_near, trust it
        if expiry_near:
            return True
        
        # Weekly expiry day logic
        if index == "NIFTY" and day_of_week == "THURSDAY":
            return True
        elif index == "BANKNIFTY" and day_of_week == "WEDNESDAY":
            return True
        elif index in ["FINNIFTY", "MIDCPNIFTY"] and day_of_week == "TUESDAY":
            return True
        
        return False
    
    def get_weekly_expiry_advice(self, context):
        """Get WEEKLY expiry-specific trading advice"""
        is_expiry_today = self._is_weekly_expiry_day(context)
        days_to_expiry = context.get("days_to_expiry", 5)
        index = context.get("index", "NIFTY")
        
        advice = [
            f"📅 WEEKLY EXPIRY TRADING ({index})",
            f"Days to expiry: {days_to_expiry}"
        ]
        
        if is_expiry_today:
            advice.append("🎯 TODAY IS WEEKLY EXPIRY DAY!")
            advice.append("1. Position size: 50% of normal")
            advice.append("2. Focus on ATM options only")
            advice.append("3. Quick scalps (15-30 min max)")
            advice.append("4. Avoid last 2 hours (max gamma)")
            advice.append("5. Monitor OI changes closely")
            
            vix = context.get("vix", 15)
            if vix > 18:
                advice.append("⚠️ HIGH VIX ON EXPIRY - EXTREME CAUTION!")
                advice.append("   • Use defined risk spreads only")
                advice.append("   • Avoid naked positions")
        elif days_to_expiry <= 2:
            advice.append(f"⚠️ {days_to_expiry} DAYS TO WEEKLY EXPIRY")
            advice.append("1. Reduce position size by 30%")
            advice.append("2. Prefer spreads over naked options")
            advice.append("3. Monitor gamma exposure")
            advice.append("4. Theta decay accelerates")
        else:
            advice.append("✅ Normal trading week")
            advice.append("1. Full position size allowed")
            advice.append("2. All strategies available")
            advice.append("3. Focus on theta early in week")
        
        return "\n".join(advice)
    
    # ========== EXISTING METHODS (PLACEHOLDERS) ==========
    
    def decide(self, context, horizon=None):
        """Keep existing decide method"""
        if horizon:
            return self._horizon_based_strategy(context, horizon, self._is_weekly_expiry_day(context))
        return {
            "name": "INDEX_ENGINE_DEFAULT",
            "confidence": 0.6,
            "reason": "Default index strategy"
        }
    
    def select(self, market_context):
        """Keep existing select method"""
        return self.decide(market_context)
    
    def _scalp(self, context):
        """Scalping strategy placeholder"""
        return {
            "name": "INDEX_SCALP",
            "confidence": 0.6,
            "reason": "Regular scalping"
        }
    
    def _premium_selling(self, context):
        """Premium selling strategy placeholder"""
        return {
            "name": "INDEX_PREMIUM_SELL",
            "confidence": 0.7,
            "reason": "Premium selling in low vol"
        }
    
    def _directional_buy(self, context):
        """Directional buying strategy placeholder"""
        return {
            "name": "INDEX_DIRECTIONAL",
            "confidence": 0.65,
            "reason": "Directional trade"
        }
    
    def _swing_spread(self, context):
        """Swing spread strategy placeholder"""
        return {
            "name": "INDEX_SWING_SPREAD",
            "confidence": 0.68,
            "reason": "Swing with spreads"
        }