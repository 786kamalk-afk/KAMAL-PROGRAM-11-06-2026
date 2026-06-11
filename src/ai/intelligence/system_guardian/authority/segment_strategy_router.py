# strategy_brain/segment_strategy_router.py

from .index_strategy_engine import IndexStrategyEngine
from .commodity_strategy_engine import CommodityStrategyEngine
from .equity_strategy_engine import EquityStrategyEngine
from .currency_strategy_engine import CurrencyStrategyEngine

class SegmentStrategyRouter:

    def __init__(self):
        self.engines = {
            "INDEX": IndexStrategyEngine(),
            "COMMODITY": CommodityStrategyEngine(),
            "EQUITY": EquityStrategyEngine(),
            "CURRENCY": CurrencyStrategyEngine(),
        }

    def route(self, segment: str, context: dict, edge: float) -> dict:
        if edge < 0.55:
            return {
                "action": "NO_TRADE",
                "reason": "INSUFFICIENT_EDGE"
            }

        engine = self.engines.get(segment)
        if not engine:
            return {"action": "NO_TRADE", "reason": "UNKNOWN_SEGMENT"}

        return engine.generate(context, edge)
