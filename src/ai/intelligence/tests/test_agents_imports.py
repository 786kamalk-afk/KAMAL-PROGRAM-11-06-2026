def test_agents_imports():
    from ai.intelligence.agents.base_agent import BaseAgent
    from ai.intelligence.agents.technical_agent import TechnicalAgent
    from ai.intelligence.agents.strike_selection_agent import StrikeSelectionAgent
    from ai.intelligence.agents.structure_decision_engine import StructureDecisionEngine
    from ai.intelligence.agents.nasa_options_algorithms import NASAOptionsAlgorithms

    assert BaseAgent is not None
    assert TechnicalAgent is not None
    assert StrikeSelectionAgent is not None
    assert StructureDecisionEngine is not None
    assert NASAOptionsAlgorithms is not None
