class ThetaAccelerationEngine:
    """
    Measures non-linear theta decay acceleration
    """

    def analyze(self, days_to_expiry, iv_level):
        if days_to_expiry <= 1:
            strength = "EXTREME"
            score = 0.9
        elif days_to_expiry <= 3:
            strength = "STRONG"
            score = 0.75
        elif days_to_expiry <= 7:
            strength = "MEDIUM"
            score = 0.55
        else:
            strength = "WEAK"
            score = 0.3

        if iv_level < 0.12:
            score -= 0.15  # low IV = theta less effective

        score = max(min(score, 0.9), 0.2)

        return {
            "theta_edge": strength,
            "theta_score": round(score, 2),
            "note": "Non-linear expiry-based theta"
        }
