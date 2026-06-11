class IntentRouter:
    def route(self, user_text):
        t = user_text.lower()

        if any(x in t for x in ["kal", "pre market", "plan", "expiry", "strategy"]):
            return "PRE_MARKET"

        if any(x in t for x in ["abhi", "live", "strike", "sl", "target"]):
            return "LIVE_MARKET"

        if any(x in t for x in ["loss", "review", "galti", "seekh"]):
            return "POST_MARKET"

        return "LIVE_MARKET"
