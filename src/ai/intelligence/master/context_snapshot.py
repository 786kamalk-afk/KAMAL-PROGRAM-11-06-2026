"""
CONTEXT SNAPSHOT ENGINE
-----------------------
ROLE: SINGLE MARKET CONTEXT VIEW FOR MASTER AGENT

Purpose:
- Aggregate all intelligence outputs
- Create explainable market snapshot
- No decision, no scoring
"""

from dataclasses import dataclass
from typing import Dict, List


@dataclass
class MarketContextSnapshot:
    market_bias: str              # BULLISH / BEARISH / NEUTRAL / UNCLEAR
    risk_state: str               # SAFE / CAUTION / DANGER
    time_context: str             # OPEN / MID / CLOSE
    expiry_context: str           # EARLY / MID / LATE
    option_environment: str       # FAVORABLE / NEUTRAL / HOSTILE
    dominant_warnings: List[str]
    summary: str


class ContextSnapshotEngine:

    def build(
        self,
        *,
        consensus_signal: Dict,
        options_money: Dict,
        intraday_window: Dict,
        expiry_filter: Dict,
        capital_mood: Dict,
        volume_truth: Dict,
        false_breakout: Dict
    ) -> MarketContextSnapshot:

        warnings = []

        # ---------------- Risk first ----------------
        risk_state = "SAFE"
        if not capital_mood.get("can_trade", True):
            risk_state = "DANGER"
            warnings.append("Capital governor blocking trades")
        elif capital_mood.get("mood") == "DEFENSIVE":
            risk_state = "CAUTION"
            warnings.append("Capital in defensive mode")

        # ---------------- Market bias ----------------
        bias = consensus_signal.get("signal_bias", "WAIT")
        if bias == "ATTACK":
            market_bias = "DIRECTIONAL"
        elif bias == "TRACK":
            market_bias = "WATCHFUL"
        else:
            market_bias = "NEUTRAL"

        # ---------------- Option environment ----------------
        if options_money.get("edge_state") == "STRONG":
            option_env = "FAVORABLE"
        elif options_money.get("edge_state") == "WEAK":
            option_env = "HOSTILE"
            warnings.append("Option edge weak")
        else:
            option_env = "NEUTRAL"

        # ---------------- Trap awareness ----------------
        if false_breakout.get("is_false_breakout"):
            warnings.append("False breakout risk active")

        if volume_truth.get("volume_type") in ["FAKE", "HEDGE"]:
            warnings.append("Volume not trustworthy")

        summary = (
            f"Market bias {market_bias}, "
            f"risk {risk_state}, "
            f"options {option_env}"
        )

        return MarketContextSnapshot(
            market_bias=market_bias,
            risk_state=risk_state,
            time_context=intraday_window.get("window_state", "UNKNOWN"),
            expiry_context=expiry_filter.get("expiry_phase", "UNKNOWN"),
            option_environment=option_env,
            dominant_warnings=warnings,
            summary=summary
        )
