"""
Explain Agent - Human-Language Explainability for AI Decisions
"""

class ExplainAgent:
    """
    Trader Co-Pilot (Groq + Local fallback)
    Provides human-language explanations for AI decisions
    """

    def __init__(self, groq_api_key=None):
        self.groq_key = groq_api_key

    def explain(self, ctx: dict, option_decision: dict, governor_reason: str) -> str:
        """
        Original explain method for backward compatibility
        """
        base = f"""
Market: {ctx.get('symbol', 'UNKNOWN')}
Trend: {ctx.get('trend', 'NEUTRAL')}
Confidence: {ctx.get('confidence', 0)}%

Decision: {option_decision.get('structure', 'NO_TRADE')}
Reason: {option_decision.get('reason', 'No reason provided')}
Governor: {governor_reason}
"""

        if not self.groq_key:
            return "[LOCAL AI]\n" + base
        return "[GROQ AI]\n" + base
    
    # 🆕 I-4: HUMAN-LANGUAGE EXPLAINABILITY (MANDATORY)
    def explain_decision(self, decision: dict, intel: dict, confidence: float) -> str:
        """
        I-4: Human-Language Explainability
        Makes AI behave like a Trader Co-Pilot, not a bot
        """
        decision_type = decision.get("decision", "NO_TRADE")
        
        if decision_type == "NO_TRADE":
            return (
                "Market me clarity nahi hai.\n"
                "Edge weak hai ya risk zyada hai.\n"
                "Isliye aaj WAIT better hai.\n"
                f"Confidence: {confidence*100:.0f}%"
            )
        
        elif decision_type == "FUTURES":
            side = decision.get("side", "UNKNOWN")
            return (
                f"Market ka bias clear hai. {side} side me trend hai.\n"
                f"Breakout valid lag raha hai.\n"
                f"Confidence: {confidence*100:.0f}%\n"
                f"Trade type: FUTURES ({side})"
            )
        
        elif decision_type == "OPTIONS":
            bias = decision.get("bias", "NEUTRAL")
            return (
                f"Options me edge mila hai.\n"
                f"{bias} ka setup clean hai.\n"
                f"Confidence: {confidence*100:.0f}%\n"
                f"Trade type: OPTIONS ({bias})"
            )
        
        else:
            return (
                f"Market ka bias clear hai.\n"
                f"Edge strong lag raha hai.\n"
                f"Confidence: {confidence*100:.0f}%\n"
                f"Trade type: {decision_type}"
            )