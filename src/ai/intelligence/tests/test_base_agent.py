from ai.intelligence.agents.technical_agent import TechnicalAgent

def test_base_agent_analyze():
    agent = TechnicalAgent()
    result = agent.analyze({"price": 100})
    assert "signal" in result or "output" in result
