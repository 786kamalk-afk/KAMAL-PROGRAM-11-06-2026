"""
Confidence Calibration Engine
Converts raw signals into calibrated trader confidence (0–1)
"""

class ConfidenceCalibrationEngine:
    """
    Converts raw signals into calibrated trader confidence (0–1)
    """

    def calibrate(self, intel: dict, regime: str, history: dict) -> float:
        base = intel.get("edge_strength", 0.5)

        # regime penalty
        if regime == "CHOP":
            base *= 0.6
        elif regime == "TREND":
            base *= 1.1

        # recent performance memory
        winrate = history.get("winrate", 0.5)
        drawdown = history.get("drawdown", 0)

        base *= (0.7 + winrate)
        base *= (1 - drawdown)

        return round(min(max(base, 0.05), 0.95), 2)