"""
COMPREHENSIVE AGENTS TEST SUITE
"""
print("=== TESTING ALL AGENTS ===\n")

def run_all_tests():
    # Test 1: Check imports
    try:
        from .base_agent import BaseAgent
        from .nasa_options_algorithms import NASAOptionsAlgorithms
        from .strike_selection_agent import StrikeSelectionAgent
        from .structure_decision_engine import StructureDecisionEngine
        from .technical_agent import TechnicalAgent
        print("✅ All imports successful")
    except ImportError as e:
        print(f"❌ Import error: {e}")
        return False
    
    # Test 2: Check BaseAgent contract
    try:
        class TestAgent(BaseAgent):
            def _execute(self, ctx): 
                return {'test': 'ok', 'agent': self.name}
        
        agent = TestAgent('test')
        result = agent.run({})
        print(f"✅ BaseAgent contract working: {result}")
    except Exception as e:
        print(f"❌ BaseAgent test failed: {e}")
        return False
    
    # Test 3: Check StructureDecisionEngine decide()
    try:
        engine = StructureDecisionEngine()
        result = engine.decide({'instrument': 'TEST'})
        print(f"✅ StructureDecisionEngine.decide() working: {result.get('recommended_structure')}")
    except Exception as e:
        print(f"❌ StructureDecisionEngine test failed: {e}")
        return False
    
    # Test 4: Check all agents instantiation
    try:
        strike_agent = StrikeSelectionAgent()
        tech_agent = TechnicalAgent()
        nasa_algo = NASAOptionsAlgorithms()
        print(f"✅ All agents instantiated: {strike_agent.name}, {tech_agent.name}")
    except Exception as e:
        print(f"❌ Agent instantiation failed: {e}")
        return False
    
    # Test 5: Individual agent functionality
    try:
        # Strike Selection Agent
        strike_agent = StrikeSelectionAgent()
        equity_result = strike_agent.run({
            "segment": "EQUITY_FNO", 
            "option_chain": {"atm": 100, "strikes": []},
            "strike_step": 100
        })
        print(f"✅ StrikeSelectionAgent (EQUITY_FNO): {equity_result.get('status')}")
        
        commodity_result = strike_agent.run({
            "segment": "COMMODITY_FNO", 
            "option_chain": {"atm": 5000},
            "strike_step": 50
        })
        print(f"✅ StrikeSelectionAgent (COMMODITY_FNO): {commodity_result.get('status')}")
        
    except Exception as e:
        print(f"❌ Agent functionality test failed: {e}")
        return False
    
    print("\n=== ALL TESTS PASSED ===")
    return True

if __name__ == "__main__":
    run_all_tests()