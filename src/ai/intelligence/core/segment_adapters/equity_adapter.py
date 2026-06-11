class EquityAdapter:
    def enrich(self, ctx: dict) -> dict:
        ctx["segment"] = "EQUITY_FNO"
        ctx["liquidity_score"] = ctx.get("liquidity_score", 0)
        ctx["event_risk"] = ctx.get("event_risk", False)
        ctx["sl_multiplier"] = 1.3   # wider SL for stocks
        ctx["theta_bias"] = "SLOW"
        return ctx
