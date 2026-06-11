class FuturesAdapter:
    def enrich(self, ctx: dict) -> dict:
        ctx["segment"] = "FUTURES"
        ctx["sl_multiplier"] = 1.2
        ctx["leverage_risk"] = True
        ctx["theta_bias"] = "NONE"
        return ctx
