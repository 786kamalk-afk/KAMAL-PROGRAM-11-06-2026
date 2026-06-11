"""
STRATEGY PERFORMANCE TRACKER
📊 STRATEGY SCORECARD
ROLE: Track each strategy's performance
"""
from typing import Dict, Any, List
from collections import defaultdict
import statistics

class StrategyPerformanceTracker:
    """Scorecard for each strategy"""
    
    def __init__(self, memory_store):
        self.memory = memory_store
        self.strategy_stats = defaultdict(dict)
        self._load_stats()
    
    def _load_stats(self):
        """Load and calculate stats for all strategies"""
        trades = self.memory.get_all_trades()
        
        if not trades:
            return
        
        # Group by strategy
        strategy_groups = defaultdict(list)
        for trade in trades:
            strategy_groups[trade.strategy].append(trade)
        
        # Calculate stats for each strategy
        for strategy, trades_list in strategy_groups.items():
            self._calculate_strategy_stats(strategy, trades_list)
    
    def _calculate_strategy_stats(self, strategy: str, trades: List):
        """Calculate performance stats for a strategy"""
        if not trades:
            return
        
        # Basic counts
        total = len(trades)
        wins = len([t for t in trades if t.result == "WIN"])
        losses = len([t for t in trades if t.result == "LOSS"])
        scratches = len([t for t in trades if t.result == "SCRATCH"])
        
        # PnL stats
        pnl_values = [t.pnl_amount for t in trades]
        pnl_percent_values = [t.pnl_percent for t in trades]
        
        # Win streaks
        win_streak = self._calculate_win_streak(trades)
        loss_streak = self._calculate_loss_streak(trades)
        
        # Store stats
        self.strategy_stats[strategy] = {
            "total_trades": total,
            "wins": wins,
            "losses": losses,
            "scratches": scratches,
            "win_rate": round((wins / total * 100), 2) if total > 0 else 0,
            "avg_pnl": round(sum(pnl_values) / total, 2) if total > 0 else 0,
            "avg_pnl_percent": round(sum(pnl_percent_values) / total, 2) if total > 0 else 0,
            "best_trade": round(max(pnl_values), 2) if pnl_values else 0,
            "worst_trade": round(min(pnl_values), 2) if pnl_values else 0,
            "total_pnl": round(sum(pnl_values), 2),
            "max_win_streak": win_streak,
            "max_loss_streak": loss_streak,
            "profit_factor": self._calculate_profit_factor(trades),
            "sharpe_ratio": self._calculate_sharpe_ratio(pnl_values),
            "consistency_score": self._calculate_consistency(pnl_values)
        }
    
    def _calculate_win_streak(self, trades: List) -> int:
        """Calculate maximum consecutive wins"""
        max_streak = 0
        current_streak = 0
        
        for trade in trades:
            if trade.result == "WIN":
                current_streak += 1
                max_streak = max(max_streak, current_streak)
            else:
                current_streak = 0
        
        return max_streak
    
    def _calculate_loss_streak(self, trades: List) -> int:
        """Calculate maximum consecutive losses"""
        max_streak = 0
        current_streak = 0
        
        for trade in trades:
            if trade.result == "LOSS":
                current_streak += 1
                max_streak = max(max_streak, current_streak)
            else:
                current_streak = 0
        
        return max_streak
    
    def _calculate_profit_factor(self, trades: List) -> float:
        """Calculate profit factor (gross profit / gross loss)"""
        gross_profit = sum(t.pnl_amount for t in trades if t.pnl_amount > 0)
        gross_loss = abs(sum(t.pnl_amount for t in trades if t.pnl_amount < 0))
        
        if gross_loss == 0:
            return float('inf') if gross_profit > 0 else 0
        
        return round(gross_profit / gross_loss, 2)
    
    def _calculate_sharpe_ratio(self, returns: List[float]) -> float:
        """Calculate Sharpe ratio (risk-adjusted return)"""
        if len(returns) < 2:
            return 0
        
        try:
            mean_return = statistics.mean(returns)
            std_return = statistics.stdev(returns)
            
            if std_return == 0:
                return 0
            
            # Annualized Sharpe (assuming daily returns)
            sharpe = (mean_return / std_return) * (252 ** 0.5)
            return round(sharpe, 2)
        except:
            return 0
    
    def _calculate_consistency(self, returns: List[float]) -> float:
        """Calculate consistency score (0-100)"""
        if len(returns) < 3:
            return 50
        
        positive = sum(1 for r in returns if r > 0)
        consistency = (positive / len(returns)) * 100
        
        return round(consistency, 1)
    
    def update_strategy(self, trade):
        """Update stats with new trade"""
        if trade.strategy not in self.strategy_stats:
            self.strategy_stats[trade.strategy] = self._init_empty_stats()
        
        stats = self.strategy_stats[trade.strategy]
        stats["total_trades"] += 1
        
        if trade.result == "WIN":
            stats["wins"] += 1
        elif trade.result == "LOSS":
            stats["losses"] += 1
        else:
            stats["scratches"] += 1
        
        # Update PnL stats
        stats["total_pnl"] += trade.pnl_amount
        stats["avg_pnl"] = stats["total_pnl"] / stats["total_trades"]
        stats["avg_pnl_percent"] = ((stats["avg_pnl_percent"] * (stats["total_trades"] - 1)) + trade.pnl_percent) / stats["total_trades"]
        
        # Update win/loss streaks
        if trade.result == "WIN":
            stats["max_win_streak"] = max(stats.get("max_win_streak", 0), self._get_current_win_streak(trade.strategy))
        elif trade.result == "LOSS":
            stats["max_loss_streak"] = max(stats.get("max_loss_streak", 0), self._get_current_loss_streak(trade.strategy))
        
        stats["win_rate"] = round((stats["wins"] / stats["total_trades"] * 100), 2)
    
    def _init_empty_stats(self) -> Dict[str, Any]:
        """Initialize empty stats for new strategy"""
        return {
            "total_trades": 0,
            "wins": 0,
            "losses": 0,
            "scratches": 0,
            "win_rate": 0,
            "avg_pnl": 0,
            "avg_pnl_percent": 0,
            "best_trade": 0,
            "worst_trade": 0,
            "total_pnl": 0,
            "max_win_streak": 0,
            "max_loss_streak": 0,
            "profit_factor": 0,
            "sharpe_ratio": 0,
            "consistency_score": 50
        }
    
    def _get_current_win_streak(self, strategy: str) -> int:
        """Get current win streak for strategy"""
        # This would need trade sequence data
        return 0
    
    def _get_current_loss_streak(self, strategy: str) -> int:
        """Get current loss streak for strategy"""
        # This would need trade sequence data
        return 0
    
    def get_best_strategies(self, count: int = 3) -> List[Dict[str, Any]]:
        """Get top performing strategies"""
        if not self.strategy_stats:
            return []
        
        # Sort by win rate and profit factor
        sorted_strategies = sorted(
            self.strategy_stats.items(),
            key=lambda x: (x[1]["win_rate"], x[1]["profit_factor"]),
            reverse=True
        )
        
        top_strategies = []
        for strategy, stats in sorted_strategies[:count]:
            if stats["total_trades"] >= 3:  # Minimum sample size
                top_strategies.append({
                    "strategy": strategy,
                    **stats
                })
        
        return top_strategies
    
    def get_worst_strategies(self, count: int = 2) -> List[Dict[str, Any]]:
        """Get worst performing strategies"""
        if not self.strategy_stats:
            return []
        
        # Sort by win rate ascending
        sorted_strategies = sorted(
            self.strategy_stats.items(),
            key=lambda x: x[1]["win_rate"]
        )
        
        worst_strategies = []
        for strategy, stats in sorted_strategies[:count]:
            if stats["total_trades"] >= 3 and stats["win_rate"] < 40:
                worst_strategies.append({
                    "strategy": strategy,
                    **stats
                })
        
        return worst_strategies
    
    def get_strategy_recommendation(self) -> Dict[str, Any]:
        """Get AI recommendation based on strategy performance"""
        best = self.get_best_strategies(2)
        worst = self.get_worst_strategies(2)
        
        recommendation = {
            "preferred_strategies": [],
            "avoid_strategies": [],
            "confidence_level": "MEDIUM"
        }
        
        if best:
            for strat in best:
                if strat["win_rate"] > 60:
                    recommendation["preferred_strategies"].append({
                        "strategy": strat["strategy"],
                        "win_rate": strat["win_rate"],
                        "reason": "High win rate"
                    })
        
        if worst:
            for strat in worst:
                if strat["win_rate"] < 40:
                    recommendation["avoid_strategies"].append({
                        "strategy": strat["strategy"],
                        "win_rate": strat["win_rate"],
                        "reason": "Low win rate"
                    })
        
        if len(recommendation["preferred_strategies"]) >= 2:
            recommendation["confidence_level"] = "HIGH"
        
        return recommendation