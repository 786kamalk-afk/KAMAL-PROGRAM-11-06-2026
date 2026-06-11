from typing import Dict
from ai.intelligence.options.chart_context_engine import ChartContext


class StructureAdvisor:
    """
    Converts chart + option logic into STRUCTURE IDEAS.
    No execution. No forcing.
    """

    def suggest_structure(
        self,
        *,
        chart: ChartContext,
        spot: float,
        iv: float,
        days_to_expiry: int
    ) -> Dict:

        # --- Base view ---
        if chart.market_structure == "RANGE":
            view = "NEUTRAL"
        elif chart.market_structure == "TREND_UP":
            view = "BULLISH"
        else:
            view = "BEARISH"

        # --- Structure logic ---
        if view == "NEUTRAL" and iv > 0.18:
            strategy = "IRON_CONDOR"
            note = "Range + high IV → premium selling edge"
        elif view == "BULLISH":
            strategy = "CALL_SPREAD"
            note = "Upside view but risk capped"
        elif view == "BEARISH":
            strategy = "PUT_SPREAD"
            note = "Downside view with defined loss"
        else:
            strategy = "NO_TRADE"
            note = "Conditions not clean"

        # --- Expiry sensitivity ---
        if days_to_expiry <= 2 and strategy != "NO_TRADE":
            note += " | Expiry near → keep wings tight"

        return {
            "structure_view": view,
            "suggested_strategy": strategy,
            "logic": note,
            "chart_commentary": chart.commentary,
            "risk_nature": "DEFINED" if strategy != "NO_TRADE" else "AVOID",
            "decision_authority": "TRADER"
        }
