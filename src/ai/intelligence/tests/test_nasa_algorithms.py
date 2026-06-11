"""
Test for NASA Options Algorithms
"""
import pytest

# ✅ FIX: Class name is NASAOptionsAlgorithms (not NasaOptionsAlgorithms)
from ai.intelligence.agents.nasa_options_algorithms import NASAOptionsAlgorithms


def test_nasa_algorithms_initialization():
    """Test NASA algorithms initialization"""
    nasa = NASAOptionsAlgorithms()
    assert nasa is not None
    assert hasattr(nasa, 'algorithms')
    assert isinstance(nasa.algorithms, dict)
    print(f"✅ NASA Algorithms loaded: {len(nasa.algorithms)} algorithms")


def test_get_all_algorithms():
    """Test getting all algorithms"""
    nasa = NASAOptionsAlgorithms()
    algorithms = nasa.get_all_algorithms()
    assert len(algorithms) > 0
    assert 'black_scholes_merton' in algorithms
    print(f"✅ Get all algorithms working: {len(algorithms)} algorithms")


def test_black_scholes():
    """Test Black-Scholes algorithm"""
    nasa = NASAOptionsAlgorithms()
    result = nasa.run_algorithm('black_scholes_merton', 
                                S=100, K=105, T=0.25, 
                                r=0.05, sigma=0.20)
    assert 'price' in result
    assert 'delta' in result
    print(f"✅ Black-Scholes test: Price = {result['price']:.2f}")


def test_arbitrage_detection():
    """Test arbitrage detection"""
    nasa = NASAOptionsAlgorithms()
    result = nasa.run_algorithm('arbitrage_detection_complete',
                               strikes=[95, 100, 105],
                               call_prices=[10, 5, 2],
                               put_prices=[1, 2, 3],
                               S=100, r=0.05, T=0.25)
    assert 'total_opportunities' in result
    print(f"✅ Arbitrage detection test: {result['total_opportunities']} opportunities")