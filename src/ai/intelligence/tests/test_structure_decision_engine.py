from ai.intelligence.agents.structure_decision_engine import StructureDecisionEngine

def test_structure_engine_safe():
    engine = StructureDecisionEngine()
    result = engine.decide({})
    assert isinstance(result, dict)
