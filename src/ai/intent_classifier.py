class IntentClassifier:
    """
    Understand trader intent
    """

    def classify(self, text: str) -> str:
        t = text.lower()

        if any(x in t for x in ["buy", "sell", "execute", "place trade"]):
            return "EXECUTION"
        if any(x in t for x in ["confirm", "safe", "right"]):
            return "CONFIRMATION"
        if any(x in t for x in ["why", "explain", "analysis", "kaise"]):
            return "INFORMATION"

        return "GENERAL_DISCUSSION"
