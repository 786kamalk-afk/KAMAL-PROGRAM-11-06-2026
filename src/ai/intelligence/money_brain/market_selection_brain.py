"""
MARKET SELECTION BRAIN
Kis market mein trade karna hai - INDEX vs COMMODITY vs EQUITY
"""

from typing import Dict, Any, Optional, List
import numpy as np

class MarketSelectionBrain:
    """Selects the most profitable market segment based on multiple factors"""
    
    def __init__(self):
        self.market_weights = {
            "NIFTY": 0.3,
            "BANKNIFTY": 0.35,
            "CRUDEOIL": 0.25,
            "NATURALGAS": 0.2,
            "GOLD": 0.15,
            "SILVER": 0.15,
            "COPPER": 0.1,
            "STOCKS": 0.1
        }
    
    def decide(self, 
               time_regime: Dict[str, Any], 
               market_context: Dict[str, Any]) -> Optional[str]:
        """
        Decide which market to trade based on regime and context
        
        Args:
            time_regime: Output from TimeRegimeGovernor
            market_context: Market data with liquidity, volatility, etc.
            
        Returns:
            Market name if tradeable, else None
        """
        # If market is blocked by time regime, return None
        if market_context["market"] in time_regime.get("blocked_markets", []):
            return None
        
        # Check if market is active in this regime
        allowed_markets = time_regime.get("active_markets", time_regime.get("allowed_markets", []))
        if market_context["market"] not in allowed_markets:
            return None
        
        # Calculate market score based on multiple factors
        score = self._calculate_market_score(market_context)
        
        # Apply time regime confidence boost
        score *= time_regime.get("confidence_boost", 1.0)
        
        # Minimum threshold for trading
        if score < 0.6:
            return None
        
        return market_context["market"]
    
    def select_market(self, time_regime: Dict[str, Any], available_capital: float) -> Dict[str, Any]:
        """
        NEW METHOD: Select market for MasterMoneyOrchestrator
        Compatible with existing code
        
        Args:
            time_regime: From TimeRegimeGovernor.get_time_regime()
            available_capital: Available capital for trading
            
        Returns:
            Dict with market selection info
        """
        # Default markets to check
        markets_to_check = [
            {"market": "NIFTY", "liquidity": 0.9, "volatility": 0.7, "trend_strength": 0.6, "setup_quality": 0.7, "institutional_flow": 0.8},
            {"market": "BANKNIFTY", "liquidity": 0.8, "volatility": 0.9, "trend_strength": 0.7, "setup_quality": 0.6, "institutional_flow": 0.7},
            {"market": "CRUDEOIL", "liquidity": 0.7, "volatility": 0.8, "trend_strength": 0.5, "setup_quality": 0.8, "institutional_flow": 0.6},
            {"market": "GOLD", "liquidity": 0.6, "volatility": 0.5, "trend_strength": 0.4, "setup_quality": 0.7, "institutional_flow": 0.5}
        ]
        
        # Find best market
        best_market = None
        best_score = 0
        
        for market_ctx in markets_to_check:
            if self.decide(time_regime, market_ctx):
                score = self._calculate_market_score(market_ctx) * time_regime.get("confidence_boost", 1.0)
                if score > best_score:
                    best_score = score
                    best_market = market_ctx["market"]
        
        # Default to NIFTY if no market found
        if not best_market:
            best_market = "NIFTY"
            best_score = 0.7
        
        # Get market details
        market_details = {
            "NIFTY": {"lot_size": 50, "margin": 150000, "volatility": "HIGH", "correlation_group": "INDEX"},
            "BANKNIFTY": {"lot_size": 15, "margin": 200000, "volatility": "VERY_HIGH", "correlation_group": "INDEX"},
            "CRUDEOIL": {"lot_size": 100, "margin": 50000, "volatility": "EXTREME", "correlation_group": "COMMODITY"},
            "GOLD": {"lot_size": 1, "margin": 80000, "volatility": "MEDIUM", "correlation_group": "COMMODITY"}
        }
        
        details = market_details.get(best_market, market_details["NIFTY"])
        
        # Capital adjustment
        if available_capital < 100000:
            if best_market == "BANKNIFTY":
                best_market = "NIFTY"
                details = market_details["NIFTY"]
        
        return {
            "market": best_market,
            "reason": f"Selected by AI (Score: {best_score:.2f})",
            "lot_size": details["lot_size"],
            "margin": details["margin"],
            "volatility": details["volatility"],
            "recommended_capital": details["margin"] * 2,
            "segment": self._get_segment(best_market),
            "correlation_group": details.get("correlation_group", "INDEX")
        }
    
    def _calculate_market_score(self, context: Dict[str, Any]) -> float:
        """Calculate composite score for market attractiveness"""
        weights = {
            "liquidity": 0.25,
            "volatility": 0.30,
            "trend_strength": 0.20,
            "setup_quality": 0.15,
            "institutional_flow": 0.10
        }
        
        score = 0
        score += context.get("liquidity", 0) * weights["liquidity"]
        score += self._normalize_volatility(context.get("volatility", 0)) * weights["volatility"]
        score += context.get("trend_strength", 0) * weights["trend_strength"]
        score += context.get("setup_quality", 0) * weights["setup_quality"]
        score += context.get("institutional_flow", 0) * weights["institutional_flow"]
        
        # Apply market-specific weight
        market_weight = self.market_weights.get(context["market"], 0.1)
        score *= market_weight
        
        return min(1.0, max(0.0, score))
    
    def _normalize_volatility(self, volatility: float) -> float:
        """Normalize volatility to 0-1 scale"""
        if volatility < 0.5:
            return 0.3  # Too low for options
        elif volatility > 2.0:
            return 0.8  # High but tradable
        else:
            return (volatility - 0.5) / 1.5  # Normalize between 0.3-0.8
    
    def get_top_markets(self, 
                        time_regime: Dict[str, Any],
                        all_markets: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Get top N markets sorted by score"""
        scored_markets = []
        
        for market_ctx in all_markets:
            if self.decide(time_regime, market_ctx):
                score = self._calculate_market_score(market_ctx)
                scored_markets.append({
                    "market": market_ctx["market"],
                    "score": round(score, 3),
                    "reason": self._get_market_reason(market_ctx)
                })
        
        # Sort by score descending
        scored_markets.sort(key=lambda x: x["score"], reverse=True)
        return scored_markets[:3]  # Return top 3
    
    def _get_market_reason(self, context: Dict[str, Any]) -> str:
        """Generate reason for market selection"""
        reasons = []
        if context.get("liquidity", 0) > 0.8:
            reasons.append("High liquidity")
        if context.get("volatility", 0) > 1.0:
            reasons.append("Good volatility")
        if context.get("trend_strength", 0) > 0.7:
            reasons.append("Strong trend")
        
        return ", ".join(reasons) if reasons else "Neutral conditions"
    
    def _get_segment(self, market: str) -> str:
        """Get segment for market"""
        if market in ["NIFTY", "BANKNIFTY"]:
            return "INDEX"
        elif market in ["CRUDEOIL", "GOLD", "SILVER", "NATURALGAS", "COPPER"]:
            return "COMMODITY"
        elif market == "STOCKS":
            return "EQUITY"
        else:
            return "INDEX"


# Quick test
if __name__ == "__main__":
    brain = MarketSelectionBrain()
    
    # Test time regime
    time_regime = {
        "regime": "HIGH_PROBABILITY",
        "confidence_boost": 1.2,
        "allowed_markets": ["NIFTY", "BANKNIFTY", "CRUDEOIL", "GOLD"],
        "blocked_markets": [],
        "edge_threshold": 0.55
    }
    
    # Test select_market method
    result = brain.select_market(time_regime, 500000)
    print("🧠 MARKET SELECTION BRAIN TEST:")
    print(f"✅ Selected Market: {result['market']}")
    print(f"📊 Reason: {result['reason']}")
    print(f"💰 Lot Size: {result['lot_size']}")
    print(f"📈 Segment: {result['segment']}")
    print(f"🔗 Correlation Group: {result['correlation_group']}")