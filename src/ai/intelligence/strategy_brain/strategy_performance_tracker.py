class StrategyPerformanceTracker:
    def update(self, trade):
        return {
            "strategy": trade["strategy"],
            "segment": trade["segment"],
            "win": trade["pnl"] > 0,
            "r_multiple": trade["pnl"] / trade["risk"],
            "time_bucket": trade["time_regime"]
        }
