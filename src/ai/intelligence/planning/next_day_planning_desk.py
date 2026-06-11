from typing import Optional, Dict, List
class NextDayPlanningDesk:
    """
    After-market intelligence desk.
    Builds NEXT DAY playbook.
    """

    def build_plan(
        self,
        *,
        spot_close: float,
        chart_summary: Dict,
        iv_close: float,
        expiry_type: str,             # WEEKLY / MONTHLY
        events: List[str]
    ) -> NextDayPlan:

        # -------- Market Bias --------
        if chart_summary["trend"] == "UP":
            bias = "BULLISH"
        elif chart_summary["trend"] == "DOWN":
            bias = "BEARISH"
        else:
            bias = "RANGE"

        # -------- Levels --------
        support = chart_summary["support"]
        resistance = chart_summary["resistance"]

        # -------- Strike Planning --------
        atm = round(spot_close / 50) * 50

        preferred = {
            "PRIMARY": [atm],
            "HEDGE": [atm + 100, atm - 100],
            "AVOID": [atm + 300, atm - 300]
        }

        # -------- Trigger Rules --------
        triggers = [
            f"Agar spot {resistance} ke upar sustain kare → upside active",
            f"Agar spot {support} ke niche accept kare → downside active",
            "Gap-up open par pehli 15 min wait mandatory",
            "Expiry ke paas naked trade avoid"
        ]

        # -------- Structure Preference --------
        if bias == "RANGE" and iv_close > 0.18:
            structure = "IRON_CONDOR / SHORT STRANGLE"
        elif bias == "BULLISH":
            structure = "CALL SPREAD / DEBIT STRUCTURE"
        elif bias == "BEARISH":
            structure = "PUT SPREAD"
        else:
            structure = "WAIT"

        # -------- Risk Notes --------
        risks = []
        if "RBI" in events or "CPI" in events:
            risks.append("Event risk – spike possible")
        if expiry_type == "WEEKLY":
            risks.append("Fast theta decay – timing critical")

        trader_note = (
            "Kal ke liye sabse important cheez: "
            "rate ke peeche nahi bhagna. "
            "Agar planned zone aaye tabhi trade."
        )

        return NextDayPlan(
            trading_day=str(date.today()),
            market_bias=bias,
            key_levels={
                "support": support,
                "resistance": resistance,
                "spot_close": spot_close
            },
            preferred_strikes=preferred,
            trigger_rules=triggers,
            structure_preference=structure,
            risk_notes=risks,
            trader_note=trader_note
        )
    
    def _derive_bias(self, ctx):
        if ctx.get("regime") == "TREND":
            return "Trend strong lag raha hai – pullback pe hi trade sochna"
        if ctx.get("regime") == "CHOP":
            return "Market range-bound hai – bina clear ATTACK ke trade avoid"
        return "Clarity nahi hai – pehle observe, phir decide"