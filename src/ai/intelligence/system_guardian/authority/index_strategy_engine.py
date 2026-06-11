# strategy_brain/index_strategy_engine.py

from .option_structure_factory import OptionStructureFactory
from .entry_exit_planner import EntryExitPlanner
from .position_sizing_engine import PositionSizingEngine

class IndexStrategyEngine:

    def __init__(self):
        self.structure_factory = OptionStructureFactory()
        self.entry_exit = EntryExitPlanner()
        self.position_sizer = PositionSizingEngine()

    def generate(self, context: dict, edge: float) -> dict:
        regime = context.get("regime")
        time_block = context.get("time_block")

        # 🔥 Logic: kya karna hai?
        if regime == "RANGE" and edge > 0.65:
            structure = self.structure_factory.iron_condor(context)
        elif regime == "TRENDING":
            structure = self.structure_factory.directional_call_put(context)
        else:
            return {"action": "NO_TRADE", "reason": "REGIME_MISMATCH"}

        levels = self.entry_exit.plan(structure, context)
        qty = self.position_sizer.size(levels, context)

        return {
            "action": "TRADE",
            "segment": "INDEX",
            "strategy": structure["name"],
            "structure": structure,
            "levels": levels,
            "quantity": qty,
            "edge": edge
        }
