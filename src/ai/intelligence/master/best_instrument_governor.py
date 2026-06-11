class WeeklyMonthlyExpirySplit:
    def choose(self, intel: dict) -> str:
        days = intel.get("days_to_expiry", 0)
        iv = intel.get("iv_rank", 0)
        regime = intel.get("regime")

        if days <= 2:
            return "WEEKLY_SCALP"

        if days <= 5 and iv < 40 and regime == "TREND":
            return "WEEKLY_DIRECTIONAL"

        if days > 7:
            return "MONTHLY_POSITIONAL"

        return "NO_TRADE"
