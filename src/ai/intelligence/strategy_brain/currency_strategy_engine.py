class CurrencyStrategyEngine:

    def select_strategy(self, context):
        if context["global_session"] == "US":
            return "FUTURE_SCALP"

        return "NO_TRADE"
