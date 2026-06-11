"""
STRATEGY REJECTION EXPLAINER
---------------------------
ROLE: WHY A STRATEGY IS NOT ALLOWED

Purpose:
- Explain rejection reasons clearly
- Prevent confusion in master & research
"""

from typing import Dict, List


class StrategyRejectionExplainer:

    def explain(
        self,
        *,
        expiry_filter: Dict,
        capital_mood: Dict,
        false_breakout: Dict,
        volume_truth: Dict,
        strike_migration: Dict
    ) -> List[str]:

        reasons = []

        if not expiry_filter.get("allowed", True):
            reasons.append("Strategy not allowed for current expiry phase")

        if not capital_mood.get("can_trade", True):
            reasons.append("Capital protection active (trade blocked)")

        if false_breakout.get("is_false_breakout"):
            reasons.append("False breakout / stop-hunt risk detected")

        if volume_truth.get("volume_type") in ["FAKE", "HEDGE"]:
            reasons.append("Volume lacks conviction")

        if strike_migration.get("confidence", 0) < 0.5:
            reasons.append("Strike migration not convincing")

        if not reasons:
            reasons.append("No structural rejection detected")

        return reasons
