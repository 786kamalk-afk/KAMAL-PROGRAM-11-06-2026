"""
PHASE-5 STEP-2: RISK → EXECUTION WIRING TEST (FINAL)
"""

import pytest
from datetime import time
from ai.intelligence.risk.risk_sizing_engine import RiskSizingEngine
from ai.intelligence.risk.execution_safety_gate import ExecutionSafetyGate

# Mock PortfolioManager for testing
class MockPortfolioManager:
    def __init__(self, capital=100000):
        self._capital = capital
        self._positions = []
        self._drawdown = 0.0
    
    def available_capital(self):
        return self._capital
    
    def drawdown_exceeded(self):
        return self._drawdown > 0.05  # 5% drawdown limit
    
    def get_state(self):
        return {
            "available_capital": self._capital,
            "positions_count": len(self._positions),
            "drawdown": self._drawdown
        }


def test_risk_execution_pipeline():
    """
    End-to-end test: Risk Sizing → Execution Safety
    """
    # ---- Mock intel (from Step-1 output)
    intel = {
        "technical_bias": "NEUTRAL",
        "preferred_play": "NO_TRADE",
        "hunt_mode": "SILENT",
        "edge_strength": 0.72,
        "market_mood": "NEUTRAL"
    }

    # ---- Mock context (normalized dict ONLY)
    context = {
        "symbol": "CRUDEOIL",
        "instrument_type": "COMMODITY_FUTURES",
        "spot": 7200.0,
        "stop_loss": 7150.0,
        "confidence": 0.72,
        "market_time": time(11, 30),
        "regime": "NORMAL",
        "lot_value": 100  # ₹100 per point
    }

    # Create components
    portfolio = MockPortfolioManager(capital=100000)
    risk_engine = RiskSizingEngine(portfolio_manager=portfolio)
    safety_gate = ExecutionSafetyGate(portfolio_manager=portfolio)

    # ---- Step 1: Risk sizing
    sizing = risk_engine.size_position(intel=intel, context=context)

    # Validate sizing output
    assert isinstance(sizing, dict)
    assert "quantity" in sizing
    assert "risk" in sizing
    assert "reason" in sizing
    assert sizing["quantity"] >= 0  # Can be zero if blocked

    print(f"📊 Risk Sizing Result:")
    print(f"   Quantity: {sizing['quantity']}")
    print(f"   Risk: ₹{sizing.get('risk', 0):,.0f}")
    print(f"   Reason: {sizing['reason']}")

    # ---- Step 2: Safety gate
    decision = safety_gate.allow_trade(
        intel=intel,
        context=context,
        sizing=sizing
    )

    # Validate decision output
    assert isinstance(decision, dict)
    assert "allowed" in decision
    assert "reason" in decision
    assert decision["allowed"] in [True, False]

    print(f"\n🚧 Safety Gate Decision:")
    print(f"   Allowed: {decision['allowed']}")
    print(f"   Reason: {decision['reason']}")

    # ---- Step 3: Pipeline logic validation
    if decision["allowed"]:
        # If allowed, quantity must be > 0
        assert sizing["quantity"] > 0
        print(f"\n✅ TRADE ALLOWED: {sizing['quantity']} lots")
    else:
        # If blocked, quantity can be 0 or > 0 but gate blocked
        print(f"\n❌ TRADE BLOCKED: {decision['reason']}")
    
    return True


def test_low_confidence_block():
    """Test: Low confidence → quantity = 0"""
    portfolio = MockPortfolioManager()
    risk_engine = RiskSizingEngine(portfolio_manager=portfolio)
    
    context = {
        "symbol": "NIFTY",
        "instrument_type": "INDEX_FUTURES",
        "spot": 18250.0,
        "stop_loss": 18200.0,
        "confidence": 0.45,  # Below threshold
        "lot_value": 50
    }
    
    sizing = risk_engine.size_position(intel={}, context=context)
    
    assert sizing["quantity"] == 0
    assert "LOW_CONFIDENCE" in sizing["reason"]
    print(f"✅ Low confidence correctly blocked: {sizing['reason']}")


def test_futures_sizing():
    """Test: Futures position sizing"""
    portfolio = MockPortfolioManager(capital=500000)
    risk_engine = RiskSizingEngine(portfolio_manager=portfolio)
    
    context = {
        "symbol": "BANKNIFTY",
        "instrument_type": "INDEX_FUTURES",
        "spot": 42000.0,
        "stop_loss": 41800.0,  # 200 points stop
        "confidence": 0.75,
        "lot_value": 25  # BANKNIFTY lot size
    }
    
    sizing = risk_engine.size_position(intel={}, context=context)
    
    # Should calculate based on risk budget
    stop_distance = abs(context["spot"] - context["stop_loss"])  # 200 points
    risk_per_lot = stop_distance * context["lot_value"]  # 200 * 25 = ₹5000
    risk_budget = portfolio.available_capital() * 0.01  # 1% of 500,000 = ₹5000
    
    expected_qty = max(int(risk_budget / risk_per_lot), 0)
    
    assert sizing["quantity"] == expected_qty
    assert sizing["quantity"] > 0
    print(f"✅ Futures sizing correct: {sizing['quantity']} lots")


def test_options_sizing():
    """Test: Options position sizing"""
    portfolio = MockPortfolioManager(capital=300000)
    risk_engine = RiskSizingEngine(portfolio_manager=portfolio)
    
    context = {
        "symbol": "NIFTY",
        "instrument_type": "INDEX_OPTIONS",
        "spot": 18250.0,
        "premium": 120.0,  # Option premium
        "confidence": 0.70,
        "lot_value": 50
    }
    
    sizing = risk_engine.size_position(intel={}, context=context)
    
    # Options sizing uses premium
    risk_budget = portfolio.available_capital() * 0.01  # 1% = ₹3000
    premium_risk = context["premium"] * context["lot_value"]  # 120 * 50 = ₹6000
    
    # Since premium > risk_budget, quantity should be 0
    # Or if we calculate: 3000 / 6000 = 0.5 → int = 0
    assert sizing["quantity"] == 0
    print(f"✅ Options sizing correct: {sizing['quantity']} lots (premium too high)")


def test_safety_gate_decisions():
    """Test: Safety gate decision matrix"""
    portfolio = MockPortfolioManager()
    safety_gate = ExecutionSafetyGate(portfolio_manager=portfolio)
    
    # Test 1: Zero quantity
    sizing = {"quantity": 0, "reason": "TEST"}
    decision = safety_gate.allow_trade(intel={}, context={}, sizing=sizing)
    assert decision["allowed"] == False
    assert "ZERO_QUANTITY" in decision["reason"]
    
    # Test 2: Holiday regime
    context = {"regime": "HOLIDAY"}
    sizing = {"quantity": 2, "reason": "TEST"}
    decision = safety_gate.allow_trade(intel={}, context=context, sizing=sizing)
    assert decision["allowed"] == False
    assert "HOLIDAY_BLOCK" in decision["reason"]
    
    # Test 3: Normal regime
    context = {"regime": "NORMAL"}
    sizing = {"quantity": 2, "reason": "TEST"}
    decision = safety_gate.allow_trade(intel={}, context=context, sizing=sizing)
    assert decision["allowed"] == True
    assert "RISK_OK" in decision["reason"]
    
    print("✅ Safety gate decisions working correctly")


def run_all_tests():
    """Run all Phase-5 STEP-2 tests"""
    print("\n" + "="*80)
    print("🧪 PHASE-5 STEP-2: RISK → EXECUTION WIRING TESTS")
    print("="*80)
    
    tests = [
        ("Risk Execution Pipeline", test_risk_execution_pipeline),
        ("Low Confidence Block", test_low_confidence_block),
        ("Futures Sizing", test_futures_sizing),
        ("Options Sizing", test_options_sizing),
        ("Safety Gate Decisions", test_safety_gate_decisions),
    ]
    
    results = []
    for test_name, test_func in tests:
        try:
            print(f"\n🔹 RUNNING: {test_name}")
            success = test_func()
            results.append((test_name, "✅ PASS"))
            print(f"   Result: PASS")
        except AssertionError as e:
            results.append((test_name, f"❌ FAIL: {str(e)}"))
            print(f"   Result: FAIL - {e}")
        except Exception as e:
            results.append((test_name, f"❌ ERROR: {str(e)}"))
            print(f"   Result: ERROR - {e}")
    
    print("\n" + "="*80)
    print("📊 TEST RESULTS SUMMARY:")
    print("="*80)
    
    passed = 0
    for test_name, result in results:
        print(f"{result} {test_name}")
        if "✅" in result:
            passed += 1
    
    print("\n" + "="*80)
    if passed == len(tests):
        print("🎯 ALL TESTS PASSED! PHASE-5 STEP-2 VALIDATED!")
    else:
        print(f"⚠️  {passed}/{len(tests)} tests passed")
    print("="*80)
    
    return passed == len(tests)


if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)