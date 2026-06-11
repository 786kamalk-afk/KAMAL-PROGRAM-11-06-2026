# src/ai/intelligence/ai_orchestrator/ai_response_validator.py

class AIResponseValidator:
    """
    PREVENTS AI FROM BECOMING TRADER
    """

    BLOCKED_WORDS = ["BUY", "SELL", "ENTRY", "EXIT", "TARGET", "STOPLOSS"]

    def validate(self, response: dict, mode: str) -> dict:
        text_blob = str(response).upper()

        for word in self.BLOCKED_WORDS:
            if word in text_blob:
                response["blocked"] = True
                response["reason"] = f"Forbidden trading word detected: {word}"
                response["safe"] = False
                return response

        response["safe"] = True
        response["mode"] = mode
        return response
