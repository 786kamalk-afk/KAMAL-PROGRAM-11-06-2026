class IntentClassifier:
    """
    Classifies trader intent
    """

    def classify(self, text: str) -> str:
        t = text.lower()

        if t in ("valid?", "ok?", "confirm", "go?"):
            return "CONFIRM"
        if "trap" in t or "danger" in t:
            return "WARNING"
        if "status" in t or "position" in t:
            return "STATUS"
        if "why" in t or "explain" in t:
            return "PLAN"

        return "OTHER"
