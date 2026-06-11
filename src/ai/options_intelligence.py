class OptionsIntelligence:
    """
    Decide: Strike / Structure / Greeks dominance
    """

    def decide_structure(self, ctx: dict) -> dict:
        iv = ctx.get("iv_rank", 0)
        trend = ctx.get("trend")
        days = ctx.get("days_to_expiry", 0)

        if days <= 1:
            return {"structure": "NO TRADE", "reason": "Expiry day risk"}

        if iv > 70:
            return {"structure": "CREDIT SPREAD", "reason": "High IV decay edge"}

        if trend == "STRONG_TREND":
            return {"structure": "NAKED OPTION", "reason": "Directional momentum"}

        return {"structure": "VERTICAL SPREAD", "reason": "Balanced risk"}
