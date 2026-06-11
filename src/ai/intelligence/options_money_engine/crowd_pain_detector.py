import numpy as np

class CrowdPainDetector:
    """
    Detects strike zones where crowd is trapped
    """

    def analyze(self, spot, atm_strike, recent_move_pct, expected_weekly_move):
        pain = "NONE"

        deviation = abs(spot - atm_strike) / atm_strike * 100

        if deviation < expected_weekly_move * 0.6:
            pain = "ATM_PINNING"

        if recent_move_pct > expected_weekly_move * 1.3:
            pain = "BREAKOUT_TRAP"

        return {
            "crowd_pain": pain,
            "deviation_pct": round(deviation, 2),
            "note": "Retail positioning inference"
        }
