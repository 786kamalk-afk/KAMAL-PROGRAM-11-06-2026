class DecisionGovernor:
    """
    Capital-protective Trade Governor
    """

    def evaluate(self, ctx: dict) -> dict:
        reasons = []

        if ctx.get("confidence", 0) < 55:
            reasons.append("Confidence below threshold")

        if ctx.get("regime") in ["CHOPPY", "HIGH_RISK"]:
            reasons.append("Unfavorable market regime")

        if ctx.get("expiry_risk") == "HIGH":
            reasons.append("Expiry-day instability")

        if ctx.get("drawdown_state") == "DEFENSIVE":
            reasons.append("Capital protection active")

        return {
            "allowed": len(reasons) == 0,
            "reasons": reasons
        }
