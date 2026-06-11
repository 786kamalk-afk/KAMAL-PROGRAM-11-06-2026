from typing import Dict
from ai.intelligence.options.deep_chart_reader import DeepChartState


class LivePositionManager:
    """
    Manages LIVE trade intelligence.
    Suggests SL / Target / Hold / Adjust logic.
    """

    def evaluate_position(
        self,
        *,
        position: Dict,
        chart: DeepChartState,
        pnl: float,
        time_remaining_min: int
    ) -> Dict:

        guidance = "HOLD"
        note = "Position stable"

        # SL risk
        if chart.trap_probability > 0.6:
            guidance = "RISK_INCREASING"
            note = "Trap risk badh raha hai, add avoid"

        # Momentum dying
        if chart.momentum == "DYING" and pnl > 0:
            guidance = "PARTIAL_BOOK"
            note = "Momentum slow ho raha hai, partial booking safe"

        # Time decay pressure
        if time_remaining_min < 30 and pnl < 0:
            guidance = "EXIT_SAFER"
            note = "Time kam hai, recovery chance kam"

        # Strong continuation
        if chart.momentum == "STRONG" and chart.trap_probability < 0.3:
            guidance = "HOLD_OR_TRAIL"
            note = "Structure saath de raha hai"

        return {
            "guidance": guidance,
            "note": note,
            "decision_authority": "TRADER"
        }
