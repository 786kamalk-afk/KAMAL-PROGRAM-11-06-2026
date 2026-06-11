import pytest
from ai.intelligence.execution.execution_router import ExecutionRouter

def test_execution_router_import():
    router = ExecutionRouter()
    assert hasattr(router, 'route_order')

def test_execution_routing_logic(monkeypatch):
    router = ExecutionRouter()
    monkeypatch.setattr(router, "send_to_broker", lambda x: {"status": "ok"})
    response = router.route_order({"symbol": "AAPL", "qty": 10})
    assert response["status"] in ("ok", "FILLED")

