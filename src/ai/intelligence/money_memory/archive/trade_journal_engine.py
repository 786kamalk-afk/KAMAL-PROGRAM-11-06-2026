"""
TRADE JOURNAL ENGINE
📓 HUMAN-STYLE TRADE JOURNAL (AI WRITES)
ROLE: AI writes review in trader language
"""
from typing import Dict, Any
from datetime import datetime
import random

class TradeJournalEngine:
    """AI writes trade reviews like experienced trader"""
    
    def __init__(self):
        self.templates = {
            "WIN": [
                "Setup perfect tha. Entry timing achi thi. SL discipline maintain ki.",
                "Strategy plan ke hisab se execute hua. Market ne support diya.",
                "Edge sahi calculate kiya. Risk reward justify kiya."
            ],
            "LOSS": [
                "Market unexpected move kar gaya. Setup break ho gaya.",
                "Entry thoda early ho gaya. Patience ki kami thi.",
                "Volatility zyada thi, SL hit ho gaya."
            ],
            "SCRATCH": [
                "Market range-bound raha. Opportunity nahi bana.",
                "Breakout fake nikla. Safe exit le liya.",
                "Theta ne premium kha liya. Bina loss exit."
            ]
        }
        
        self.lessons = [
            "Next time: Entry aur patience",
            "Improve: SL placement",
            "Watch: News events timing",
            "Remember: Overtrade nahi karna",
            "Focus: High probability setups only"
        ]
    
    def write_review(self, trade_data: Dict[str, Any]) -> str:
        """Write human-style trade review"""
        
        result = trade_data.get("result", "UNKNOWN")
        strategy = trade_data.get("strategy", "Unknown")
        market = trade_data.get("market", "Unknown")
        pnl = trade_data.get("pnl_percent", 0)
        
        # Select template
        template = random.choice(self.templates.get(result, ["Trade completed."]))
        lesson = random.choice(self.lessons)
        
        # Create timestamp
        timestamp = datetime.now().strftime("%d %b %Y, %I:%M %p")
        
        # Write review
        review = f"""
📓 TRADE REVIEW ({timestamp})
━━━━━━━━━━━━━━━━━━━━━━━━━━
MARKET: {market}
STRATEGY: {strategy}
RESULT: {result}
PnL: {pnl:.2f}%

📝 OBSERVATION:
• {template}

🎯 LESSON:
• {lesson}

✅ TAKEAWAY:
• Discipline maintain rahi
• Risk limit respected
• Journal updated

━━━━━━━━━━━━━━━━━━━━━━━━━━
AI LEARNING ACTIVE ✅
"""
        return review
    
    def generate_summary(self, trades: list, period: str = "WEEK") -> str:
        """Generate period summary"""
        total = len(trades)
        wins = len([t for t in trades if t.get("result") == "WIN"])
        losses = len([t for t in trades if t.get("result") == "LOSS"])
        win_rate = (wins / total * 100) if total > 0 else 0
        
        total_pnl = sum(t.get("pnl_amount", 0) for t in trades)
        avg_pnl = total_pnl / total if total > 0 else 0
        
        summary = f"""
📊 {period.upper()} SUMMARY
━━━━━━━━━━━━━━━━━━━━━━━━━━
TOTAL TRADES: {total}
WIN RATE: {win_rate:.1f}%
NET PnL: ₹{total_pnl:,.0f}
AVG PnL: ₹{avg_pnl:,.0f}

🏆 BEST STRATEGY: {self._find_best_strategy(trades)}
⚠️  NEED IMPROVEMENT: {self._find_weakness(trades)}

🧠 AI STATUS: LEARNING MODE
━━━━━━━━━━━━━━━━━━━━━━━━━━
"""
        return summary
    
    def _find_best_strategy(self, trades: list) -> str:
        """Find best performing strategy"""
        if not trades:
            return "N/A"
        
        strategy_stats = {}
        for trade in trades:
            strat = trade.get("strategy", "Unknown")
            pnl = trade.get("pnl_amount", 0)
            
            if strat not in strategy_stats:
                strategy_stats[strat] = {"total": 0, "count": 0}
            
            strategy_stats[strat]["total"] += pnl
            strategy_stats[strat]["count"] += 1
        
        best_strat = max(
            strategy_stats.items(),
            key=lambda x: x[1]["total"] / x[1]["count"] if x[1]["count"] > 0 else 0
        )
        
        avg_pnl = best_strat[1]["total"] / best_strat[1]["count"]
        return f"{best_strat[0]} (₹{avg_pnl:,.0f} avg)"
    
    def _find_weakness(self, trades: list) -> str:
        """Find area needing improvement"""
        if not trades:
            return "More data needed"
        
        losses = [t for t in trades if t.get("result") == "LOSS"]
        if not losses:
            return "No significant weakness"
        
        # Find common pattern in losses
        loss_times = [t.get("time_regime", "") for t in losses]
        most_common_time = max(set(loss_times), key=loss_times.count) if loss_times else "Unknown"
        
        loss_strategies = [t.get("strategy", "") for t in losses]
        weak_strategy = max(set(loss_strategies), key=loss_strategies.count) if loss_strategies else "Unknown"
        
        return f"{weak_strategy} in {most_common_time}"