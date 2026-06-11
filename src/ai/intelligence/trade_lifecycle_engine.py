class TradeLifecycleEngine:

    def __init__(self):
        self.active_trades = {}

    def on_entry(self, trade_id, entry_price, sl, target):
        self.active_trades[trade_id] = {
            "entry": entry_price,
            "sl": sl,
            "target": target,
            "status": "OPEN",
            "partial_done": False
        }

    def update(self, trade_id, current_price):
        trade = self.active_trades.get(trade_id)
        if not trade:
            return None

        entry = trade["entry"]

        # 🔴 SL HIT
        if current_price <= trade["sl"]:
            trade["status"] = "SL_HIT"
            return "EXIT"

        # 🟢 TARGET HIT
        if current_price >= trade["target"]:
            trade["status"] = "TARGET_HIT"
            return "EXIT"

        # 🔥 PARTIAL PROFIT (50%)
        if not trade["partial_done"] and current_price >= entry * 1.02:
            trade["partial_done"] = True
            return "PARTIAL_EXIT"

        # 🔥 TRAILING SL
        if current_price > entry * 1.01:
            trade["sl"] = max(trade["sl"], entry)

        return "HOLD"