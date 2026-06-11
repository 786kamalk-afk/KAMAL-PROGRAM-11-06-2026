"""
OPTIONS PROFIT EDGE DEFINER
--------------------------
ROLE: DEFINE HOW MONEY IS EXPECTED TO BE MADE

Purpose:
- Identify dominant profit mechanism
- Clarify WHERE edge comes from
- No execution, no strike selection
"""

from dataclasses import dataclass
from typing import List


@dataclass
class ProfitEdgeProfile:
    edge_type: str              # THETA / VOL_EXPANSION / DIRECTIONAL / MEAN_REVERSION / NONE
    strength: float             # 0.0 – 1.0
    holding_style: str          # SCALP / INTRADAY / SWING
    why_edge_exists: List[str]
    risk_notes: List[str]


class ProfitEdgeDefiner:

    def evaluate(
        self,
        *,
        options_money: dict,
        expiry_phase: str,
        volume_truth: dict,
        strike_migration: dict,
        intraday_window: dict
    ) -> ProfitEdgeProfile:

        reasons = []
        risks = []
        strength = 0.3
        edge = "NONE"
        style = "WAIT"

        # ---------------- THETA EDGE ----------------
        if (
            expiry_phase in ["LATE", "MID"]
            and options_money.get("theta_pressure") == "HIGH"
            and volume_truth.get("volume_type") in ["FAKE", "HEDGE"]
        ):
            edge = "THETA"
            style = "INTRADAY"
            strength = 0.7
            reasons.append("Time decay dominant, price stagnant")
            risks.append("Sudden breakout risk")

        # ---------------- VOLATILITY EXPANSION ----------------
        if (
            options_money.get("volatility_bias") == "EXPANDING"
            and strike_migration.get("migration_detected")
            and volume_truth.get("volume_type") == "REAL"
        ):
            edge = "VOL_EXPANSION"
            style = "INTRADAY"
            strength = 0.75
            reasons.append("Volatility expansion with real participation")
            risks.append("IV crush if move fails")

        # ---------------- DIRECTIONAL EDGE ----------------
        if (
            strike_migration.get("dominant_intent") == "DIRECTIONAL"
            and intraday_window.get("window_state") == "ACTIVE"
        ):
            edge = "DIRECTIONAL"
            style = "SCALP"
            strength = 0.65
            reasons.append("Directional intent + timing window")
            risks.append("Late entry risk")

        # ---------------- MEAN REVERSION ----------------
        if options_money.get("edge_state") == "WEAK":
            edge = "MEAN_REVERSION"
            style = "SCALP"
            strength = 0.5
            reasons.append("Overextension without structural support")
            risks.append("Trend continuation risk")

        if edge == "NONE":
            risks.append("No clear monetizable edge")

        return ProfitEdgeProfile(
            edge_type=edge,
            strength=round(strength, 2),
            holding_style=style,
            why_edge_exists=reasons,
            risk_notes=risks
        )
