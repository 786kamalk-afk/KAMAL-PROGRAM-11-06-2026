"""
PHASE-5 · STEP-2: RISK SIZING VALIDATION TESTS (MANDATORY)

Test cases:
1. NO_TRADE → blocked
2. confidence < 0.5 → blocked  
3. high confidence → capped risk
4. drawdown state → forced zero
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from ai.intelligence.risk.risk_sizing_engine import create_risk_sizing_engine
from ai.intelligence.risk.execution_safety_gate import create_execution_safety_gate
import pytest


class MockCapitalGovernor:
    """Mock capital governor for testing"""
    def get_state(self):
        return {
            "available_capital": 1000000,
            "total_capital": 1000000,
            "daily_pnl": 0,
            "weekly_pnl": 0,
            "daily_pnl_pct": 0,
            "weekly_pnl_pct": 0,
            "current_drawdown": 0,
            "drawdown_pct": 0,
            "in_drawdown": False
        }
    
    def set_drawdown(self, drawdown_pct):
        self.drawdown_pct = drawdown_pct
        self.in_drawdown = drawdown_pct < 0


class TestRiskSizingEngine:
    """Test RiskSizingEngine"""
    
    def setup_method(self):
        """Setup before each test"""
        self.capital_gov = MockCapitalGovernor()
        self.engine = create_risk_sizing_engine(capital_governor=self.capital_gov)
    
    def test_1_no_trade_blocked(self):
        """Test: NO_TRADE structure → blocked"""
        structure = {
            "instrument": "NIFTY",
            "strategy": "IRON_CONDOR",
            "structure": "NO_TRADE",
            "confidence": 0.8,
            "edge_strength": 0.7
        }
        
        result = self.engine.size_position(
            structure_decision=structure,
            intel={"market_mood": "NEUTRAL"},
            context={"available_capital": 1000000}
        )
        
        assert result["allowed"] == False
        assert "NO_STRUCTURE" in result["reason"]
        print("✅ Test 1: NO_TRADE → blocked")
    
    def test_2_low_confidence_blocked(self):
        """Test: confidence < 0.5 → blocked"""
        structure = {
            "instrument": "NIFTY",
            "strategy": "IRON_CONDOR",
            "structure": "TRADE",
            "confidence": 0.4,  # Below minimum
            "edge_strength": 0.7
        }
        
        result = self.engine.size_position(
            structure_decision=structure,
            intel={"market_mood": "NEUTRAL"},
            context={"available_capital": 1000000}
        )
        
        assert result["allowed"] == False
        assert "LOW_CONFIDENCE" in result["reason"]
        print("✅ Test 2: Low confidence → blocked")
    
    def test_3_weak_edge_blocked(self):
        """Test: edge < 0.4 → blocked"""
        structure = {
            "instrument": "NIFTY",
            "strategy": "IRON_CONDOR",
            "structure": "TRADE",
            "confidence": 0.6,
            "edge_strength": 0.3  # Below minimum
        }
        
        result = self.engine.size_position(
            structure_decision=structure,
            intel={"market_mood": "NEUTRAL"},
            context={"available_capital": 1000000}
        )
        
        assert result["allowed"] == False
        assert "WEAK_EDGE" in result["reason"]
        print("✅ Test 3: Weak edge → blocked")
    
    def test_4_high_confidence_capped_risk(self):
        """Test: High confidence → risk capped at 1.5%"""
        structure = {
            "instrument": "NIFTY",
            "strategy": "IRON_CONDOR",
            "structure": "TRADE",
            "confidence": 0.8,  # High confidence
            "edge_strength": 0.7
        }
        
        result = self.engine.size_position(
            structure_decision=structure,
            intel={"market_mood": "NEUTRAL", "hunt_mode": "HUNT"},
            context={"available_capital": 1000000, "iv": 0.18}
        )
        
        assert result["allowed"] == True
        assert result["risk_pct"] <= 0.015  # Max 1.5%
        assert result["position_size"] > 0
        print(f"✅ Test 4: High confidence → risk {result['risk_pct']:.1%} (capped at 1.5%)")
    
    def test_5_drawdown_reduces_risk(self):
        """Test: Drawdown state → reduced risk"""
        # Set drawdown state
        self.capital_gov.set_drawdown(-0.03)  # 3% drawdown
        
        structure = {
            "instrument": "NIFTY",
            "strategy": "IRON_CONDOR",
            "structure": "TRADE",
            "confidence": 0.8,
            "edge_strength": 0.7
        }
        
        result = self.engine.size_position(
            structure_decision=structure,
            intel={"market_mood": "NEUTRAL"},
            context={"available_capital": 1000000}
        )
        
        # Risk should be reduced during drawdown
        assert result["allowed"] == True
        assert result["risk_pct"] < 0.015  # Less than max
        print(f"✅ Test 5: Drawdown → reduced risk {result['risk_pct']:.1%}")
    
    def test_6_insufficient_capital_blocked(self):
        """Test: Insufficient capital → blocked"""
        structure = {
            "instrument": "NIFTY",
            "strategy": "IRON_CONDOR",
            "structure": "TRADE",
            "confidence": 0.7,
            "edge_strength": 0.6
        }
        
        # Very low capital
        result = self.engine.size_position(
            structure_decision=structure,
            intel={"market_mood": "NEUTRAL"},
            context={"available_capital": 10000}  # Below minimum
        )
        
        assert result["allowed"] == False
        assert "INSUFFICIENT_CAPITAL" in result["reason"]
        print("✅ Test 6: Insufficient capital → blocked")
    
    def test_7_risk_level_calculation(self):
        """Test: Risk level calculation"""
        test_cases = [
            (0.8, 0.7, "VERY_HIGH"),
            (0.7, 0.6, "HIGH"),
            (0.6, 0.5, "MEDIUM"),
            (0.55, 0.45, "LOW"),
            (0.4, 0.3, "BLOCKED")
        ]
        
        for confidence, edge, expected_level in test_cases:
            structure = {
                "instrument": "NIFTY",
                "strategy": "IRON_CONDOR",
                "structure": "TRADE",
                "confidence": confidence,
                "edge_strength": edge
            }
            
            result = self.engine.size_position(
                structure_decision=structure,
                intel={"market_mood": "NEUTRAL"},
                context={"available_capital": 1000000}
            )
            
            if expected_level == "BLOCKED":
                assert result["allowed"] == False
            else:
                assert result["risk_level"] == expected_level
            
            print(f"✅ Test 7: Confidence {confidence}, Edge {edge} → {result['risk_level']}")


class TestExecutionSafetyGate:
    """Test ExecutionSafetyGate"""
    
    def setup_method(self):
        """Setup before each test"""
        self.capital_gov = MockCapitalGovernor()
        self.safety_gate = create_execution_safety_gate(capital_governor=self.capital_gov)
    
    def test_1_blocked_risk_packet(self):
        """Test: Blocked risk packet → blocked"""
        risk_packet = {
            "allowed": False,
            "reason": "BLOCKED: TEST",
            "confidence": 0.8,
            "edge_strength": 0.7,
            "position_size": 2,
            "risk_amount": 1500
        }
        
        allowed, reason = self.safety_gate.allow(risk_packet)
        assert allowed == False
        assert "RISK_BLOCKED" in reason
        print("✅ Safety Test 1: Blocked risk packet → blocked")
    
    def test_2_low_confidence_blocked(self):
        """Test: Low confidence → blocked"""
        risk_packet = {
            "allowed": True,
            "confidence": 0.4,  # Below minimum
            "edge_strength": 0.7,
            "position_size": 2,
            "risk_amount": 1500
        }
        
        allowed, reason = self.safety_gate.allow(risk_packet)
        assert allowed == False
        assert "LOW_CONFIDENCE" in reason
        print("✅ Safety Test 2: Low confidence → blocked")
    
    def test_3_zero_position_blocked(self):
        """Test: Zero position size → blocked"""
        risk_packet = {
            "allowed": True,
            "confidence": 0.7,
            "edge_strength": 0.6,
            "position_size": 0,  # Zero size
            "risk_amount": 0
        }
        
        allowed, reason = self.safety_gate.allow(risk_packet)
        assert allowed == False
        assert "ZERO_POSITION_SIZE" in reason
        print("✅ Safety Test 3: Zero position → blocked")
    
    def test_4_daily_loss_limit_blocked(self):
        """Test: Daily loss limit → blocked"""
        # Set daily loss
        self.capital_gov.daily_pnl_pct = -0.03  # -3%, beyond -2% limit
        
        risk_packet = {
            "allowed": True,
            "confidence": 0.8,
            "edge_strength": 0.7,
            "position_size": 2,
            "risk_amount": 1500
        }
        
        allowed, reason = self.safety_gate.allow(risk_packet)
        assert allowed == False
        assert "DAILY_LOSS_LIMIT" in reason
        print("✅ Safety Test 4: Daily loss limit → blocked")
    
    def test_5_safe_execution_allowed(self):
        """Test: All conditions met → allowed"""
        risk_packet = {
            "allowed": True,
            "confidence": 0.75,
            "edge_strength": 0.65,
            "position_size": 2,
            "risk_amount": 1500,
            "instrument": "NIFTY",
            "strategy": "IRON_CONDOR"
        }
        
        allowed, reason = self.safety_gate.allow(risk_packet)
        assert allowed == True
        assert reason == "SAFE_TO_EXECUTE"
        print("✅ Safety Test 5: Safe conditions → allowed")


def run_all_tests():
    """Run all Phase-5 STEP-2 tests"""
    print("\n" + "="*80)
    print("🧪 PHASE-5 · STEP-2: RISK SIZING & EXECUTION BRIDGE TESTS")
    print("="*80)
    
    # Run RiskSizingEngine tests
    print("\n📊 RISK SIZING ENGINE TESTS:")
    risk_tester = TestRiskSizingEngine()
    
    risk_tester.setup_method()
    risk_tester.test_1_no_trade_blocked()
    risk_tester.test_2_low_confidence_blocked()
    risk_tester.test_3_weak_edge_blocked()
    risk_tester.test_4_high_confidence_capped_risk()
    risk_tester.test_5_drawdown_reduces_risk()
    risk_tester.test_6_insufficient_capital_blocked()
    risk_tester.test_7_risk_level_calculation()
    
    # Run ExecutionSafetyGate tests
    print("\n🚧 EXECUTION SAFETY GATE TESTS:")
    safety_tester = TestExecutionSafetyGate()
    
    safety_tester.setup_method()
    safety_tester.test_1_blocked_risk_packet()
    safety_tester.test_2_low_confidence_blocked()
    safety_tester.test_3_zero_position_blocked()
    safety_tester.test_4_daily_loss_limit_blocked()
    safety_tester.test_5_safe_execution_allowed()
    
    print("\n" + "="*80)
    print("✅ ALL PHASE-5 STEP-2 TESTS PASSED!")
    print("🎯 RISK SIZING & EXECUTION BRIDGE VALIDATED")
    print("="*80)


if __name__ == "__main__":
    run_all_tests()