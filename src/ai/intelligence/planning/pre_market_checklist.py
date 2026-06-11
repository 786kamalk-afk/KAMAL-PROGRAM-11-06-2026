from ai.intelligence.risk.portfolio_manager import PortfolioManager
from ai.intelligence.money_memory.trade_journal_engine import TradeJournalEngine


class PreMarketChecklist:
    """
    HARD GATE
    ----------
    If any check fails → NO TRADE
    """

    def __init__(self):
        self.portfolio = PortfolioManager()
        self.journal = TradeJournalEngine()

    def run(self, context=None):
        """
        Run pre-market checklist
        
        Args:
            context: Optional context dict with market info
        
        Returns:
            dict with pass/fail status
        """
        checklist = {
            "pass": True,
            "failed_rules": [],
            "plan_notes": []  # For trading plan suggestions
        }

        # 🔻 Max drawdown
        if self.portfolio.current_drawdown() > 0.10:
            checklist["pass"] = False
            checklist["failed_rules"].append("MAX DRAWDOWN EXCEEDED")

        # 🔁 Consecutive losses
        if self.journal.loss_streak() >= 3:
            checklist["pass"] = False
            checklist["failed_rules"].append("LOSS STREAK ≥ 3")

        # 💸 Free margin
        if self.portfolio.free_margin() < 0.25:
            checklist["pass"] = False
            checklist["failed_rules"].append("LOW FREE MARGIN")
        
        # 📊 Add plan suggestions based on context
        if context:
            # Check regime
            if context.get("regime") == "RANGE":
                checklist["plan_notes"].append("Prefer premium selling / iron condor")
            elif context.get("regime") == "TRENDING":
                checklist["plan_notes"].append("Prefer directional spreads")
            
            # Check event
            if context.get("event_today"):
                checklist["plan_notes"].append("Reduce position size by 50%")
            
            # Check volatility
            volatility = context.get("volatility", "NORMAL")
            if volatility == "HIGH":
                checklist["plan_notes"].append("Increase stop loss width")
            elif volatility == "LOW":
                checklist["plan_notes"].append("Tighten stop loss")
        
        return checklist

    def get_status(self):
        """Get detailed status"""
        return {
            "drawdown": self.portfolio.current_drawdown(),
            "loss_streak": self.journal.loss_streak(),
            "free_margin": self.portfolio.free_margin(),
            "checklist_passed": self.run()["pass"]
        }