# src/ai/intelligence/options/market_intent_engine.py

from datetime import time
from typing import Dict, List, Optional


class MarketIntentEngine:
    """
    EXPERIENCE-TUNED MARKET INTENT ENGINE (v1.1)

    Purpose:
    - Decide whether market is in GIVE / TAKE / NEUTRAL mood
    - Conservative, rare-but-deadly classification
    - NO execution, NO sizing, NO strike decisions
    """

    VERSION = "1.1-TUNED"

    def __init__(self):
        self.intent = "NEUTRAL"
        self.confidence = 0.0
        self.reasons: List[str] = []

    def evaluate(
        self,
        planning_hypothesis: Optional[str],
        open_price_action: Dict,
        volume_signals: Dict,
        iv_behavior: Dict,
        current_time: Optional[time] = None
    ) -> Dict:

        self.intent = "NEUTRAL"
        self.confidence = 0.0
        self.reasons.clear()

        current_time = current_time or time(9, 30)
        score = 0.0

        # =====================================================
        # 1) PLANNING ALIGNMENT (HIGH WEIGHT)
        # =====================================================
        if planning_hypothesis:
            if open_price_action.get("matches_hypothesis"):
                score += 0.30
                self.reasons.append("Open aligned with prior planning (high confidence)")
            else:
                score -= 0.25
                self.reasons.append("Open violated prior planning (capital protection)")

        # =====================================================
        # 2) VOLUME TRUTH (AGGRESSIVE FALSE BREAKOUT LOGIC)
        # =====================================================
        if volume_signals.get("false_breakout"):
            score += 0.35
            self.reasons.append("False breakout confirmed (crowd trapped)")
        elif volume_signals.get("trend_confirmation"):
            score -= 0.30
            self.reasons.append("Real trend with volume (options risk high)")

        # =====================================================
        # 3) IV BEHAVIOR (STRONG GOVERNOR)
        # =====================================================
        if iv_behavior.get("iv_lie"):
            score += 0.30
            self.reasons.append("IV lie detected (premium seller edge)")
        elif iv_behavior.get("iv_expansion"):
            score -= 0.30
            self.reasons.append("IV expansion (stay defensive)")

        # =====================================================
        # 4) TIME-OF-DAY STRICTNESS
        # =====================================================
        if current_time < time(9, 30):
            score *= 0.70
            self.reasons.append("9:15–9:30: observation phase (confidence reduced)")
        elif current_time < time(10, 0):
            score *= 0.85
            self.reasons.append("9:30–10:00: mixed intent zone")
        else:
            self.reasons.append("Post 10:15: intent clarity window")

        # =====================================================
        # 5) FINAL CLASSIFICATION (CONSERVATIVE)
        # =====================================================
        if score >= 0.45:
            self.intent = "GIVE"
        elif score <= -0.35:
            self.intent = "TAKE"
        else:
            self.intent = "NEUTRAL"

        self.confidence = min(max(abs(score), 0.0), 1.0)

        return {
            "engine": "MarketIntentEngine",
            "version": self.VERSION,
            "market_intent": self.intent,
            "confidence": round(self.confidence, 2),
            "score": round(score, 2),
            "reasons": self.reasons
        }
