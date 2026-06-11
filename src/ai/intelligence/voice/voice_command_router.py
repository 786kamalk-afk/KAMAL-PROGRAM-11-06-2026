class VoiceCommandRouter:
    def route(self, text: str):
        t = text.lower()

        if any(x in t for x in ["strike", "entry", "sl", "target", "safe"]):
            return "LIVE_ANALYSIS"

        if any(x in t for x in ["plan", "kal", "pre market", "expiry"]):
            return "PRE_MARKET"

        if any(x in t for x in ["loss", "review", "galti"]):
            return "POST_MARKET"

        if any(x in t for x in ["no trade", "silent"]):
            return "NO_TRADE"

        return "LIVE_ANALYSIS"
