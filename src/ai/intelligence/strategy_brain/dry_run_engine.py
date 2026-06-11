# dry_run_engine.py

from ai.intelligence.money_brain.master_money_orchestrator import MasterMoneyOrchestrator
from ai.intelligence.strategy_brain.master_strategy_orchestrator import MasterStrategyOrchestrator

class AIDryRunEngine:
    """
    STEP-1 ENGINE
    AI will THINK but NOT EXECUTE
    """

    def __init__(self):
        self.money_brain = MasterMoneyOrchestrator()
        self.strategy_brain = MasterStrategyOrchestrator()

    def run(self, market_context: dict):
        """
        market_context example:
        {
            "symbol": "NIFTY",
            "spot": 22450,
            "time": "13:45",
            "regime": "TRENDING"
        }
        """

        print("\n🧠 AI DRY-RUN MODE ACTIVATED")
        print("=" * 60)

        # 1️⃣ MONEY BRAIN DECISION
        money_decision = self.money_brain.decide_trade(market_context)

        if money_decision["decision"] == "NO_TRADE":
            return self._no_trade_response("Money Brain blocked trade", money_decision)

        # 2️⃣ STRATEGY SELECTION
        strategy_decision = self.strategy_brain.select_strategy(
            market_context=market_context,
            money_context=money_decision
        )

        if strategy_decision["decision"] == "NO_TRADE":
            return self._no_trade_response("Strategy Brain blocked trade", strategy_decision)

        # 3️⃣ FINAL DRY RUN OUTPUT
        dry_run_output = {
            "mode": "DRY_RUN",
            "segment": strategy_decision["segment"],
            "instrument": strategy_decision["instrument"],
            "strategy": strategy_decision["strategy"],
            "strike": strategy_decision.get("strike"),
            "entry": strategy_decision["entry"],
            "stop_loss": strategy_decision["stop_loss"],
            "target": strategy_decision["target"],
            "quantity": strategy_decision["quantity"],
            "confidence": strategy_decision["confidence"],
            "reasoning": strategy_decision["reasoning"]
        }

        self._print_dry_run(dry_run_output)
        return dry_run_output

    def _no_trade_response(self, reason, data):
        response = {
            "mode": "DRY_RUN",
            "decision": "NO_TRADE",
            "reason": reason,
            "details": data
        }
        print("\n🛑 NO TRADE DECISION")
        print(response)
        return response

    def _print_dry_run(self, output):
        print("\n🎯 AI TRADE IDEA (DRY RUN)")
        print("=" * 60)
        for k, v in output.items():
            print(f"{k:15} : {v}")
        print("=" * 60)
