"""
Performance Tracker – Tracks PnL, winrate, drawdown, profit factor
FIXED: Proper stats initialization with all keys
FIXED: Safe update method with dict protection
FIXED: All returns have consistent structure
FIXED: Winrate calculation uses only CLOSED trades (not OPEN)
FIXED: total_trades only increments on CLOSED trades (accurate counting)
🔥 FIX #1: AI Accuracy Tracker - Real win rate display after every trade
🔥 NEW: Equity curve tracking for drawdown analysis
"""

from typing import Dict, Any, List, Optional
from datetime import datetime


class PerformanceTracker:
    """Track trading performance metrics"""
    
    def __init__(self, starting_capital: float = 100000):
        self.starting_capital = starting_capital
        self.current_capital = starting_capital
        self.peak_capital = starting_capital
        
        # 🔥 NEW: Equity curve tracking
        self.equity_curve = [starting_capital]  # List of capital values over time
        self.equity_timestamps = [datetime.now().isoformat()]
        
        # 🔥 NEW: Drawdown tracking for BOSS
        self.drawdown_history = []
        self.max_drawdown_recorded = 0.0
        
        # 🔥 FIX #1: Proper stats initialization with ALL keys
        self.stats = {
            "total_trades": 0,
            "closed_trades": 0,
            "open_trades": 0,
            "wins": 0,
            "losses": 0,
            "win_rate": 0.0,
            "total_pnl": 0.0,
            "avg_pnl": 0.0,
            "max_drawdown": 0.0,
            "avg_win": 0.0,
            "avg_loss": 0.0,
            "profit_factor": 0.0,
            "roi_percent": 0.0,
            "current_capital": starting_capital,
            "starting_capital": starting_capital,
            "peak_capital": starting_capital,
            "drawdown_percent": 0.0
        }
        
        # Backward compatibility
        self.total_trades = 0
        self.total_pnl = 0.0
        self.wins = 0
        self.losses = 0
        self.win_rate = 0.0
        self.trades = []
        self.closed_trades = []
        self.drawdown = 0.0
        self.max_drawdown = 0.0
        
        print(f"✅ PerformanceTracker initialized with capital ₹{starting_capital:,.2f}")
        print(f"📊 Equity curve tracking enabled")
    
    def _update_equity_curve(self):
        """Update equity curve with current capital"""
        self.equity_curve.append(self.current_capital)
        self.equity_timestamps.append(datetime.now().isoformat())
        
        # Keep only last 1000 points for performance
        if len(self.equity_curve) > 1000:
            self.equity_curve = self.equity_curve[-1000:]
            self.equity_timestamps = self.equity_timestamps[-1000:]
    
    def _calculate_drawdown_from_curve(self) -> float:
        """
        Calculate maximum drawdown from equity curve
        Returns: max drawdown percentage
        """
        if len(self.equity_curve) < 2:
            return 0.0
        
        peak = self.equity_curve[0]
        max_dd = 0.0
        
        for value in self.equity_curve:
            if value > peak:
                peak = value
            drawdown = (peak - value) / peak * 100 if peak > 0 else 0
            if drawdown > max_dd:
                max_dd = drawdown
        
        return max_dd
    
    def get_equity_curve(self) -> List[float]:
        """Get equity curve for analysis"""
        return self.equity_curve.copy()
    
    def get_equity_timestamps(self) -> List[str]:
        """Get equity timestamps"""
        return self.equity_timestamps.copy()
    
    def get_drawdown_stats(self) -> Dict[str, Any]:
        """Get detailed drawdown statistics for BOSS"""
        current_dd = (self.peak_capital - self.current_capital) / self.peak_capital * 100 if self.peak_capital > 0 else 0
        max_dd_from_curve = self._calculate_drawdown_from_curve()
        
        return {
            "current_drawdown_percent": round(current_dd, 2),
            "max_drawdown_percent": round(self.max_drawdown_recorded, 2),
            "max_drawdown_from_curve": round(max_dd_from_curve, 2),
            "peak_capital": round(self.peak_capital, 2),
            "current_capital": round(self.current_capital, 2),
            "drawdown_amount": round(self.peak_capital - self.current_capital, 2),
            "equity_points": len(self.equity_curve)
        }
    
    def update(self, trade: Optional[Dict[str, Any]] = None, pnl_value: float = 0.0) -> Dict[str, Any]:
        """
        Update metrics with new trade
        🔥 SAFE: Handles both dict and direct pnl
        🔥 SAFE: Always returns stats with all keys
        🔥 ACCURATE: total_trades only increments on CLOSED trades
        🔥 AI TRACKING: Real win rate display after every trade
        🔥 NEW: Updates equity curve and drawdown
        """
        # Handle different calling patterns
        if trade is not None:
            if pnl_value == 0.0:
                pnl = trade.get("pnl", 0.0)
            else:
                pnl = pnl_value
        else:
            pnl = pnl_value
        
        # 🔥 CRITICAL SAFETY: Ensure pnl is float, not dict
        if isinstance(pnl, dict):
            pnl = pnl.get("pnl", pnl.get("realized", pnl.get("total", 0.0)))
        
        try:
            pnl = float(pnl)
        except (TypeError, ValueError):
            print(f"⚠️ Invalid PnL value: {pnl}, defaulting to 0")
            pnl = 0.0
        
        # Get trade status (default to "CLOSED" for backward compatibility)
        trade_status = trade.get("status", "CLOSED") if trade else "CLOSED"
        
        # 🔥 FIX: Only update trade counts for CLOSED trades
        if trade_status == "CLOSED":
            self.total_trades += 1
            self.stats["total_trades"] += 1
            self.stats["closed_trades"] += 1
            
            if pnl > 0:
                self.wins += 1
                self.stats["wins"] += 1
            elif pnl < 0:
                self.losses += 1
                self.stats["losses"] += 1
            
            if trade is not None:
                self.closed_trades.append(trade)
            
            if self.total_trades > 0:
                self.win_rate = self.wins / self.total_trades
                self.stats["win_rate"] = self.win_rate
        else:
            self.stats["open_trades"] += 1
        
        # Update total PnL
        self.total_pnl += pnl
        self.stats["total_pnl"] += pnl
        
        # Update capital
        self.current_capital += pnl
        self.stats["current_capital"] = self.current_capital
        
        # 🔥 NEW: Update equity curve
        self._update_equity_curve()
        
        # Update peak and drawdown
        if self.current_capital > self.peak_capital:
            self.peak_capital = self.current_capital
            self.stats["peak_capital"] = self.peak_capital
            self.stats["drawdown_percent"] = 0.0
        else:
            drawdown = (self.peak_capital - self.current_capital) / self.peak_capital * 100
            self.stats["drawdown_percent"] = drawdown
            self.drawdown = drawdown
            if drawdown > self.max_drawdown:
                self.max_drawdown = drawdown
                self.max_drawdown_recorded = drawdown
                self.stats["max_drawdown"] = drawdown
        
        # Calculate derived stats (based on closed trades)
        closed_total = self.stats["closed_trades"]
        if closed_total > 0:
            self.stats["win_rate"] = self.stats["wins"] / closed_total
            self.win_rate = self.stats["win_rate"]
            self.stats["avg_pnl"] = self.stats["total_pnl"] / self.stats["total_trades"] if self.stats["total_trades"] > 0 else 0
            
            if self.stats["wins"] > 0:
                self.stats["avg_win"] = self.stats["total_pnl"] / self.stats["wins"] if self.stats["total_pnl"] > 0 else 0
            if self.stats["losses"] > 0:
                self.stats["avg_loss"] = abs(self.stats["total_pnl"]) / self.stats["losses"] if self.stats["total_pnl"] < 0 else 0
            
            if self.stats["losses"] > 0 and self.stats["avg_loss"] > 0:
                total_profit = self.stats["wins"] * self.stats["avg_win"] if self.stats["avg_win"] > 0 else 0
                total_loss = self.stats["losses"] * self.stats["avg_loss"] if self.stats["avg_loss"] > 0 else 1
                self.stats["profit_factor"] = total_profit / total_loss if total_loss > 0 else 0
        
        self.stats["roi_percent"] = ((self.current_capital - self.starting_capital) / self.starting_capital) * 100 if self.starting_capital > 0 else 0
        
        # Backward compatibility
        self.max_drawdown = self.stats["max_drawdown"]
        
        if trade is not None:
            self.trades.append(trade)
        
        # 🔥 AI TRACKING: Display real accuracy after every trade
        print(f"\n📊 PERFORMANCE UPDATE")
        print(f"   Trades: {self.total_trades}")
        print(f"   Wins: {self.wins}")
        print(f"   Losses: {self.losses}")
        print(f"   Win Rate: {self.win_rate:.2%}")
        print(f"   Capital: ₹{self.current_capital:,.2f}")
        print(f"   Total P&L: ₹{self.total_pnl:+,.2f}")
        print(f"   Max Drawdown: {self.max_drawdown:.2f}%")
        print(f"   Equity Points: {len(self.equity_curve)}")
        
        return self.get_stats()
    
    def get_stats(self) -> Dict[str, Any]:
        """Get current performance statistics"""
        return {
            "total_trades": self.stats["total_trades"],
            "closed_trades": self.stats["closed_trades"],
            "open_trades": self.stats["open_trades"],
            "wins": self.stats["wins"],
            "losses": self.stats["losses"],
            "win_rate": round(self.stats["win_rate"] * 100, 2) if self.stats["closed_trades"] > 0 else 0.0,
            "total_pnl": round(self.stats["total_pnl"], 2),
            "avg_pnl": round(self.stats["avg_pnl"], 2),
            "current_capital": round(self.current_capital, 2),
            "starting_capital": round(self.starting_capital, 2),
            "roi_percent": round(self.stats["roi_percent"], 2),
            "max_drawdown_percent": round(self.stats["max_drawdown"], 2),
            "avg_win": round(self.stats["avg_win"], 2),
            "avg_loss": round(self.stats["avg_loss"], 2),
            "profit_factor": round(self.stats["profit_factor"], 2),
            "drawdown_percent": round(self.drawdown, 2),
            "peak_capital": round(self.stats["peak_capital"], 2),
            "equity_points": len(self.equity_curve)
        }
    
    def get_equity_summary(self) -> Dict[str, Any]:
        """Get equity curve summary for reporting"""
        if not self.equity_curve:
            return {"points": 0, "start": 0, "end": 0, "max": 0, "min": 0}
        
        return {
            "points": len(self.equity_curve),
            "start": round(self.equity_curve[0], 2),
            "end": round(self.equity_curve[-1], 2),
            "max": round(max(self.equity_curve), 2),
            "min": round(min(self.equity_curve), 2),
            "current": round(self.current_capital, 2),
            "peak": round(self.peak_capital, 2),
            "drawdown_percent": round((self.peak_capital - self.current_capital) / self.peak_capital * 100 if self.peak_capital > 0 else 0, 2),
            "max_drawdown_percent": round(self.max_drawdown_recorded, 2)
        }
    
    def get_drawdown_stats(self) -> Dict[str, Any]:
        """Get detailed drawdown statistics"""
        current_dd = (self.peak_capital - self.current_capital) / self.peak_capital * 100 if self.peak_capital > 0 else 0
        max_dd_from_curve = self._calculate_drawdown_from_curve()
        
        return {
            "current_drawdown_percent": round(current_dd, 2),
            "max_drawdown_percent": round(self.max_drawdown_recorded, 2),
            "max_drawdown_from_curve": round(max_dd_from_curve, 2),
            "peak_capital": round(self.peak_capital, 2),
            "current_capital": round(self.current_capital, 2),
            "drawdown_amount": round(self.peak_capital - self.current_capital, 2),
            "equity_points": len(self.equity_curve)
        }
    
    def is_ready_for_live(self) -> Dict[str, Any]:
        """Check if system meets reliability requirements"""
        try:
            from src.config.trading_config import (
                MIN_TRADES_REQUIRED, MIN_WINRATE,
                MAX_DRAWDOWN_PERCENT, MIN_PROFIT_FACTOR
            )
        except ImportError:
            MIN_TRADES_REQUIRED = 50
            MIN_WINRATE = 52
            MAX_DRAWDOWN_PERCENT = 10
            MIN_PROFIT_FACTOR = 1.3
        
        stats = self.get_stats()
        
        checks = {
            "trades_met": stats["closed_trades"] >= MIN_TRADES_REQUIRED,
            "winrate_met": stats["win_rate"] >= MIN_WINRATE,
            "drawdown_met": stats["max_drawdown_percent"] <= MAX_DRAWDOWN_PERCENT,
            "profit_factor_met": stats.get("profit_factor", 0) >= MIN_PROFIT_FACTOR
        }
        
        ready = all(checks.values())
        
        return {
            "ready": ready,
            "checks": checks,
            "stats": stats,
            "requirements": {
                "min_trades": MIN_TRADES_REQUIRED,
                "min_winrate": MIN_WINRATE,
                "max_drawdown": MAX_DRAWDOWN_PERCENT,
                "min_profit_factor": MIN_PROFIT_FACTOR
            }
        }
    
    def reset(self):
        """Reset tracker (for testing)"""
        self.current_capital = self.starting_capital
        self.peak_capital = self.starting_capital
        self.total_trades = 0
        self.total_pnl = 0.0
        self.wins = 0
        self.losses = 0
        self.win_rate = 0.0
        self.trades = []
        self.closed_trades = []
        self.drawdown = 0.0
        self.max_drawdown = 0.0
        self.max_drawdown_recorded = 0.0
        
        # 🔥 Reset equity curve
        self.equity_curve = [self.starting_capital]
        self.equity_timestamps = [datetime.now().isoformat()]
        
        self.stats = {
            "total_trades": 0,
            "closed_trades": 0,
            "open_trades": 0,
            "wins": 0,
            "losses": 0,
            "win_rate": 0.0,
            "total_pnl": 0.0,
            "avg_pnl": 0.0,
            "max_drawdown": 0.0,
            "avg_win": 0.0,
            "avg_loss": 0.0,
            "profit_factor": 0.0,
            "roi_percent": 0.0,
            "current_capital": self.starting_capital,
            "starting_capital": self.starting_capital,
            "peak_capital": self.starting_capital,
            "drawdown_percent": 0.0
        }
        
        print("🔄 Performance tracker reset")
        print("📊 Equity curve reset")


# ============================================================================
# GLOBAL INSTANCE
# ============================================================================

performance_tracker = PerformanceTracker()