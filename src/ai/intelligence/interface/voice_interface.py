from ai.intelligence.runtime.ai_mode_governor import AIModeGovernor
from ai.intelligence.interface.intent_classifier import IntentClassifier


class InteractionController:
    """
    Controls VOICE + TEXT interaction
    Enforces discipline in LIVE market
    """

    def __init__(self):
        self.mode_governor = AIModeGovernor()
        self.intent_classifier = IntentClassifier()

    def process_input(self, *, input_type: str, content: str, context: dict):
        """
        input_type: VOICE / TEXT
        """
        mode = self.mode_governor.decide_mode(context["now"])
        intent = self.intent_classifier.classify(content)

        if mode == "LIVE" and intent not in ("CONFIRM", "STATUS", "WARNING"):
            return {
                "allowed": False,
                "mode": mode,
                "reason": "LIVE market: long discussion blocked"
            }

        return {
            "allowed": True,
            "mode": mode,
            "input_type": input_type,
            "intent": intent,
            "content": content
        }
