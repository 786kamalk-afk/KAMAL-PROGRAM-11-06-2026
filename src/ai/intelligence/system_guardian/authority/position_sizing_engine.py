# strategy_brain/position_sizing_engine.py

class PositionSizingEngine:

    def size(self, levels: dict, context: dict) -> int:
        capital = context.get("capital", 100000)
        risk_per_trade = capital * 0.02
        return max(1, int(risk_per_trade / 1000))
