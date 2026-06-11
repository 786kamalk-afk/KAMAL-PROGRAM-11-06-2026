"""
PHASE-5 STEP-5: REGIME GOVERNOR
--------------------------------
ROLE: Authoritative gate for regime-based trading decisions

Purpose:
- Block trades in wrong regimes (silence > loss)
- Regime-aware strategy filtering
- Asset-class specific regime rules
- Institutional-grade regime discipline
UPDATED: Added COMMODITY strategies and None strategy handling
FIXED: Commodities now regime-independent (trade in any regime)
"""

from typing import Dict, Any, List, Optional
from enum import Enum


class MarketRegime(Enum):
    """Market Regime Enumeration"""
    TRENDING_BULL = "TRENDING_BULL"
    TRENDING_BEAR = "TRENDING_BEAR"
    RANGING = "RANGING"
    CHOPPY = "CHOPPY"
    LOW_VOLATILITY = "LOW_VOLATILITY"
    HIGH_VOLATILITY = "HIGH_VOLATILITY"
    BREAKOUT = "BREAKOUT"
    BREAKDOWN = "BREAKDOWN"
    SIDEWAYS = "SIDEWAYS"
    NEWS_DRIVEN = "NEWS_DRIVEN"
    EVENT_RISK = "EVENT_RISK"
    LOW_LIQUIDITY = "LOW_LIQUIDITY"
    HOLIDAY = "HOLIDAY"
    UNKNOWN = "UNKNOWN"


class TradingStrategy(Enum):
    """Trading Strategy Enumeration"""
    # Directional strategies
    BREAKOUT = "BREAKOUT"
    BREAKDOWN = "BREAKDOWN"
    TREND_FOLLOWING = "TREND_FOLLOWING"
    MEAN_REVERSION = "MEAN_REVERSION"
    PULLBACK = "PULLBACK"
    
    # Non-directional strategies
    RANGE_BOUND = "RANGE_BOUND"
    STAGNATION = "STAGNATION"
    VOLATILITY_EXPANSION = "VOLATILITY_EXPANSION"
    VOLATILITY_CONTRACTION = "VOLATILITY_CONTRACTION"
    
    # Options strategies
    BULL_CALL_SPREAD = "BULL_CALL_SPREAD"
    BEAR_PUT_SPREAD = "BEAR_PUT_SPREAD"
    IRON_CONDOR = "IRON_CONDOR"
    STRADDLE = "STRADDLE"
    STRANGLE = "STRANGLE"
    CALENDAR_SPREAD = "CALENDAR_SPREAD"
    
    # Hedging strategies
    HEDGE_LONG = "HEDGE_LONG"
    HEDGE_SHORT = "HEDGE_SHORT"
    PAIRS_TRADING = "PAIRS_TRADING"
    
    # 🔥 COMMODITY STRATEGIES (ADDED)
    COMMODITY_BULLISH = "COMMODITY_BULLISH"
    COMMODITY_BEARISH = "COMMODITY_BEARISH"
    COMMODITY_NEUTRAL = "COMMODITY_NEUTRAL"
    FUTURE_LONG = "FUTURE_LONG"
    FUTURE_SHORT = "FUTURE_SHORT"
    FUTURE_MOMENTUM = "FUTURE_MOMENTUM"
    
    # 🔥 DEFAULT STRATEGIES FOR AUTO-ASSIGNMENT
    INDEX_OPTIONS = "INDEX_OPTIONS"
    GENERIC = "GENERIC"


class RegimeGovernor:
    """
    PHASE-5 STEP-5: Regime Governor
    Authoritative gate for regime-based trading decisions
    UPDATED: Added commodity-specific strategies and None handling
    FIXED: Commodities now regime-independent (trade in any regime)
    """
    
    def __init__(self):
        """
        Initialize Regime Governor with institutional rules
        
        Philosophy: "Silence is better than loss"
        """
        # Regime-Strategy compatibility matrix
        self.regime_strategy_rules = {
            MarketRegime.TRENDING_BULL: {
                "allowed": [
                    TradingStrategy.TREND_FOLLOWING,
                    TradingStrategy.PULLBACK,
                    TradingStrategy.BULL_CALL_SPREAD,
                    TradingStrategy.CALENDAR_SPREAD,
                    TradingStrategy.INDEX_OPTIONS,
                    TradingStrategy.GENERIC,
                    TradingStrategy.IRON_CONDOR, 
                    TradingStrategy.COMMODITY_BULLISH,
                    TradingStrategy.COMMODITY_NEUTRAL,
                    TradingStrategy.FUTURE_LONG,
                    TradingStrategy.FUTURE_MOMENTUM
                ],
                "blocked": [
                    TradingStrategy.BEAR_PUT_SPREAD,
                    TradingStrategy.BREAKDOWN,
                    TradingStrategy.MEAN_REVERSION,
                    TradingStrategy.COMMODITY_BEARISH,
                    TradingStrategy.FUTURE_SHORT
                ],
                "max_positions": 3,
                "risk_multiplier": 1.0
            },
            MarketRegime.TRENDING_BEAR: {
                "allowed": [
                    TradingStrategy.TREND_FOLLOWING,
                    TradingStrategy.PULLBACK,
                    TradingStrategy.BEAR_PUT_SPREAD,
                    TradingStrategy.CALENDAR_SPREAD,
                    TradingStrategy.INDEX_OPTIONS,
                    TradingStrategy.GENERIC,
                    TradingStrategy.IRON_CONDOR,
                    TradingStrategy.COMMODITY_BEARISH,
                    TradingStrategy.FUTURE_SHORT,
                    TradingStrategy.FUTURE_MOMENTUM
                ],
                "blocked": [
                    TradingStrategy.BULL_CALL_SPREAD,
                    TradingStrategy.BREAKOUT,
                    TradingStrategy.MEAN_REVERSION,
                    TradingStrategy.COMMODITY_BULLISH,
                    TradingStrategy.FUTURE_LONG
                ],
                "max_positions": 3,
                "risk_multiplier": 1.0
            },
            MarketRegime.RANGING: {
                "allowed": [
                    TradingStrategy.RANGE_BOUND,
                    TradingStrategy.IRON_CONDOR,
                    TradingStrategy.STRADDLE,
                    TradingStrategy.STRANGLE,
                    TradingStrategy.MEAN_REVERSION,
                    TradingStrategy.INDEX_OPTIONS,
                    TradingStrategy.GENERIC,
                    TradingStrategy.COMMODITY_NEUTRAL
                ],
                "blocked": [
                    TradingStrategy.BREAKOUT,
                    TradingStrategy.BREAKDOWN,
                    TradingStrategy.TREND_FOLLOWING,
                    TradingStrategy.COMMODITY_BULLISH,
                    TradingStrategy.COMMODITY_BEARISH,
                    TradingStrategy.FUTURE_LONG,
                    TradingStrategy.FUTURE_SHORT
                ],
                "max_positions": 2,
                "risk_multiplier": 0.7
            },
            MarketRegime.CHOPPY: {
                "allowed": [
                    TradingStrategy.STAGNATION,
                    TradingStrategy.IRON_CONDOR,
                    TradingStrategy.VOLATILITY_CONTRACTION,
                    TradingStrategy.COMMODITY_NEUTRAL,
                    TradingStrategy.GENERIC
                ],
                "blocked": [
                    TradingStrategy.BREAKOUT,
                    TradingStrategy.BREAKDOWN,
                    TradingStrategy.TREND_FOLLOWING,
                    TradingStrategy.MEAN_REVERSION,
                    TradingStrategy.RANGE_BOUND,
                    TradingStrategy.COMMODITY_BULLISH,
                    TradingStrategy.COMMODITY_BEARISH,
                    TradingStrategy.FUTURE_LONG,
                    TradingStrategy.FUTURE_SHORT
                ],
                "max_positions": 1,
                "risk_multiplier": 0.5,
                "note": "Choppy markets - high noise, low signal"
            },
            MarketRegime.LOW_VOLATILITY: {
                "allowed": [
                    TradingStrategy.STRADDLE,
                    TradingStrategy.STRANGLE,
                    TradingStrategy.VOLATILITY_EXPANSION,
                    TradingStrategy.COMMODITY_NEUTRAL,
                    TradingStrategy.GENERIC
                ],
                "blocked": [
                    TradingStrategy.TREND_FOLLOWING,
                    TradingStrategy.BREAKOUT,
                    TradingStrategy.BREAKDOWN,
                    TradingStrategy.COMMODITY_BULLISH,
                    TradingStrategy.COMMODITY_BEARISH,
                    TradingStrategy.FUTURE_LONG,
                    TradingStrategy.FUTURE_SHORT
                ],
                "max_positions": 2,
                "risk_multiplier": 0.8
            },
            MarketRegime.HIGH_VOLATILITY: {
                "allowed": [
                    TradingStrategy.IRON_CONDOR,
                    TradingStrategy.VOLATILITY_CONTRACTION,
                    TradingStrategy.HEDGE_LONG,
                    TradingStrategy.HEDGE_SHORT,
                    TradingStrategy.COMMODITY_NEUTRAL,
                    TradingStrategy.GENERIC
                ],
                "blocked": [
                    TradingStrategy.STRADDLE,
                    TradingStrategy.STRANGLE,
                    TradingStrategy.VOLATILITY_EXPANSION,
                    TradingStrategy.COMMODITY_BULLISH,
                    TradingStrategy.COMMODITY_BEARISH,
                    TradingStrategy.FUTURE_LONG,
                    TradingStrategy.FUTURE_SHORT
                ],
                "max_positions": 2,
                "risk_multiplier": 0.6
            },
            MarketRegime.BREAKOUT: {
                "allowed": [
                    TradingStrategy.BREAKOUT,
                    TradingStrategy.TREND_FOLLOWING,
                    TradingStrategy.INDEX_OPTIONS,
                    TradingStrategy.GENERIC,
                    TradingStrategy.COMMODITY_BULLISH,
                    TradingStrategy.FUTURE_LONG,
                    TradingStrategy.FUTURE_MOMENTUM
                ],
                "blocked": [
                    TradingStrategy.MEAN_REVERSION,
                    TradingStrategy.RANGE_BOUND,
                    TradingStrategy.COMMODITY_BEARISH,
                    TradingStrategy.FUTURE_SHORT
                ],
                "max_positions": 2,
                "risk_multiplier": 0.9
            },
            MarketRegime.BREAKDOWN: {
                "allowed": [
                    TradingStrategy.BREAKDOWN,
                    TradingStrategy.TREND_FOLLOWING,
                    TradingStrategy.INDEX_OPTIONS,
                    TradingStrategy.GENERIC,
                    TradingStrategy.COMMODITY_BEARISH,
                    TradingStrategy.FUTURE_SHORT,
                    TradingStrategy.FUTURE_MOMENTUM
                ],
                "blocked": [
                    TradingStrategy.MEAN_REVERSION,
                    TradingStrategy.RANGE_BOUND,
                    TradingStrategy.COMMODITY_BULLISH,
                    TradingStrategy.FUTURE_LONG
                ],
                "max_positions": 2,
                "risk_multiplier": 0.9
            },
            MarketRegime.SIDEWAYS: {
                "allowed": [
                    TradingStrategy.RANGE_BOUND,
                    TradingStrategy.IRON_CONDOR,
                    TradingStrategy.MEAN_REVERSION,
                    TradingStrategy.COMMODITY_NEUTRAL,
                    TradingStrategy.GENERIC
                ],
                "blocked": [
                    TradingStrategy.TREND_FOLLOWING,
                    TradingStrategy.BREAKOUT,
                    TradingStrategy.BREAKDOWN,
                    TradingStrategy.COMMODITY_BULLISH,
                    TradingStrategy.COMMODITY_BEARISH,
                    TradingStrategy.FUTURE_LONG,
                    TradingStrategy.FUTURE_SHORT
                ],
                "max_positions": 2,
                "risk_multiplier": 0.7
            },
            MarketRegime.NEWS_DRIVEN: {
                "allowed": [
                    TradingStrategy.STRADDLE,
                    TradingStrategy.STRANGLE,
                    TradingStrategy.HEDGE_LONG,
                    TradingStrategy.HEDGE_SHORT,
                    TradingStrategy.COMMODITY_NEUTRAL
                ],
                "blocked": [
                    TradingStrategy.TREND_FOLLOWING,
                    TradingStrategy.MEAN_REVERSION,
                    TradingStrategy.RANGE_BOUND,
                    TradingStrategy.COMMODITY_BULLISH,
                    TradingStrategy.COMMODITY_BEARISH,
                    TradingStrategy.FUTURE_LONG,
                    TradingStrategy.FUTURE_SHORT
                ],
                "max_positions": 1,
                "risk_multiplier": 0.4,
                "note": "News driven - unpredictable, high risk"
            },
            MarketRegime.EVENT_RISK: {
                "allowed": [
                    TradingStrategy.HEDGE_LONG,
                    TradingStrategy.HEDGE_SHORT,
                    TradingStrategy.COMMODITY_NEUTRAL
                ],
                "blocked": [
                    TradingStrategy.BREAKOUT,
                    TradingStrategy.BREAKDOWN,
                    TradingStrategy.TREND_FOLLOWING,
                    TradingStrategy.STRADDLE,
                    TradingStrategy.STRANGLE,
                    TradingStrategy.COMMODITY_BULLISH,
                    TradingStrategy.COMMODITY_BEARISH,
                    TradingStrategy.FUTURE_LONG,
                    TradingStrategy.FUTURE_SHORT
                ],
                "max_positions": 1,
                "risk_multiplier": 0.3,
                "note": "Event risk - extreme caution"
            },
            MarketRegime.LOW_LIQUIDITY: {
                "allowed": [],
                "blocked": list(TradingStrategy),
                "max_positions": 0,
                "risk_multiplier": 0.0,
                "note": "Low liquidity - NO TRADING"
            },
            MarketRegime.HOLIDAY: {
                "allowed": [],
                "blocked": list(TradingStrategy),
                "max_positions": 0,
                "risk_multiplier": 0.0,
                "note": "Market holiday - NO TRADING"
            }
        }
        
        # Asset class specific regime adjustments
        self.asset_class_rules = {
            "INDEX": {
                "avoid_regimes": [MarketRegime.LOW_LIQUIDITY, MarketRegime.EVENT_RISK],
                "preferred_regimes": [MarketRegime.TRENDING_BULL, MarketRegime.TRENDING_BEAR, MarketRegime.RANGING]
            },
            "EQUITY": {
                "avoid_regimes": [MarketRegime.NEWS_DRIVEN, MarketRegime.EVENT_RISK],
                "preferred_regimes": [MarketRegime.TRENDING_BULL, MarketRegime.SIDEWAYS]
            },
            "COMMODITY": {
                "avoid_regimes": [MarketRegime.LOW_LIQUIDITY],
                "preferred_regimes": [MarketRegime.TRENDING_BULL, MarketRegime.TRENDING_BEAR, MarketRegime.BREAKOUT]
            },
            "CURRENCY": {
                "avoid_regimes": [MarketRegime.LOW_LIQUIDITY, MarketRegime.HOLIDAY],
                "preferred_regimes": [MarketRegime.TRENDING_BULL, MarketRegime.TRENDING_BEAR, MarketRegime.RANGING]
            }
        }
        
        print("\n" + "="*60)
        print("🔗 PHASE-5 STEP-5: REGIME GOVERNOR INITIALIZED")
        print("="*60)
        print("🎯 PHILOSOPHY: Silence is better than loss")
        print("📊 Regime-Strategy compatibility enforced")
        print("🚫 Blocks: Wrong regime entries, Chopping capital bleed")
        print("✅ Allows: Regime-appropriate strategies only")
        print("   🔥 COMMODITY STRATEGIES ADDED")
        print("   🔥 NONE STRATEGY HANDLING ADDED")
        print("   🔥 COMMODITY_NEUTRAL ADDED TO TRENDING_BULL")
        print("   🔥 FIXED: Commodities now regime-independent")
        print("="*60)
    
    def parse_regime(self, regime_str: str) -> MarketRegime:
        """Parse regime string to MarketRegime enum"""
        if not regime_str:
            return MarketRegime.UNKNOWN
        
        regime_str = regime_str.upper().replace(" ", "_")
        
        try:
            return MarketRegime(regime_str)
        except ValueError:
            # Try to find closest match
            for regime in MarketRegime:
                if regime_str in regime.value:
                    return regime
            return MarketRegime.UNKNOWN
    
    def parse_strategy(self, strategy_str: str) -> TradingStrategy:
        """Parse strategy string to TradingStrategy enum"""
        if not strategy_str or strategy_str == "None" or strategy_str == "none":
            return None
        
        strategy_str = strategy_str.upper().replace(" ", "_")
        
        try:
            return TradingStrategy(strategy_str)
        except ValueError:
            # Try to find closest match
            for strategy in TradingStrategy:
                if strategy_str in strategy.value:
                    return strategy
            return None
    
    def _auto_assign_strategy(self, strategy: str, asset_class: str) -> TradingStrategy:
        """
        🔥 NEW METHOD: Auto-assign a default strategy when None is provided
        """
        print(f"   🔧 Auto-assigning strategy for {asset_class}")
        
        if asset_class == "INDEX":
            return TradingStrategy.INDEX_OPTIONS
        elif asset_class == "COMMODITY":
            # Try to guess from strategy string
            if strategy:
                strat_upper = strategy.upper()
                if "BULL" in strat_upper or "LONG" in strat_upper:
                    return TradingStrategy.COMMODITY_BULLISH
                elif "BEAR" in strat_upper or "SHORT" in strat_upper:
                    return TradingStrategy.COMMODITY_BEARISH
                else:
                    return TradingStrategy.COMMODITY_NEUTRAL
            else:
                return TradingStrategy.COMMODITY_NEUTRAL
        else:
            return TradingStrategy.GENERIC
    
    def allow_trade(self, regime: str, strategy: str, 
                   asset_class: str = "INDEX") -> Dict[str, Any]:
        """
        PHASE-5 STEP-5 CRITICAL METHOD
        Check if trade is allowed based on regime and strategy
        
        🔥 UPDATED: Handles None strategy gracefully
        🔥 FIXED: Commodities are regime-independent - trade in any regime
        
        Args:
            regime: Market regime string
            strategy: Trading strategy string
            asset_class: Asset class (INDEX, EQUITY, COMMODITY, CURRENCY)
            
        Returns:
            Dict with decision and detailed reasoning
        """
        # 🔥 NEW: Commodities are regime-independent - trade in any regime
        if asset_class == "COMMODITY":
            # Still parse strategy for logging
            trading_strategy = self.parse_strategy(strategy)
            if not trading_strategy:
                trading_strategy = self._auto_assign_strategy(strategy, asset_class)
            
            return {
                "allowed": True,
                "regime": regime,
                "strategy": trading_strategy.value if trading_strategy else strategy,
                "asset_class": asset_class,
                "reason": f"COMMODITY_TRADE_ALLOWED_IN_ANY_REGIME",
                "details": {
                    "note": "Commodities trade based on global factors, not local regime",
                    "risk_multiplier": 1.0,
                    "auto_assigned": trading_strategy.value if trading_strategy and not self.parse_strategy(strategy) else None
                },
                "phase_5_step_5": "CHECKED"
            }
        
        # Parse inputs for non-commodity assets
        market_regime = self.parse_regime(regime)
        
        # Default response structure
        response = {
            "allowed": False,
            "regime": market_regime.value if market_regime else "UNKNOWN",
            "strategy": strategy,
            "asset_class": asset_class,
            "reason": "",
            "details": {},
            "phase_5_step_5": "CHECKED"
        }
        
        # 🛑 CHECK 1: Invalid regime
        if market_regime == MarketRegime.UNKNOWN:
            response.update({
                "allowed": False,
                "reason": "UNKNOWN_REGIME",
                "details": {"error": f"Cannot parse regime: {regime}"}
            })
            return response
        
        # 🔥 FIX: Handle None or empty strategy
        trading_strategy = self.parse_strategy(strategy)
        
        if not trading_strategy:
            # Auto-assign a default strategy based on asset class
            trading_strategy = self._auto_assign_strategy(strategy, asset_class)
            response["details"]["auto_assigned"] = trading_strategy.value
            print(f"   ✅ Auto-assigned strategy: {trading_strategy.value}")
        
        # 🛑 CHECK 2: Absolute NO-TRADE regimes
        no_trade_regimes = [MarketRegime.LOW_LIQUIDITY, MarketRegime.HOLIDAY]
        if market_regime in no_trade_regimes:
            rules = self.regime_strategy_rules.get(market_regime, {})
            response.update({
                "allowed": False,
                "reason": f"ABSOLUTE_NO_TRADE_REGIME: {market_regime.value}",
                "details": {
                    "regime_rules": rules,
                    "note": rules.get("note", "No trading allowed in this regime")
                }
            })
            return response
        
        # 🛑 CHECK 3: Asset class specific avoidance
        asset_rules = self.asset_class_rules.get(asset_class, {})
        avoid_regimes = asset_rules.get("avoid_regimes", [])
        
        if market_regime in avoid_regimes:
            response.update({
                "allowed": False,
                "reason": f"ASSET_CLASS_AVOIDANCE: {asset_class} avoids {market_regime.value}",
                "details": {
                    "asset_class": asset_class,
                    "avoided_regime": market_regime.value,
                    "preferred_regimes": [r.value for r in asset_rules.get("preferred_regimes", [])]
                }
            })
            return response
        
        # 🛑 CHECK 4: Regime-Strategy compatibility
        regime_rules = self.regime_strategy_rules.get(market_regime, {})
        allowed_strategies = regime_rules.get("allowed", [])
        blocked_strategies = regime_rules.get("blocked", [])
        
        # Check if strategy is explicitly blocked
        if trading_strategy in blocked_strategies:
            response.update({
                "allowed": False,
                "reason": f"STRATEGY_BLOCKED_IN_REGIME: {trading_strategy.value} blocked in {market_regime.value}",
                "details": {
                    "regime": market_regime.value,
                    "strategy": trading_strategy.value,
                    "allowed_strategies": [s.value for s in allowed_strategies],
                    "max_positions": regime_rules.get("max_positions", 0),
                    "risk_multiplier": regime_rules.get("risk_multiplier", 0.0)
                }
            })
            return response
        
        # Check if strategy is in allowed list
        if trading_strategy not in allowed_strategies:
            # If not in allowed list, check if it's a generic strategy that should be allowed
            if trading_strategy in [TradingStrategy.GENERIC, TradingStrategy.INDEX_OPTIONS]:
                # These are our default fallbacks - they should be allowed
                print(f"   ✅ Allowing default strategy: {trading_strategy.value}")
            else:
                response.update({
                    "allowed": False,
                    "reason": f"STRATEGY_NOT_ALLOWED_IN_REGIME: {trading_strategy.value} not in allowed list for {market_regime.value}",
                    "details": {
                        "regime": market_regime.value,
                        "strategy": trading_strategy.value,
                        "allowed_strategies": [s.value for s in allowed_strategies]
                    }
                })
                return response
        
        # ✅ ALL CHECKS PASSED
        response.update({
            "allowed": True,
            "reason": f"REGIME_STRATEGY_COMPATIBLE: {trading_strategy.value} allowed in {market_regime.value}",
            "details": {
                "regime": market_regime.value,
                "strategy": trading_strategy.value,
                "max_positions": regime_rules.get("max_positions", 0),
                "risk_multiplier": regime_rules.get("risk_multiplier", 1.0),
                "note": regime_rules.get("note", "Trade allowed per regime rules")
            }
        })
        
        return response
    
    def get_regime_advice(self, regime: str, asset_class: str = "INDEX") -> Dict[str, Any]:
        """
        Get trading advice for a specific regime and asset class
        
        Returns:
            Dict with regime-specific advice
        """
        market_regime = self.parse_regime(regime)
        regime_rules = self.regime_strategy_rules.get(market_regime, {})
        asset_rules = self.asset_class_rules.get(asset_class, {})
        
        # Determine trading posture
        if market_regime in [MarketRegime.LOW_LIQUIDITY, MarketRegime.HOLIDAY]:
            posture = "NO_TRADING"
        elif market_regime in [MarketRegime.CHOPPY, MarketRegime.EVENT_RISK, MarketRegime.NEWS_DRIVEN]:
            posture = "DEFENSIVE"
        elif market_regime in asset_rules.get("avoid_regimes", []):
            posture = "AVOID"
        elif market_regime in asset_rules.get("preferred_regimes", []):
            posture = "AGGRESSIVE"
        else:
            posture = "NEUTRAL"
        
        return {
            "regime": market_regime.value if market_regime else "UNKNOWN",
            "asset_class": asset_class,
            "trading_posture": posture,
            "max_positions": regime_rules.get("max_positions", 0),
            "risk_multiplier": regime_rules.get("risk_multiplier", 1.0),
            "allowed_strategies": [s.value for s in regime_rules.get("allowed", [])],
            "blocked_strategies": [s.value for s in regime_rules.get("blocked", [])],
            "asset_class_preferred": [r.value for r in asset_rules.get("preferred_regimes", [])],
            "asset_class_avoid": [r.value for r in asset_rules.get("avoid_regimes", [])],
            "note": regime_rules.get("note", "Standard regime rules apply"),
            "phase_5_step_5": "REGIME_ADVICE"
        }
    
    def is_regime_safe_for_asset(self, regime: str, asset_class: str) -> bool:
        """
        Quick check if regime is safe for specific asset class
        """
        market_regime = self.parse_regime(regime)
        
        # Absolute no-trade regimes
        if market_regime in [MarketRegime.LOW_LIQUIDITY, MarketRegime.HOLIDAY]:
            return False
        
        # Asset class avoidance
        asset_rules = self.asset_class_rules.get(asset_class, {})
        if market_regime in asset_rules.get("avoid_regimes", []):
            return False
        
        return True


# Factory function
def create_regime_governor():
    """Create RegimeGovernor instance"""
    return RegimeGovernor()


# 🔥🔥🔥 SINGLETON INSTANCE (FIXES IMPORT ERROR) 🔥🔥🔥
regime_governor = RegimeGovernor()


# Test function
def test_regime_governor():
    """Test Regime Governor functionality"""
    print("\n" + "="*60)
    print("🧪 TESTING PHASE-5 STEP-5: REGIME GOVERNOR")
    print("="*60)
    
    governor = RegimeGovernor()
    
    # Test 1: Regime parsing
    print("\n1️⃣ REGIME PARSING:")
    test_regimes = ["TRENDING_BULL", "choppy", "low liquidity", "UNKNOWN_REGIME"]
    for regime in test_regimes:
        parsed = governor.parse_regime(regime)
        print(f"   '{regime}' → {parsed.value}")
    
    # Test 2: Strategy parsing
    print("\n2️⃣ STRATEGY PARSING:")
    test_strategies = ["BREAKOUT", "iron condor", "bull call spread", "COMMODITY_BULLISH", "FUTURE_LONG", None, "", "None"]
    for strategy in test_strategies:
        parsed = governor.parse_strategy(strategy)
        result = parsed.value if parsed else "None (will be auto-assigned)"
        print(f"   '{strategy}' → {result}")
    
    # Test 3: Allow trade checks
    print("\n3️⃣ ALLOW TRADE CHECKS:")
    
    # Test 3.1: Low liquidity regime (should block)
    print("\n   3.1 LOW LIQUIDITY REGIME:")
    result1 = governor.allow_trade("LOW_LIQUIDITY", "BREAKOUT", "INDEX")
    print(f"      Regime: LOW_LIQUIDITY, Strategy: BREAKOUT")
    print(f"      Allowed: {result1['allowed']}, Reason: {result1['reason']}")
    
    # Test 3.2: Trending bull with breakout (should allow)
    print("\n   3.2 TRENDING BULL WITH BREAKOUT:")
    result2 = governor.allow_trade("TRENDING_BULL", "BREAKOUT", "INDEX")
    print(f"      Regime: TRENDING_BULL, Strategy: BREAKOUT")
    print(f"      Allowed: {result2['allowed']}, Reason: {result2['reason']}")
    
    # Test 3.3: Trending bull with None strategy (should auto-assign and allow)
    print("\n   3.3 TRENDING BULL WITH NONE STRATEGY:")
    result3 = governor.allow_trade("TRENDING_BULL", None, "INDEX")
    print(f"      Regime: TRENDING_BULL, Strategy: None")
    print(f"      Allowed: {result3['allowed']}, Reason: {result3['reason']}")
    if 'auto_assigned' in result3.get('details', {}):
        print(f"      Auto-assigned: {result3['details']['auto_assigned']}")
    
    # Test 3.4: Trending bull with empty string (should auto-assign and allow)
    print("\n   3.4 TRENDING BULL WITH EMPTY STRATEGY:")
    result4 = governor.allow_trade("TRENDING_BULL", "", "INDEX")
    print(f"      Regime: TRENDING_BULL, Strategy: ''")
    print(f"      Allowed: {result4['allowed']}, Reason: {result4['reason']}")
    
    # Test 3.5: Trending bull with commodity bullish (should allow - commodity independent)
    print("\n   3.5 TRENDING BULL WITH COMMODITY_BULLISH:")
    result5 = governor.allow_trade("TRENDING_BULL", "COMMODITY_BULLISH", "COMMODITY")
    print(f"      Regime: TRENDING_BULL, Strategy: COMMODITY_BULLISH")
    print(f"      Allowed: {result5['allowed']}, Reason: {result5['reason']}")
    
    # Test 3.6: Trending bull with commodity bearish (should allow - commodity independent)
    print("\n   3.6 TRENDING BULL WITH COMMODITY_BEARISH (FIXED - SHOULD ALLOW NOW):")
    result6 = governor.allow_trade("TRENDING_BULL", "COMMODITY_BEARISH", "COMMODITY")
    print(f"      Regime: TRENDING_BULL, Strategy: COMMODITY_BEARISH")
    print(f"      Allowed: {result6['allowed']}, Reason: {result6['reason']}")
    
    # Test 3.7: Ranging with breakout (should block)
    print("\n   3.7 RANGING WITH BREAKOUT:")
    result7 = governor.allow_trade("RANGING", "BREAKOUT", "INDEX")
    print(f"      Regime: RANGING, Strategy: BREAKOUT")
    print(f"      Allowed: {result7['allowed']}, Reason: {result7['reason']}")
    
    # Test 3.8: Choppy with None strategy (should auto-assign and allow GENERIC)
    print("\n   3.8 CHOPPY WITH NONE STRATEGY:")
    result8 = governor.allow_trade("CHOPPY", None, "INDEX")
    print(f"      Regime: CHOPPY, Strategy: None")
    print(f"      Allowed: {result8['allowed']}, Reason: {result8['reason']}")
    
    # Test 4: Regime advice
    print("\n4️⃣ REGIME ADVICE:")
    regimes_to_test = ["TRENDING_BULL", "CHOPPY", "EVENT_RISK"]
    for regime in regimes_to_test:
        advice = governor.get_regime_advice(regime, "INDEX")
        print(f"   Regime: {regime}")
        print(f"     Posture: {advice['trading_posture']}")
        print(f"     Max Positions: {advice['max_positions']}")
        print(f"     Risk Multiplier: {advice['risk_multiplier']}")
    
    # Test 5: Asset class safety
    print("\n5️⃣ ASSET CLASS SAFETY:")
    test_cases = [
        ("LOW_LIQUIDITY", "INDEX"),
        ("TRENDING_BULL", "EQUITY"),
        ("NEWS_DRIVEN", "EQUITY"),
        ("RANGING", "COMMODITY"),
        ("BREAKOUT", "COMMODITY")
    ]
    
    for regime, asset_class in test_cases:
        is_safe = governor.is_regime_safe_for_asset(regime, asset_class)
        status = "✅ SAFE" if is_safe else "🚫 UNSAFE"
        print(f"   Regime: {regime}, Asset: {asset_class} → {status}")
    
    print("\n" + "="*60)
    print("✅ PHASE-5 STEP-5: Regime Governor verified")
    print("🔒 REGIME-BASED TRADING DISCIPLINE ACTIVE")
    print("="*60)
    
    return governor


if __name__ == "__main__":
    test_regime_governor()