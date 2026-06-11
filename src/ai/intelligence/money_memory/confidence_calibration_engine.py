"""
CONFIDENCE CALIBRATION ENGINE
🎯 AI APNI CONFIDENCE KO ADJUST KAREGA
ROLE: Prevent overconfidence, adjust risk based on performance
"""
from typing import Dict, Any, List
from collections import deque
import numpy as np

class ConfidenceCalibrationEngine:
    """AI adjusts its own confidence based on performance"""
    
    def __init__(self, memory_store):
        self.memory = memory_store
        self.recent_trades = deque(maxlen=10)  # Last 10 trades
        self.confidence_level = 0.7  # Base confidence (0-1)
        self.risk_multiplier = 1.0   # Position size multiplier
        self._load_recent_performance()
    
    def _load_recent_performance(self):
        """Load recent trade performance"""
        trades = self.memory.get_all_trades()
        
        if not trades:
            return
        
        # Get last 10 trades (or all if less)
        recent = trades[-10:] if len(trades) >= 10 else trades
        
        for trade in recent:
            self.recent_trades.append({
                "result": trade.result,
                "pnl_percent": trade.pnl_percent,
                "edge_score": trade.edge_score
            })
        
        self._recalibrate_confidence()
    
    def _recalibrate_confidence(self):
        """Recalibrate confidence based on recent performance"""
        if len(self.recent_trades) < 3:
            return
        
        # Calculate metrics
        results = [t["result"] for t in self.recent_trades]
        pnls = [t["pnl_percent"] for t in self.recent_trades]
        
        win_count = results.count("WIN")
        loss_count = results.count("LOSS")
        total_trades = len(results)
        
        win_rate = win_count / total_trades if total_trades > 0 else 0.5
        avg_pnl = np.mean(pnls) if pnls else 0
        
        # Confidence adjustment rules
        adjustment = 0
        
        # Rule 1: Win streak boost
        if self._is_win_streak(results, 3):
            adjustment += 0.1
        elif self._is_loss_streak(results, 3):
            adjustment -= 0.15
        
        # Rule 2: Win rate based
        if win_rate > 0.7:
            adjustment += 0.1
        elif win_rate < 0.3:
            adjustment -= 0.2
        
        # Rule 3: PnL consistency
        pnl_std = np.std(pnls) if len(pnls) > 1 else 0
        if pnl_std < 2.0:  # Consistent PnL
            adjustment += 0.05
        elif pnl_std > 5.0:  # Erratic PnL
            adjustment -= 0.1
        
        # Rule 4: Recent trend
        if len(results) >= 5:
            recent_wins = results[-3:].count("WIN")
            if recent_wins >= 2:
                adjustment += 0.05
            elif recent_wins == 0:
                adjustment -= 0.1
        
        # Apply adjustment with bounds
        new_confidence = self.confidence_level + adjustment
        self.confidence_level = max(0.3, min(0.9, new_confidence))
        
        # Calculate risk multiplier
        self._calculate_risk_multiplier()
    
    def _is_win_streak(self, results: List[str], length: int) -> bool:
        """Check for winning streak"""
        if len(results) < length:
            return False
        
        recent = results[-length:]
        return all(r == "WIN" for r in recent)
    
    def _is_loss_streak(self, results: List[str], length: int) -> bool:
        """Check for losing streak"""
        if len(results) < length:
            return False
        
        recent = results[-length:]
        return all(r == "LOSS" for r in recent)
    
    def _calculate_risk_multiplier(self):
        """Calculate position size multiplier based on confidence"""
        # Base rules for risk adjustment
        if self.confidence_level > 0.8:
            self.risk_multiplier = 1.2  # Increase size when highly confident
        elif self.confidence_level > 0.6:
            self.risk_multiplier = 1.0  # Normal size
        elif self.confidence_level > 0.4:
            self.risk_multiplier = 0.7  # Reduce size
        else:
            self.risk_multiplier = 0.5  # Significant reduction
    
    def update_with_trade(self, trade_result: Dict[str, Any]):
        """Update calibration with new trade result"""
        self.recent_trades.append({
            "result": trade_result.get("result", "UNKNOWN"),
            "pnl_percent": trade_result.get("pnl_percent", 0),
            "edge_score": trade_result.get("edge_score", 0.5)
        })
        
        self._recalibrate_confidence()
    
    def get_trade_recommendation(self, proposed_edge: float, strategy: str = None) -> Dict[str, Any]:
        """Get confidence-based trade recommendation"""
        
        # Base edge requirement
        required_edge = 0.55  # Minimum edge threshold
        
        # Adjust based on confidence
        if self.confidence_level < 0.4:
            required_edge = 0.65  # Higher edge required when low confidence
        elif self.confidence_level > 0.8:
            required_edge = 0.5   # Can accept slightly lower edge when high confidence
        
        # Strategy-specific adjustments
        strategy_risk = {
            "IRON_CONDOR": 0.9,
            "CREDIT_SPREAD": 0.9,
            "STRADDLE": 1.2,
            "STRANGLE": 1.1,
            "CALL_BUY": 1.3,
            "PUT_BUY": 1.3
        }
        
        strategy_multiplier = strategy_risk.get(strategy, 1.0)
        adjusted_required_edge = required_edge * strategy_multiplier
        
        # Decision
        should_trade = proposed_edge >= adjusted_required_edge
        
        recommendation = {
            "should_trade": should_trade,
            "proposed_edge": proposed_edge,
            "required_edge": round(adjusted_required_edge, 3),
            "confidence_level": round(self.confidence_level, 2),
            "risk_multiplier": round(self.risk_multiplier, 2),
            "position_size_adjustment": self._get_position_adjustment(),
            "reason": self._get_reason(should_trade, proposed_edge, adjusted_required_edge)
        }
        
        return recommendation
    
    def _get_position_adjustment(self) -> Dict[str, float]:
        """Get position size adjustment details"""
        return {
            "multiplier": self.risk_multiplier,
            "max_lots": int(3 * self.risk_multiplier),  # Max 3 lots normally
            "suggested_lots": int(2 * self.risk_multiplier) if self.risk_multiplier >= 1 else 1,
            "reason": "High confidence" if self.confidence_level > 0.7 else "Low confidence - reduce size"
        }
    
    def _get_reason(self, should_trade: bool, proposed_edge: float, required_edge: float) -> str:
        """Generate reason for recommendation"""
        if not should_trade:
            return f"Edge {proposed_edge:.2f} < required {required_edge:.2f} (confidence: {self.confidence_level:.1f})"
        
        confidence_text = "HIGH" if self.confidence_level > 0.7 else "MEDIUM" if self.confidence_level > 0.5 else "LOW"
        
        return f"Edge {proposed_edge:.2f} ≥ required {required_edge:.2f} | Confidence: {confidence_text} | Risk multiplier: {self.risk_multiplier:.1f}x"
    
    def get_calibration_report(self) -> Dict[str, Any]:
        """Get detailed calibration report"""
        if not self.recent_trades:
            return {"status": "NO_DATA"}
        
        results = [t["result"] for t in self.recent_trades]
        pnls = [t["pnl_percent"] for t in self.recent_trades]
        
        win_rate = results.count("WIN") / len(results) if results else 0
        avg_pnl = np.mean(pnls) if pnls else 0
        pnl_std = np.std(pnls) if len(pnls) > 1 else 0
        
        current_streak = self._get_current_streak(results)
        
        return {
            "recent_performance": {
                "total_trades": len(self.recent_trades),
                "wins": results.count("WIN"),
                "losses": results.count("LOSS"),
                "win_rate": round(win_rate * 100, 1),
                "avg_pnl_percent": round(avg_pnl, 2),
                "pnl_volatility": round(pnl_std, 2),
                "current_streak": current_streak
            },
            "calibration_state": {
                "confidence_level": round(self.confidence_level, 2),
                "risk_multiplier": round(self.risk_multiplier, 2),
                "edge_threshold": round(0.55 * (1.1 if self.confidence_level < 0.4 else 0.9 if self.confidence_level > 0.8 else 1.0), 3),
                "status": self._get_calibration_status()
            },
            "recommendations": self._get_calibration_recommendations()
        }
    
    def _get_current_streak(self, results: List[str]) -> Dict[str, Any]:
        """Get current win/loss streak"""
        if not results:
            return {"type": "NONE", "length": 0}
        
        last_result = results[-1]
        streak_length = 1
        
        for i in range(len(results) - 2, -1, -1):
            if results[i] == last_result:
                streak_length += 1
            else:
                break
        
        return {
            "type": last_result,
            "length": streak_length,
            "is_win_streak": last_result == "WIN"
        }
    
    def _get_calibration_status(self) -> str:
        """Get calibration status"""
        if self.confidence_level > 0.75:
            return "AGGRESSIVE"
        elif self.confidence_level > 0.55:
            return "OPTIMAL"
        elif self.confidence_level > 0.35:
            return "DEFENSIVE"
        else:
            return "SAFETY_MODE"
    
    def _get_calibration_recommendations(self) -> List[str]:
        """Get calibration recommendations"""
        recommendations = []
        
        if self.confidence_level < 0.4:
            recommendations.extend([
                "Reduce position size to 50%",
                "Require higher edge (65%+)",
                "Stick to proven strategies",
                "Avoid high-risk trades"
            ])
        elif self.confidence_level > 0.8:
            recommendations.extend([
                "Maintain discipline despite wins",
                "Don't increase size beyond 20%",
                "Stay within risk limits",
                "Watch for overconfidence"
            ])
        else:
            recommendations.extend([
                "Continue current approach",
                "Focus on high-probability setups",
                "Maintain risk management",
                "Keep journal updated"
            ])
        
        return recommendations