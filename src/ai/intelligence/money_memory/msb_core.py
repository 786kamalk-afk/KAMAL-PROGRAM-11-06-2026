# src/ai/intelligence/money_strategy_brain/msb_core.py

from enum import Enum
from dataclasses import dataclass
from typing import Dict, Any
import datetime


# =========================
# ENUMS
# =========================

class EdgeType(Enum):
    NO_EDGE = "NO_EDGE"
    DIRECTIONAL_EDGE = "DIRECTIONAL_EDGE"
    THETA_EDGE = "THETA_EDGE"
    VOLATILITY_EDGE = "VOLATILITY_EDGE"
    MEAN_REVERSION_EDGE = "MEAN_REVERSION_EDGE"


class MarketRegime(Enum):
    TRENDING = "TRENDING"
    RANGE = "RANGE"
    HIGH_VOL = "HIGH_VOL"
    LOW_VOL = "LOW_VOL"
    CHAOTIC = "CHAOTIC"


# =========================
# RESULT OBJECT
# =========================

@dataclass
class EdgeDecision:
    edge: EdgeType
    confidence: float          # 0.0 → 1.0
    regime: MarketRegime
    segment: str               # INDEX / COMMODITY / EQUITY
    reason: str
    timestamp: datetime.datetime


# =========================
# MONEY STRATEGY BRAIN
# =========================

class MoneyStrategyBrain:
    """
    STEP-1 CORE BRAIN
    -----------------
    Sirf ye decide karta hai:
    → Paisa banane ka mauka hai ya nahi
    """

    def __init__(self):
        self.version = "MSB_v1.0_MASTER"
        self.min_confidence_required = 0.65

    # =========================
    # MAIN ENTRY POINT
    # =========================

    def evaluate(self, context: Dict[str, Any]) -> EdgeDecision:
        """
        context expected keys:
        - segment
        - trend_strength (0-1)
        - support_distance (%)
        - resistance_distance (%)
        - iv
        - realized_vol
        - vix
        - event_risk (bool)
        - regime_hint
        """

        regime = self._detect_regime(context)
        edge, confidence, reason = self._detect_edge(context, regime)

        # Capital protection rule
        if confidence < self.min_confidence_required:
            return self._silent_decision(context, regime, reason)

        return EdgeDecision(
            edge=edge,
            confidence=round(confidence, 2),
            regime=regime,
            segment=context.get("segment", "UNKNOWN"),
            reason=reason,
            timestamp=datetime.datetime.now()
        )

    # =========================
    # REGIME DETECTION
    # =========================

    def _detect_regime(self, ctx: Dict[str, Any]) -> MarketRegime:
        iv = ctx.get("iv", 0)
        rv = ctx.get("realized_vol", 0)
        trend = ctx.get("trend_strength", 0)

        if iv > rv * 1.4:
            return MarketRegime.HIGH_VOL
        if iv < rv * 0.8:
            return MarketRegime.LOW_VOL
        if trend > 0.65:
            return MarketRegime.TRENDING
        if trend < 0.35:
            return MarketRegime.RANGE
        return MarketRegime.CHAOTIC

    # =========================
    # EDGE DETECTION
    # =========================

    def _detect_edge(self, ctx: Dict[str, Any], regime: MarketRegime):
        trend = ctx.get("trend_strength", 0)
        iv = ctx.get("iv", 0)
        rv = ctx.get("realized_vol", 0)
        support_dist = ctx.get("support_distance", 100)
        resistance_dist = ctx.get("resistance_distance", 100)
        event_risk = ctx.get("event_risk", False)

        # 1️⃣ EVENT / VOLATILITY EDGE
        if event_risk and iv > rv * 1.3:
            return (
                EdgeType.VOLATILITY_EDGE,
                0.75,
                "Event ahead + IV expansion → volatility play possible"
            )

        # 2️⃣ DIRECTIONAL EDGE
        if regime == MarketRegime.TRENDING and trend > 0.7:
            return (
                EdgeType.DIRECTIONAL_EDGE,
                0.78,
                "Strong trend detected → directional momentum edge"
            )

        # 3️⃣ MEAN REVERSION EDGE
        if support_dist < 0.4 or resistance_dist < 0.4:
            return (
                EdgeType.MEAN_REVERSION_EDGE,
                0.72,
                "Price near extreme zone → mean reversion possible"
            )

        # 4️⃣ THETA EDGE
        if regime == MarketRegime.RANGE and iv > rv:
            return (
                EdgeType.THETA_EDGE,
                0.70,
                "Range market + IV premium → theta decay edge"
            )

        # 5️⃣ NO EDGE
        return (
            EdgeType.NO_EDGE,
            0.40,
            "No structural, volatility or directional edge"
        )

    # =========================
    # SILENCE MODE
    # =========================

    def _silent_decision(self, ctx, regime, reason):
        return EdgeDecision(
            edge=EdgeType.NO_EDGE,
            confidence=0.0,
            regime=regime,
            segment=ctx.get("segment", "UNKNOWN"),
            reason=f"SILENT MODE: {reason}",
            timestamp=datetime.datetime.now()
        )
