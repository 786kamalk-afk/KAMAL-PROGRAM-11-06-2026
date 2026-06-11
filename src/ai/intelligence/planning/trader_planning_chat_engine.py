# src/ai/intelligence/planning/trader_planning_chat_engine.py

from typing import Dict, List
from datetime import datetime


class TraderPlanningChatEngine:
    """
    TRADER PLANNING CHAT ENGINE (v1.0)

    Role:
    - After-market & pre-market planning discussion
    - Align Trader ↔ System ↔ Memory
    - Generate NEXT-DAY SCENARIO PLANS (not signals)

    This engine TALKS, it does not TRADE.
    """

    VERSION = "1.0"

    def __init__(self):
        self.session_id = datetime.now().strftime("%Y%m%d_%H%M")
        self.conversation_log: List[Dict] = []

    # -------------------------------------------------
    # START PLANNING SESSION
    # -------------------------------------------------
    def start_session(
        self,
        symbol: str,
        market_snapshot: Dict,
        memory_insights: Dict,
        expiry_context: Dict
    ) -> Dict:

        intro = {
            "role": "SYSTEM",
            "message": (
                f"Planning session started for {symbol}. "
                "Objective: Prepare disciplined plan for next session. "
                "No execution, no prediction."
            )
        }

        self.conversation_log.append(intro)

        context_summary = {
            "role": "SYSTEM",
            "message": {
                "market_snapshot": market_snapshot,
                "memory_insights": memory_insights,
                "expiry_context": expiry_context
            }
        }

        self.conversation_log.append(context_summary)

        return {
            "engine": "TraderPlanningChatEngine",
            "version": self.VERSION,
            "session_id": self.session_id,
            "status": "STARTED",
            "opening_note": "Trader + AI now in planning mode"
        }

    # -------------------------------------------------
    # TRADER INPUT
    # -------------------------------------------------
    def trader_input(self, text: str) -> Dict:
        self.conversation_log.append({
            "role": "TRADER",
            "message": text
        })

        return {
            "ack": "Trader input recorded",
            "hint": "AI will respond with structure, not emotion"
        }

    # -------------------------------------------------
    # AI PLANNING RESPONSE
    # -------------------------------------------------
    def ai_response(self, system_analysis: Dict) -> Dict:
        """
        system_analysis can include:
        - rate maps
        - expiry rules
        - micro timing
        - risk posture
        """

        response = {
            "role": "AI_PLANNER",
            "message": {
                "planning_principles": [
                    "No trade without rate + time alignment",
                    "Expiry favors decay & pinning",
                    "Wait > React"
                ],
                "system_alignment": system_analysis,
                "planning_questions": [
                    "Which rate zones are acceptable tomorrow?",
                    "Which strikes are strictly forbidden?",
                    "What time windows are NO-TRADE?",
                    "What invalidates the plan?"
                ]
            }
        }

        self.conversation_log.append(response)

        return response

    # -------------------------------------------------
    # FINALIZE NEXT-DAY PLAN
    # -------------------------------------------------
    def finalize_plan(
        self,
        if_then_plan: List[Dict],
        max_trades: int = 2
    ) -> Dict:

        plan = {
            "role": "SYSTEM",
            "message": {
                "final_plan": if_then_plan,
                "discipline_rules": {
                    "max_trades": max_trades,
                    "revenge_trading": "BLOCKED",
                    "late_entry": "BLOCKED"
                },
                "note": "If conditions not met → NO TRADE IS A WIN"
            }
        }

        self.conversation_log.append(plan)

        return {
            "engine": "TraderPlanningChatEngine",
            "session_id": self.session_id,
            "status": "FINALIZED",
            "plan_locked": True
        }

    # -------------------------------------------------
    # EXPORT SESSION (FOR MEMORY)
    # -------------------------------------------------
    def export_session(self) -> Dict:
        return {
            "session_id": self.session_id,
            "timestamp": datetime.now().isoformat(),
            "conversation": self.conversation_log
        }
