from .iv_lie_detector import IVLieDetector
from .theta_acceleration import ThetaAccelerationEngine
from .crowd_pain_detector import CrowdPainDetector
from .no_trade_governor import NoTradeGovernor

class OptionsMoneyEngine:
    """
    MASTER OPTIONS MONEY INTELLIGENCE ENGINE
    LOGIC ONLY – NO DECISION
    """

    def __init__(self):
        self.iv_detector = IVLieDetector()
        self.theta_engine = ThetaAccelerationEngine()
        self.crowd_detector = CrowdPainDetector()
        self.governor = NoTradeGovernor()

    def analyze(
        self,
        spot,
        atm_strike,
        iv,
        realized_vol,
        days_to_expiry,
        recent_move_pct,
        expected_weekly_move,
        event_risk=False
    ):
        iv_data = self.iv_detector.analyze(
            iv, realized_vol, days_to_expiry, event_risk
        )

        theta_data = self.theta_engine.analyze(
            days_to_expiry, iv
        )

        crowd_data = self.crowd_detector.analyze(
            spot, atm_strike, recent_move_pct, expected_weekly_move
        )

        governor_data = self.governor.analyze(
            iv_data["iv_truth"],
            theta_data["theta_edge"],
            crowd_data["crowd_pain"]
        )

        confidence = 0.4
        if iv_data["iv_truth"] in ["OVERPRICED", "EXTREME_OVERPRICED"]:
            confidence += 0.2
        if theta_data["theta_edge"] in ["STRONG", "EXTREME"]:
            confidence += 0.2
        if crowd_data["crowd_pain"] != "NONE":
            confidence += 0.1

        confidence = min(confidence, 0.85)

        return {
            "engine": "OPTIONS_MONEY_ENGINE",
            "environment": governor_data["environment"],
            "iv_truth": iv_data,
            "theta": theta_data,
            "crowd": crowd_data,
            "risk_flags": governor_data["risk_flags"],
            "confidence": round(confidence, 2)
        }
