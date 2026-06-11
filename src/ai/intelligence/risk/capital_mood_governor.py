"""
CAPITAL MOOD GOVERNOR 🧠
Controls overall emotional bias of the Money Memory Brain system.

Mood is derived from recent performance, volatility regime, and trade success rate.
Used by the Pre-Market Thinker (3️⃣ Wiring) to decide aggression level and exposure.

UPDATED: Now integrates with scan_loop for real-time mood tracking
"""

from datetime import datetime, timedelta
import random
import logging
from typing import Dict, List, Optional

logger = logging.getLogger(__name__)


class CapitalMoodGovernor:
    """
    🧠 CAPITAL MOOD GOVERNOR v2.0
    
    Tracks system emotional state based on:
    - Recent PnL streaks
    - Win rate
    - Drawdown
    - Time of day
    - Market regime
    
    Used by: Pre-Market Thinker, Aggression Governor, Risk Sizing
    """
    
    def __init__(self, lookback_periods: int = 10):
        # Default states
        self.current_mood = "NORMAL"
        self.last_update = datetime.now()
        self.success_streak = 0
        self.failure_streak = 0
        self.pnl_history: List[float] = []
        self.trade_history: List[Dict] = []
        self.lookback_periods = lookback_periods
        
        # Performance metrics
        self.win_rate = 0.0
        self.current_drawdown = 0.0
        self.peak_capital = 100000.0  # Starting capital
        
        logger.info("🧠 CapitalMoodGovernor initialized")

    def update_mood(self, pnl: float, capital: Optional[float] = None, 
                   trade_data: Optional[Dict] = None):
        """
        Update internal mood based on recent PnL, streaks, and capital.
        
        Args:
            pnl: Profit/Loss for the trade
            capital: Current capital (optional)
            trade_data: Additional trade metadata (optional)
        """
        # Record PnL
        self.pnl_history.append(pnl)
        
        # Keep only recent history
        if len(self.pnl_history) > self.lookback_periods:
            self.pnl_history.pop(0)
        
        # Update streaks
        if pnl > 0:
            self.success_streak += 1
            self.failure_streak = 0
        else:
            self.failure_streak += 1
            self.success_streak = 0
        
        # Update capital tracking
        if capital is not None:
            if capital > self.peak_capital:
                self.peak_capital = capital
            self.current_drawdown = (self.peak_capital - capital) / self.peak_capital
        
        # Record trade if provided
        if trade_data:
            trade_data['pnl'] = pnl
            trade_data['timestamp'] = datetime.now()
            self.trade_history.append(trade_data)
            
            # Keep trade history manageable
            if len(self.trade_history) > 50:
                self.trade_history = self.trade_history[-50:]
        
        # Calculate win rate from recent trades
        if self.trade_history:
            recent_trades = self.trade_history[-20:]  # Last 20 trades
            wins = sum(1 for t in recent_trades if t.get('pnl', 0) > 0)
            self.win_rate = (wins / len(recent_trades)) * 100 if recent_trades else 0
        
        # Determine mood based on multiple factors
        self._evaluate_mood()
        
        self.last_update = datetime.now()
        logger.debug(f"Mood updated: {self.current_mood} | Streak: {self.success_streak}/{self.failure_streak}")

    def _evaluate_mood(self):
        """
        Internal mood evaluation logic.
        Combines streaks, win rate, and drawdown.
        """
        # 🛑 HARD STOP: Severe drawdown
        if self.current_drawdown >= 0.10:  # 10% drawdown
            self.current_mood = "PANIC"
            return
        
        if self.current_drawdown >= 0.05:  # 5% drawdown
            self.current_mood = "CAUTIOUS"
            return
        
        # 🎯 Streak-based mood
        if self.success_streak >= 3:
            self.current_mood = "AGGRESSIVE"
        elif self.failure_streak >= 3:
            self.current_mood = "PANIC" if self.failure_streak >= 5 else "CAUTIOUS"
        
        # 📊 Win rate adjustment
        elif self.win_rate >= 65:  # High win rate
            if self.current_mood != "AGGRESSIVE":
                self.current_mood = "CONFIDENT"
        elif self.win_rate <= 40:  # Low win rate
            self.current_mood = "CAUTIOUS"
        
        # ⚖️ Default state
        else:
            self.current_mood = "NORMAL"

    def get_mood(self) -> str:
        """
        Returns the current mood safely.
        Possible values: 'NORMAL', 'AGGRESSIVE', 'CAUTIOUS', 'CONFIDENT', 'PANIC'
        """
        return self.current_mood

    def get_aggression_factor(self) -> float:
        """
        Get aggression multiplier based on mood.
        Used by RiskSizingEngine to adjust position sizes.
        """
        mood_multipliers = {
            "PANIC": 0.0,       # No trading
            "CAUTIOUS": 0.5,    # Half size
            "NORMAL": 1.0,       # Normal size
            "CONFIDENT": 1.2,    # 20% larger
            "AGGRESSIVE": 1.5    # 50% larger
        }
        return mood_multipliers.get(self.current_mood, 1.0)

    def should_trade(self) -> bool:
        """Check if trading should be allowed based on mood."""
        if self.current_mood == "PANIC":
            logger.warning("🚫 PANIC mood: Trading blocked")
            return False
        return True

    def randomize_mood(self):
        """Used in simulation or reset — applies slight randomness."""
        self.current_mood = random.choice(["NORMAL", "CAUTIOUS", "AGGRESSIVE", "CONFIDENT"])
        logger.info(f"🧠 Mood randomized to: {self.current_mood}")
        return self.current_mood

    def reset(self):
        """Reset governor to initial state."""
        self.current_mood = "NORMAL"
        self.success_streak = 0
        self.failure_streak = 0
        self.pnl_history = []
        self.trade_history = []
        self.win_rate = 0.0
        self.current_drawdown = 0.0
        self.peak_capital = 100000.0
        self.last_update = datetime.now()
        logger.info("🧠 CapitalMoodGovernor reset")

    def summarize(self) -> Dict:
        """Return human-readable diagnostic summary."""
        return {
            "current_mood": self.current_mood,
            "aggression_factor": self.get_aggression_factor(),
            "should_trade": self.should_trade(),
            "success_streak": self.success_streak,
            "failure_streak": self.failure_streak,
            "win_rate": round(self.win_rate, 1),
            "current_drawdown": round(self.current_drawdown * 100, 2),
            "peak_capital": self.peak_capital,
            "last_update": self.last_update.strftime("%Y-%m-%d %H:%M:%S"),
            "recent_pnl": self.pnl_history[-5:] if self.pnl_history else [],
            "total_trades": len(self.trade_history),
            "version": "2.0"
        }


# Factory function for compatibility
def create_capital_mood_governor(lookback_periods: int = 10):
    """Factory function for CapitalMoodGovernor"""
    return CapitalMoodGovernor(lookback_periods=lookback_periods)


if __name__ == "__main__":
    # Test the governor
    mood = CapitalMoodGovernor()
    print("🧠 Initial Mood:", mood.get_mood())
    
    test_trades = [200, -100, 150, 300, 400, -50, -75, -120, 250, 180]
    capital = 100000
    
    for i, pnl in enumerate(test_trades):
        capital += pnl
        mood.update_mood(pnl, capital, {"symbol": "NIFTY", "strategy": "TEST"})
        print(f"\nTrade {i+1}: PnL ₹{pnl}")
        print(f"→ Mood: {mood.get_mood()} | Aggression: {mood.get_aggression_factor()}")
        print(f"→ Win Rate: {mood.win_rate:.1f}% | Drawdown: {mood.current_drawdown*100:.1f}%")
    
    print("\n" + "="*50)
    print("📊 FINAL SUMMARY:")
    summary = mood.summarize()
    for key, value in summary.items():
        print(f"   {key}: {value}")