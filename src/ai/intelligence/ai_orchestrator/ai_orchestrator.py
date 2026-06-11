from ai.intelligence.ai_orchestrator.groq_fast_reasoner import GroqFastReasoner
from ai.intelligence.options.planning_conversation_engine import PlanningConversationEngine
from ai.intelligence.ai_orchestrator.ai_response_validator import AIResponseValidator


class AIIntelligenceOrchestrator:
    """
    MASTER AI ORCHESTRATOR

    - Routes queries to correct AI
    - Groq = lightning fast reasoning (LIVE)
    - PlanningConversationEngine = deep planning (PRE / POST market)
    - Prevents decision authority leak
    """

    def __init__(self):
        self.groq = GroqFastReasoner()
        # ✅ Fix: Pass LLM adapter as required by PlanningConversationEngine
        self.planner = PlanningConversationEngine(llm_adapter=self.groq)
        self.validator = AIResponseValidator()

    def query(self, *, mode: str, prompt: str, context: dict) -> dict:
        """
        mode:
        - PLANNING
        - LIVE
        """
        if mode == "LIVE":
            raw = self.groq.reason(prompt, context)
        else:
            raw = self.planner.plan(prompt, context)

        return self.validator.validate(raw, mode)
