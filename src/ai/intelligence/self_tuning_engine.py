class SelfTuningEngine:

    def __init__(self):
        self.memory = []

    def record_trade(self, trade_data):
        self.memory.append(trade_data)

    def analyze(self):
        if len(self.memory) < 10:
            return {"status": "NOT_ENOUGH_DATA"}

        wins = [t for t in self.memory if t["pnl"] > 0]
        losses = [t for t in self.memory if t["pnl"] <= 0]

        win_rate = len(wins) / len(self.memory)

        return {
            "win_rate": win_rate,
            "total_trades": len(self.memory)
        }

    def adjust_weights(self):
        stats = self.analyze()

        if stats["status"] == "NOT_ENOUGH_DATA":
            return {}

        adjustments = {}

        # 🔥 LOGIC 1: Win rate low → conservative
        if stats["win_rate"] < 0.4:
            adjustments["confidence_threshold"] = 0.65

        # 🔥 LOGIC 2: Win rate high → aggressive
        elif stats["win_rate"] > 0.7:
            adjustments["confidence_threshold"] = 0.55

        return adjustments