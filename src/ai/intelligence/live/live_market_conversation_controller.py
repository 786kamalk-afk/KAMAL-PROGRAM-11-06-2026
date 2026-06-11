# src/ai/intelligence/live/live_market_conversation_controller.py

from datetime import datetime
from typing import Dict, List


class LiveMarketConversationController:
    """
    LIVE MARKET CONVERSATION CONTROLLER

    Role:
    - Convert planning intelligence into live execution support
    - Enforce gear-shift rules
    - Allow only execution-safe communication
    - Support MANUAL + AUTO alerts
    """

    VERSION = "1.0"

    # Allowed intent types in LIVE MODE
    LIVE_ALLOWED_INTENTS = {
        "CONFIRM",
        "STATUS",
        "RISK_CHECK",
        "INVALIDATE",
        "HOLD",
        "EXIT",
        "WARNING"
    }

    # Blocked intents in LIVE MODE
    LIVE_BLOCKED_INTENTS = {
        "PLAN",
        "WHY",
        "WHAT_IF",
        "NEW_STRATEGY",
        "DISCUSSION"
    }

    def __init__(self):
        self.mode = "PLANNING"   # PLANNING | LIVE
        self.session_log: List[Dict] = []
        self.active_plan = None

    # -------------------------------------------------
    # MODE CONTROL
    # -------------------------------------------------
    def switch_to_live_mode(self, locked_plan: Dict) -> Dict:
        self.mode = "LIVE"
        self.active_plan = locked_plan

        self.session_log.append({
            "time": datetime.now().isoformat(),
            "event": "MODE_SWITCH",
            "mode": "LIVE",
            "note": "Gear shifted to LIVE MARKET MODE"
        })

        return {
            "status": "LIVE_MODE_ACTIVE",
            "rule": "No new planning allowed",
            "plan_locked": True
        }

    # -------------------------------------------------
    # PROCESS INPUT (VOICE OR TEXT)
    # -------------------------------------------------
    def process_input(self, text: str, intent: str) -> Dict:
        timestamp = datetime.now().isoformat()

        # Planning mode = free
        if self.mode == "PLANNING":
            self.session_log.append({
                "time": timestamp,
                "mode": "PLANNING",
                "intent": intent,
                "text": text
            })
            return {
                "accepted": True,
                "mode": "PLANNING",
                "note": "Exploratory input allowed"
            }

        # LIVE MODE VALIDATION
        if intent in self.LIVE_BLOCKED_INTENTS:
            return {
                "accepted": False,
                "mode": "LIVE",
                "reason": "Intent blocked in live market",
                "allowed_intents": list(self.LIVE_ALLOWED_INTENTS)
            }

        if intent not in self.LIVE_ALLOWED_INTENTS:
            return {
                "accepted": False,
                "mode": "LIVE",
                "reason": "Unknown or unsafe intent"
            }

        # Accept live input
        self.session_log.append({
            "time": timestamp,
            "mode": "LIVE",
            "intent": intent,
            "text": text
        })

        return {
            "accepted": True,
            "mode": "LIVE",
            "intent": intent,
            "action": "Validated for execution intelligence"
        }

    # -------------------------------------------------
    # AUTO ALERTS (SYSTEM GENERATED)
    # -------------------------------------------------
    def auto_alert(self, alert_type: str, message: str) -> Dict:
        """
        alert_type:
        - TRAP_WARNING
        - EXPIRY_GRAVITY
        - RATE_INVALID
        - TIME_WINDOW_CLOSE
        - NO_TRADE_ZONE
        """

        alert = {
            "time": datetime.now().isoformat(),
            "mode": "LIVE",
            "alert_type": alert_type,
            "message": message
        }

        self.session_log.append(alert)

        return {
            "alert": True,
            "type": alert_type,
            "message": message
        }

    # -------------------------------------------------
    # QUICK STATUS (ONE WORD ANSWERS)
    # -------------------------------------------------
    def quick_status(self, question: str) -> Dict:
        """
        Example:
        - "valid?"
        - "trap?"
        - "hold?"
        """

        response_map = {
            "valid?": "CHECK PLAN CONDITIONS",
            "trap?": "WAIT CONFIRMATION",
            "hold?": "HOLD IF TIME ALIGNED",
            "exit?": "EXIT IF PLAN INVALIDATED"
        }

        answer = response_map.get(question.lower(), "NO COMMENT")

        self.session_log.append({
            "time": datetime.now().isoformat(),
            "question": question,
            "answer": answer
        })

        return {
            "question": question,
            "answer": answer
        }

    # -------------------------------------------------
    # EXPORT LOG FOR MEMORY
    # -------------------------------------------------
    def export_live_session(self) -> Dict:
        return {
            "mode": self.mode,
            "log": self.session_log,
            "plan_reference": self.active_plan
        }
