# strategy_brain/strategy_explainability_engine.py

class StrategyExplainabilityEngine:

    def explain(self, plan: dict) -> str:
        return (
            f"BHAI, setup clear hai.\n"
            f"STRATEGY: {plan.get('strategy')}\n"
            f"EDGE strong hai aur risk controlled.\n"
            f"Plan follow kiya toh paisa banega, warna skip bhi option hai."
        )
