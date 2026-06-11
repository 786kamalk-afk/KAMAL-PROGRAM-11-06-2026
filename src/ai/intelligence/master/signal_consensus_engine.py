"""
MASTER SIGNAL CONSENSUS ENGINE
------------------------------
ROLE: MULTI-INTELLIGENCE FUSION (NO DECISIONS)

Purpose:
- Fuse all option & risk intelligence
- Produce signal-quality score
- Resolve conflicts & flag uncertainty
"""

from dataclasses import dataclass
from typing import Dict, List


# ===================== OUTPUT =====================

@dataclass
class ConsensusSignal:
    signal_bias: str              # ATTACK / TRACK / WAIT
    signal_quality: float         # 0.0 – 100.0
    confidence: float             # 0.0 – 1.0
    agreement_level: float        # % engines aligned
    risk_state: str               # SAFE / CAUTION / DANGER
    conflicts: List[str]
    notes: List[str]


# ===================== CORE ENGINE =====================

class MasterSignalConsensusEngine:

    def evaluate(
        self,
        *,
        options_money: Dict,
        expiry_gravity: Dict,
        intraday_window: Dict,
        expiry_filter: Dict,
        strike_migration: Dict,
        false_breakout: Dict,
        volume_truth: Dict,
        capital_mood: Dict,
        trade_lifecycle: Dict
    ) -> ConsensusSignal:
        """
        Each input is output of a dedicated intelligence module.
        No raw market data here.
        """

        score = 50.0
        confidence = 0.4
        agreements = 0
        conflicts = []
        notes = []

        engines = 9
        alignments = 0

        # -------------------------------------------------
        # 1. CAPITAL & RISK FIRST (NON-NEGOTIABLE)
        # -------------------------------------------------
        if not capital_mood.get("can_trade", True):
            return ConsensusSignal(
                signal_bias="WAIT",
                signal_quality=10.0,
                confidence=0.9,
                agreement_level=100.0,
                risk_state="DANGER",
                conflicts=[],
                notes=["Capital governor blocked trading"]
            )

        if capital_mood.get("mood") == "DEFENSIVE":
            score -= 15
            notes.append("Capital defensive")

        # -------------------------------------------------
        # 2. OPTIONS MONEY BRAIN
        # -------------------------------------------------
        if options_money.get("edge_state") == "STRONG":
            score += 20
            alignments += 1
        elif options_money.get("edge_state") == "WEAK":
            score -= 15
            conflicts.append("Options edge weak")

        # -------------------------------------------------
        # 3. EXPIRY STRIKE GRAVITY
        # -------------------------------------------------
        if expiry_gravity.get("gravity_bias") == "SUPPORTIVE":
            score += 10
            alignments += 1
        else:
            conflicts.append("Strike gravity unsupportive")

        # -------------------------------------------------
        # 4. INTRADAY MICRO WINDOW
        # -------------------------------------------------
        if intraday_window.get("window_state") == "ACTIVE":
            score += 10
            alignments += 1
        else:
            notes.append("Sub-optimal time window")

        # -------------------------------------------------
        # 5. EXPIRY STRATEGY FILTER
        # -------------------------------------------------
        if not expiry_filter.get("allowed", True):
            score -= 20
            conflicts.append("Strategy disallowed for expiry")

        # -------------------------------------------------
        # 6. STRIKE MIGRATION
        # -------------------------------------------------
        if strike_migration.get("migration_detected"):
            score += 10
            alignments += 1

        # -------------------------------------------------
        # 7. FALSE BREAKOUT CHECK
        # -------------------------------------------------
        if false_breakout.get("is_false_breakout"):
            score -= 25
            conflicts.append("False breakout risk")

        # -------------------------------------------------
        # 8. VOLUME TRUTH
        # -------------------------------------------------
        if volume_truth.get("volume_type") == "REAL":
            score += 15
            alignments += 1
        elif volume_truth.get("volume_type") in ["FAKE", "HEDGE"]:
            score -= 10
            conflicts.append("Volume not supportive")

        # -------------------------------------------------
        # 9. TRADE LIFECYCLE (IF ACTIVE)
        # -------------------------------------------------
        if trade_lifecycle.get("exit_risk_high"):
            score -= 20
            conflicts.append("Lifecycle exit risk high")

        # -------------------------------------------------
        # FINAL CALCULATIONS
        # -------------------------------------------------
        score = max(0, min(score, 100))
        agreement = (alignments / engines) * 100

        if score >= 70:
            bias = "ATTACK"
            risk_state = "SAFE"
            confidence += 0.3
        elif score >= 45:
            bias = "TRACK"
            risk_state = "CAUTION"
            confidence += 0.15
        else:
            bias = "WAIT"
            risk_state = "DANGER"

        confidence = min(confidence, 0.95)

        return ConsensusSignal(
            signal_bias=bias,
            signal_quality=round(score, 1),
            confidence=round(confidence, 2),
            agreement_level=round(agreement, 1),
            risk_state=risk_state,
            conflicts=conflicts,
            notes=notes
        )
