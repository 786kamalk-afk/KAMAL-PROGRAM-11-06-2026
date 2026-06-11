from ai.intelligence.agents.strike_selection_agent import StrikeSelectionAgent

def test_strike_selection_safe():
    agent = StrikeSelectionAgent()

    context = {
        "option_chain": {
            "atm": 20000,
            "strikes": [
                {"strike": 20000, "type": "CE", "oi": 80000, "volume": 20000, "iv": 25},
                {"strike": 20100, "type": "PE", "oi": 2000, "volume": 500, "iv": 90}
            ]
        }
    }

    result = agent.analyze(context)
    assert isinstance(result, dict)
    assert "status" in result
