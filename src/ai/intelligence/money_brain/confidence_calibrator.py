class ConfidenceCalibrator:
    """
    Master confidence normalizer.
    Converts raw AI confidence into trade-safe confidence.
    """

    def calibrate(self, raw_confidence: float) -> float:
        if raw_confidence is None:
            return 0.0
        return round(min(max(raw_confidence, 0.0), 1.0), 3)
