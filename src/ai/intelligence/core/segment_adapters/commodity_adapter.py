class CommodityAdapter:
    def enrich(self, ctx: dict) -> dict:
        ctx["segment"] = "COMMODITY_FNO"
        ctx["global_session"] = ctx.get("global_session", "ASIA")  # ASIA/US/EU
        ctx["rollover_risk"] = ctx.get("rollover_risk", False)
        ctx["gap_risk"] = ctx.get("gap_risk", False)
        ctx["sl_multiplier"] = 1.6   # commodities need wider SL
        ctx["theta_bias"] = "EVENT_DRIVEN"
        return ctx
