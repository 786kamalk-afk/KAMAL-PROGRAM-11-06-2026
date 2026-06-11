# src/ai/intelligence/planning/pre_market_planning_engine.py

from datetime import datetime, time
from ai.intelligence.money_memory.time_segment_memory import TimeSegmentMemory
from ai.intelligence.risk.capital_mood_governor import CapitalMoodGovernor
from ai.intelligence.risk.event_risk_governor import EventRiskGovernor


class PreMarketPlanningEngine:
    """
    THINKING ENGINE
    ----------------
    Decides:
    - Trade or No-Trade
    - Preferred segment
    - Risk posture for the day
    🔥 FIXED: Now accepts journal parameter and loads trades safely
    """

    def __init__(self, journal=None):
        """
        Initialize PreMarketPlanningEngine
        Args:
            journal: Optional TradeJournal instance for loading historical trades
        """
        self.journal = journal
        self.trades = []
        
        # 🔥 FIX: Safely load trades from journal if available
        if journal and hasattr(journal, "get_all_trades"):
            try:
                self.trades = journal.get_all_trades()
                print(f"   ✅ Planner loaded {len(self.trades)} historical trades")
            except Exception as e:
                print(f"   ⚠️ Planner journal load failed: {e}")
                self.trades = []
        else:
            print("   ℹ️ Planner initialized without journal (no trade history)")
        
        self.time_memory = TimeSegmentMemory(None)  # ✅ CHANGE: Added None parameter
        self.capital_mood = CapitalMoodGovernor()
        self.event_governor = EventRiskGovernor()

    def evaluate_day(self):
        now = datetime.now().time()

        plan = {
            "allow_trading": True,
            "mode": "NORMAL",
            "preferred_segments": [],
            "reason": []
        }

        # ⛔ Outside Indian market hours (Index / Equity)
        if now < time(9, 0) or now > time(15, 30):
            plan["preferred_segments"].append("COMMODITY")
            plan["reason"].append("INDIAN_MARKET_CLOSED → COMMODITY FOCUS")
        else:
            plan["preferred_segments"].extend(["INDEX", "EQUITY"])

        # 🧠 Capital mood (drawdown / loss streak)
        mood = self.capital_mood.get_mood()
        if mood == "DEFENSIVE":
            plan["mode"] = "DEFENSIVE"
            plan["reason"].append("CAPITAL UNDER STRESS")

        # 📅 Event risk
        if self.event_governor.high_risk_today():
            plan["allow_trading"] = False
            plan["mode"] = "NO_TRADE"
            plan["reason"].append("HIGH IMPACT EVENT TODAY")

        # ⏰ Historical time-performance
        if not self.time_memory.is_profitable_time():
            plan["mode"] = "NO_TRADE"
            plan["allow_trading"] = False
            plan["reason"].append("TIME WINDOW HISTORICALLY UNPROFITABLE")

        return plan