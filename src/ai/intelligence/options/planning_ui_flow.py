# src/ai/intelligence/options/planning_ui_flow.py

from typing import Dict, List


class PlanningUIFlow:
    """
    Guides the trader through structured next-day planning.
    Prevents random thinking.
    """

    def get_core_questions(self) -> List[Dict]:
        """
        Fixed high-quality planning questions.
        """
        return [
            {
                "step": 1,
                "question": "Kal ka expiry type kya hai? (weekly / monthly / none)",
                "key": "expiry_type"
            },
            {
                "step": 2,
                "question": "Aaj market ka dominant behavior kya tha?",
                "options": [
                    "trend_day",
                    "range_day",
                    "fake_breakout",
                    "expiry_manipulation"
                ],
                "key": "market_behavior"
            },
            {
                "step": 3,
                "question": "Kaunse strikes pe crowd sabse zyada active dikhi?",
                "key": "crowded_strikes"
            },
            {
                "step": 4,
                "question": "IV ka behavior kya tha?",
                "options": [
                    "iv_expansion",
                    "iv_crush",
                    "iv_flat",
                    "iv_lie"
                ],
                "key": "iv_behavior"
            },
            {
                "step": 5,
                "question": "Kal ka primary hypothesis kya hai?",
                "examples": [
                    "fake_upside_then_decay",
                    "range_pin",
                    "trend_continuation",
                    "event_volatility"
                ],
                "key": "primary_hypothesis"
            },
            {
                "step": 6,
                "question": "Kaunse strikes ko trap ke liye arm karna hai?",
                "key": "strike_traps"
            },
            {
                "step": 7,
                "question": "Worst case kya ho sakta hai kal?",
                "key": "risk_scenario"
            }
        ]

    def build_context(self, answers: Dict) -> Dict:
        """
        Converts trader answers into clean context
        for PlanningConversationEngine.
        """
        return {
            "expiry_type": answers.get("expiry_type"),
            "market_behavior": answers.get("market_behavior"),
            "crowded_strikes": answers.get("crowded_strikes"),
            "iv_behavior": answers.get("iv_behavior"),
            "primary_hypothesis": answers.get("primary_hypothesis"),
            "strike_traps": answers.get("strike_traps"),
            "risk_scenario": answers.get("risk_scenario"),
            "planning_quality_check": "OK"
        }
