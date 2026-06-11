class NoTradeReasonEngine:
    def explain(self, decision: dict, context: dict) -> str:
        if context.get("capital_mood") == "DEFENSIVE":
            return "Capital protection mode ON."

        if context.get("cooldown_active"):
            return "Recent trade hua hai, patience zaruri hai."

        if decision.get("decision") == "NO_TRADE":
            return decision.get("reason", "Edge clear nahi hai.")

        return ""
