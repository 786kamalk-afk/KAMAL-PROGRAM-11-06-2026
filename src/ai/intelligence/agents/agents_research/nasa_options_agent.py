"""
NASA Options Trading Agent
Integrates structure engine and strike selection
"""

from .structure_decision_engine import StructureDecisionEngine
from .strike_selection_agent import StrikeSelectionAgent
from .nasa_options_algorithms import NASAGradeOptionsAlgorithms

class NASAGradeOptionsAgent:
    """NASA Grade Options Trading Agent"""
    
    def __init__(self):
        self.structure_engine = StructureDecisionEngine()
        self.strike_agent = StrikeSelectionAgent()
        self.algorithms = NASAGradeOptionsAlgorithms()
        self.name = "NASA Options Agent v1.0"
        print(f"INITIALIZED: {self.name}")
    
    def analyze_market(self, context):
        """Complete market analysis"""
        # 1. Get structure recommendation
        structure_result = self.structure_engine.decide_structure(context)
        
        # 2. Get strike selection
        if 'recommended_structure' not in context:
            context['recommended_structure'] = structure_result['recommended_structure']
        
        strike_result = self.strike_agent.select_strike(context)
        
        return {
            'structure': structure_result,
            'strikes': strike_result,
            'analysis_timestamp': context.get('timestamp', ''),
            'agent_version': self.name
        }
    
    def get_greeks(self, S, K, T, r, sigma):
        """Get Greeks for analysis"""
        return self.algorithms.greeks_automatic_differentiation(S, K, T, r, sigma)
    
    def run_complete_analysis(self, market_data):
        """Run complete trading analysis"""
        result = self.analyze_market(market_data)
        
        # Add quantitative analysis
        if 'price_data' in market_data:
            spot = market_data['price_data'].get('current_price', 100)
            result['quantitative_analysis'] = self.get_greeks(
                S=spot, K=spot*1.05, T=0.25, r=0.05, sigma=market_data.get('iv', 20)/100
            )
        
        return result
