# src/ai/intelligence/options/planning_outcome_evaluator.py

from typing import Dict


class PlanningOutcomeEvaluator:
    """
    Evaluates how accurate the planning was vs market reality.
    """

    def evaluate(
        self,
        planned_hypothesis: str,
        actual_market_behavior: str,
        strikes_triggered: bool,
        pnl: float
    ) -> Dict:
        """
        Pure evaluation. No judgement, no emotion.
        """

        accuracy = planned_hypothesis == actual_market_behavior

        if strikes_triggered and pnl > 0:
            outcome = "SUCCESS"
        elif strikes_triggered and pnl <= 0:
            outcome = "EXECUTION_LOSS"
        elif not strikes_triggered and accuracy:
            outcome = "MISSED_OPPORTUNITY"
        else:
            outcome = "WRONG_HYPOTHESIS"

        return {
            "planned_hypothesis": planned_hypothesis,
            "actual_market_behavior": actual_market_behavior,
            "accuracy": accuracy,
            "strikes_triggered": strikes_triggered,
            "pnl": pnl,
            "outcome": outcome,
            "learning_note": self._learning_note(outcome)
        }

    def _learning_note(self, outcome: str) -> str:
        notes = {
            "SUCCESS": "Planning and execution aligned. Repeat pattern.",
            "EXECUTION_LOSS": "Idea correct, execution or timing needs refinement.",
            "MISSED_OPPORTUNITY": "Trust planning more; entry discipline issue.",
            "WRONG_HYPOTHESIS": "Market read incorrect. Revisit assumptions."
        }
        return notes.get(outcome, "Review manually.")
