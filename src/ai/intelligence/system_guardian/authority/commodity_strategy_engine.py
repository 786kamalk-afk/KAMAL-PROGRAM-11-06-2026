class CommodityStrategyEngine:

    def generate(self, context: dict, edge: float) -> dict:
        hour = context.get("hour")
        vol = context.get("volatility")
        trend = context.get("trend_bias")

        # ❌ Avoid dead zone
        if hour < 17:
            return {
                "action": "NO_TRADE",
                "reason": "COMMODITY_LOW_VOLUME_PHASE"
            }

        # 🔥 US SESSION TREND MONEY
        if 19 <= hour <= 23 and edge > 0.6:
            return {
                "action": "TRADE",
                "segment": "COMMODITY",
                "style": "INTRADAY_TREND",
                "strategy": "FUTURES_TREND_FOLLOW",
                "reason": "US_SESSION_MOMENTUM"
            }

        # 🔁 Range Play (Theta / Mean Reversion)
        if vol == "LOW" and edge > 0.55:
            return {
                "action": "TRADE",
                "segment": "COMMODITY",
                "style": "RANGE",
                "strategy": "MEAN_REVERSION"
            }

        return {"action": "NO_TRADE"}
