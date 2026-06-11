from ai.intelligence.agents.technical_agent import TechnicalAgent

def test_technical_agent_no_crash():
    agent = TechnicalAgent()
    result = agent.analyze({"price_data": []})
    assert isinstance(result, dict)
