import numpy as np

class IVLieDetector:
    """
    Detects whether implied volatility is lying vs realized behaviour
    """

    def analyze(self, iv, realized_vol, days_to_expiry, event_risk=False):
        gap = iv - realized_vol

        if event_risk:
            return {
                "iv_truth": "EVENT_PREMIUM",
                "iv_gap": round(gap, 3),
                "note": "Event-based IV, crush possible"
            }

        if gap > 0.05:
            truth = "OVERPRICED"
        elif gap < -0.03:
            truth = "UNDERPRICED"
        else:
            truth = "FAIR"

        if days_to_expiry <= 2 and truth == "OVERPRICED":
            truth = "EXTREME_OVERPRICED"

        return {
            "iv_truth": truth,
            "iv_gap": round(gap, 3),
            "note": "IV vs realized gap logic"
        }
