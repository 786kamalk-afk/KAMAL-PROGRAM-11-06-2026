from datetime import time


class ExpiryDayIntelligence:
    """
    EXPIRY DAY BEHAVIOUR ENGINE (INDIAN MARKET)

    Decodes:
    - Morning fake moves
    - ATM pinning
    - Theta harvest windows
    - Late gamma risk
    """

    def analyze(
        self,
        current_time,        # datetime.time
        spot,
        atm_strike,
        iv,
        days_to_expiry,
        intraday_move_pct
    ):
        result = {
            "is_expiry_day": False,
            "expiry_phase": "NORMAL",
            "theta_window": None,
            "gamma_risk": "LOW",
            "pinning_probability": 0.0,
            "danger_zone": False,
            "notes": []
        }

        # ---- BASIC CHECK ----
        if days_to_expiry > 0:
            return result

        result["is_expiry_day"] = True

        # ---- TIME PHASE LOGIC (INDIA SPECIFIC) ----
        if current_time < time(10, 30):
            result["expiry_phase"] = "OPENING_NOISE"
            result["notes"].append("Retail trap moves common")
            result["gamma_risk"] = "MEDIUM"

        elif time(10, 30) <= current_time < time(13, 30):
            result["expiry_phase"] = "THETA_EXTRACTION"
            result["theta_window"] = "10:30–13:30"
            result["gamma_risk"] = "LOW"

        elif time(13, 30) <= current_time < time(14, 45):
            result["expiry_phase"] = "PINNING_ZONE"
            result["gamma_risk"] = "MEDIUM"

        else:
            result["expiry_phase"] = "GAMMA_RISK_ZONE"
            result["gamma_risk"] = "HIGH"
            result["danger_zone"] = True
            result["notes"].append("Last hour whipsaw risk")

        # ---- ATM PINNING LOGIC ----
        distance_pct = abs(spot - atm_strike) / atm_strike * 100

        if distance_pct < 0.25:
            result["pinning_probability"] = 0.75
        elif distance_pct < 0.5:
            result["pinning_probability"] = 0.5
        else:
            result["pinning_probability"] = 0.25

        # ---- INTRADAY MOVE FILTER ----
        if intraday_move_pct > 1.2:
            result["notes"].append("Large move already done")
            result["pinning_probability"] *= 0.6
            result["gamma_risk"] = "HIGH"

        # ---- IV BEHAVIOUR ----
        if iv < 0.12:
            result["notes"].append("Low IV: theta weak")
        elif iv > 0.25:
            result["notes"].append("High IV: sudden spike risk")

        return result
