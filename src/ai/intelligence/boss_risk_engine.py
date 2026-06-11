class BossRiskEngine:

    def __init__(self):
        self.max_drawdown = 0.1   # 10%
        self.current_drawdown = 0
        self.mode = "NORMAL"

    def update_drawdown(self, equity_curve):
        peak = max(equity_curve)
        current = equity_curve[-1]

        self.current_drawdown = (peak - current) / peak

        # 🔥 MODE SWITCH
        if self.current_drawdown > self.max_drawdown:
            self.mode = "DEFENSIVE"
        elif self.current_drawdown < 0.03:
            self.mode = "AGGRESSIVE"
        else:
            self.mode = "NORMAL"

    def adjust_trade(self, decision, confidence):

        # ❌ अगर NO TRADE
        if decision != "TRADE":
            return {"action": "SKIP"}

        # 🔴 DEFENSIVE MODE
        if self.mode == "DEFENSIVE":
            if confidence < 0.7:
                return {"action": "SKIP"}
            return {"action": "TRADE", "size_multiplier": 0.5}

        # 🟡 NORMAL MODE
        if self.mode == "NORMAL":
            return {"action": "TRADE", "size_multiplier": 1.0}

        # 🟢 AGGRESSIVE MODE
        if self.mode == "AGGRESSIVE":
            if confidence > 0.65:
                return {"action": "TRADE", "size_multiplier": 1.5}
            return {"action": "TRADE", "size_multiplier": 1.0}