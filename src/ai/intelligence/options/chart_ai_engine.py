class ChartAIEngine:
    def analyze(self, price_df):
        high = price_df["high"].max()
        low = price_df["low"].min()
        close = price_df["close"].iloc[-1]

        support = low + (high - low) * 0.25
        resistance = low + (high - low) * 0.75

        if close <= support:
            location = "AT_SUPPORT"
        elif close >= resistance:
            location = "AT_RESISTANCE"
        else:
            location = "MID_RANGE"

        return {
            "support": round(support, 2),
            "resistance": round(resistance, 2),
            "price_location": location
        }
