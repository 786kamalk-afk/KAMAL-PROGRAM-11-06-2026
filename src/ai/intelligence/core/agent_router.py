from ai.intelligence.agents.technical_agent import TechnicalAgent
from ai.intelligence.agents.strike_selection_agent import StrikeSelectionAgent
from ai.intelligence.agents.structure_decision_engine import StructureDecisionEngine

class AgentRouter:
    def __init__(self):
        self.tech = TechnicalAgent()
        self.strike = StrikeSelectionAgent()
        self.structure = StructureDecisionEngine()

    def route(self, brain_out: dict, context: dict) -> dict:
        if brain_out.get("silent_mode"):
            return {"mode": "SILENT"}

        result = {}

        # Technical always runs
        result["technical"] = self.tech.run(context)

        if brain_out.get("hunt_mode"):
            result["strike"] = self.strike.run(context)
            result["structure"] = self.structure.decide(context)

        return result
