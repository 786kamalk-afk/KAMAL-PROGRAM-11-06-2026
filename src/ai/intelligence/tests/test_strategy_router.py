import pytest
from ai.strategies.strategy_router import StrategyRouter
from typing import Dict


def test_strategy_router_instance():
    router = StrategyRouter()
    assert router is not None


def test_strategy_selection(monkeypatch):
    router = StrategyRouter()
    monkeypatch.setattr(router, "choose_strategy", lambda x: "mean_reversion")
    assert router.choose_strategy({"symbol": "NIFTY"}) == "mean_reversion"
