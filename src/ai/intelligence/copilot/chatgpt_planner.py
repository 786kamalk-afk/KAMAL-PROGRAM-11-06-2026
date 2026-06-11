class ChatGPTPlanner:
    def pre_market(self, market_context):
        return {
            "bias": market_context["regime"],
            "expiry_plan": market_context["expiry"],
            "if_then": market_context["plans"],
            "risk_rules": "Max 2 trades, no revenge"
        }

    def post_market(self, trade_log):
        losses = [t for t in trade_log if t["pnl"] < 0]

        return {
            "summary": f"{len(losses)} losing trades",
            "lessons": ["Wait for edge", "Avoid early entry"],
            "next_day_rule": "No trade before 9:30"
        }
