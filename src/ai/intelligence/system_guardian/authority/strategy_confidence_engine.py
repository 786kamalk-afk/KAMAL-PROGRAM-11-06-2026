# strategy_brain/strategy_confidence_engine.py

class StrategyConfidenceEngine:

    def calculate(self, plan: dict, context: dict) -> float:
        score = 0.5
        if context.get("volatility") == "FAVORABLE":
            score += 0.15
        if context.get("time_block") == "HIGH_PROB":
            score += 0.15
        return round(min(score, 0.95), 2)
