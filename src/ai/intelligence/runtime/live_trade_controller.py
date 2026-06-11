from ai.intelligence.strategy_brain.master_strategy_orchestrator import MasterStrategyOrchestrator
from ai.intelligence.execution.kotak_neo_adapter import KotakNeoAdapter
from ai.intelligence.risk.execution_safety_gate import ExecutionSafetyGate
from ai.intelligence.memory.trade_memory_engine import TradeMemoryEngine
from ai.intelligence.runtime.ai_mode_governor import AIModeGovernor


class LiveTradeController:
    """
    🔐 FINAL AUTHORITY: AI → GOVERNOR → BROKER
    """

    def __init__(self):
        self.strategy_ai = MasterStrategyOrchestrator()
        self.safety_gate = ExecutionSafetyGate()
        self.memory = TradeMemoryEngine()
        self.mode = AIModeGovernor()   # LIVE / PAPER / SILENT

        if self.mode.is_live():
            self.broker = KotakNeoAdapter()
        else:
            self.broker = None

    def process_market_tick(self, market_context: dict):
        # 1️⃣ AI decision
        decision = self.strategy_ai.decide(market_context)

        # 2️⃣ NO-TRADE handling
        if decision["action"] == "NO_TRADE":
            self.memory.log_no_trade(decision)
            return decision

        # 3️⃣ Safety & capital protection
        if not self.safety_gate.allow(decision):
            decision["action"] = "NO_TRADE"
            decision["reason"] = "EXECUTION_BLOCKED"
            self.memory.log_no_trade(decision)
            return decision

        # 4️⃣ Execution
        if self.mode.is_live():
            order_result = self.broker.execute(decision)
            self.memory.log_trade(decision, order_result)
            return order_result

        # 5️⃣ Paper / Dry run
        self.memory.log_paper_trade(decision)
        decision["mode"] = "PAPER"
        return decision
