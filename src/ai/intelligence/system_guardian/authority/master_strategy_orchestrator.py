# strategy_brain/master_strategy_orchestrator.py

from .segment_strategy_router import SegmentStrategyRouter
from .strategy_confidence_engine import StrategyConfidenceEngine
from .strategy_explainability_engine import StrategyExplainabilityEngine

class MasterStrategyOrchestrator:
    """
    Final authority for HOW to trade.
    Called only AFTER MoneyBrain approves EDGE.
    """

    def __init__(self):
        self.segment_router = SegmentStrategyRouter()
        self.confidence_engine = StrategyConfidenceEngine()
        self.explainer = StrategyExplainabilityEngine()

    def decide(self, market_context: dict, money_decision: dict) -> dict:
        """
        market_context → regime, time, volatility, segment availability
        money_decision → edge_score, market_selected
        """

        # 1️⃣ Route to correct segment engine
        strategy_plan = self.segment_router.route(
            segment=money_decision.get("market"),
            context=market_context,
            edge=money_decision.get("edge")
        )

        if strategy_plan.get("action") == "NO_TRADE":
            return strategy_plan

        # 2️⃣ Confidence calculation
        confidence = self.confidence_engine.calculate(strategy_plan, market_context)

        strategy_plan["confidence"] = confidence

        # 3️⃣ Natural language explanation
        strategy_plan["explanation"] = self.explainer.explain(strategy_plan)

        return strategy_plan
