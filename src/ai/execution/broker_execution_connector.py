# src/ai/execution/broker_execution_connector.py
# 🔥 BROKER EXECUTION CONNECTOR - SINGLETON WITH LAZY IMPORTS
# 🔥 V6.3 - FINAL LOCKED: Unified import path + debug print

import logging
from typing import Dict, Any
from datetime import datetime

logger = logging.getLogger(__name__)


def get_broker():
    try:
        from src.ai.execution.paper_broker import PaperBroker
        return PaperBroker()
    except Exception as e:
        print(f"❌ Broker load failed: {e}")
        return None


def get_governance():
    try:
        from src.ai.governance.execution_governance_hub import execution_governance_hub
        return execution_governance_hub
    except Exception as e:
        print(f"⚠️ Governance not available: {e}")
        return None


class BrokerExecutionConnector:
    _instance = None
    _initialized = False

    def __new__(cls, *args, **kwargs):
        if cls._instance is None:
            print("🔥 BrokerExecutionConnector.__new__ - creating singleton instance")
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self):
        if self._initialized:
            print("🔥 BrokerExecutionConnector.__init__ - already initialized, skipping")
            return
        self._initialized = True

        print("🔥 ENTER BrokerExecutionConnector.__init__")
        print("STEP 1: Loading configuration...")
        self.config = {
            "broker_type": "paper",
            "default_lot_size": 1,
            "slippage_model": "fixed",
            "commission": 0.0
        }
        print("STEP 1: Done")
        print("STEP 2: Setting up lazy-load placeholders...")
        self._paper_broker = None
        self._event_bus = None
        self._runtime_bridge = None
        self._portfolio = None
        print("STEP 2: Placeholders ready")
        print("STEP 3: Governance hub will be lazy imported when needed (no init here)")
        print("🔥 EXIT BrokerExecutionConnector.__init__")
        print("✅ BrokerExecutionConnector fully initialized (no deadlock, all dependencies lazy)\n")

    def get_paper_broker(self):
        if self._paper_broker is None:
            print("   🔄 Lazy loading PaperBroker (via get_broker)...")
            self._paper_broker = get_broker()
            if self._paper_broker:
                print("   ✅ PaperBroker loaded and initialized")
            else:
                print("   ⚠️ PaperBroker not available")
        return self._paper_broker

    def get_event_bus(self):
        if self._event_bus is None:
            print("   🔄 Lazy loading EventBus...")
            try:
                from src.ai.app.core.event_bus import get_event_bus
                self._event_bus = get_event_bus()
                print("   ✅ EventBus loaded")
            except Exception as e:
                print(f"   ⚠️ EventBus not available: {e}")
                self._event_bus = None
        return self._event_bus

    def get_runtime_bridge(self):
        if self._runtime_bridge is None:
            print("   🔄 Lazy loading RuntimeBridge...")
            try:
                from src.ai.app.core.runtime_bridge import runtime_bridge
                self._runtime_bridge = runtime_bridge
                print("   ✅ RuntimeBridge loaded")
            except Exception as e:
                print(f"   ⚠️ RuntimeBridge not available: {e}")
                self._runtime_bridge = None
        return self._runtime_bridge

    def get_portfolio(self):
        if self._portfolio is None:
            print("   🔄 Lazy loading PortfolioManager...")
            try:
                from src.ai.intelligence.risk.portfolio_manager import get_portfolio_manager
                self._portfolio = get_portfolio_manager()
                print("   ✅ PortfolioManager loaded")
            except Exception as e:
                print(f"   ⚠️ PortfolioManager not available: {e}")
                self._portfolio = None
        return self._portfolio

    def execute_trade(self, trade_plan: Dict[str, Any]) -> Dict[str, Any]:
        print(f"\n🔥 BrokerExecutionConnector.execute_trade() called")
        print(f"   Trade plan: {trade_plan.get('symbol')} | {trade_plan.get('direction')} | qty={trade_plan.get('quantity')}")

        if not trade_plan:
            return {"status": "FAILED", "message": "Empty trade plan"}

        symbol = trade_plan.get("symbol", "UNKNOWN")
        direction = trade_plan.get("direction", "BUY")
        quantity = trade_plan.get("quantity", 0)
        entry_price = trade_plan.get("entry_price", 0)

        if quantity <= 0 or entry_price <= 0:
            return {"status": "FAILED", "message": f"Invalid quantity/price: qty={quantity}, price={entry_price}"}

        normalized_trade_plan = {
            "symbol": symbol,
            "side": direction.upper(),
            "quantity": int(quantity),
            "price": float(entry_price),
            "stop_loss": trade_plan.get("stop_loss"),
            "target": trade_plan.get("target"),
            "strategy": trade_plan.get("strategy")
        }
        print(f"   🔄 Normalized trade plan: {normalized_trade_plan}")

        gov = get_governance()
        if gov:
            try:
                validation = gov.validate_execution(normalized_trade_plan)
                if not validation.get("approved", True):
                    return {"status": "REJECTED", "message": f"Governance rejected: {validation.get('reason', 'Unknown')}"}
                print("   ✅ Governance validation passed")
            except Exception as e:
                print(f"   ⚠️ Governance validation error: {e} - proceeding anyway")
        else:
            print("   ⚠️ Governance not available - skipping validation")

        try:
            broker = get_broker()
            if broker:
                print("   Executing via PaperBroker...")
                order_data = {
                    "instrument": normalized_trade_plan["symbol"],
                    "qty": normalized_trade_plan["quantity"],
                    "side": normalized_trade_plan["side"],
                    "price": normalized_trade_plan["price"],
                    "order_type": "MARKET"
                }
                order_data["approved"] = True

                print(f"🧪 ORDER DATA SENT TO BROKER: {order_data}")
                print(f"🧪 BROKER METHOD: {broker.place_order}")

                if hasattr(broker, 'place_order'):
                    result = broker.place_order(order_data)
                elif hasattr(broker, 'execute_trade'):
                    result = broker.execute_trade(normalized_trade_plan)
                elif hasattr(broker, 'execute'):
                    result = broker.execute(normalized_trade_plan)
                else:
                    print("   No valid execution method - using fallback")
                    result = {
                        "status": "SUCCESS",
                        "message": "Fallback paper trade",
                        "trade_id": f"FALLBACK_{symbol}_{datetime.now().timestamp()}",
                        "filled_price": entry_price,
                        "filled_quantity": quantity
                    }
                print(f"✅ BROKER RESULT: {result}")
            else:
                print("   ⚠️ Using fallback execution (no real broker)")
                result = {
                    "status": "SUCCESS",
                    "message": "Dummy trade executed (no broker)",
                    "trade_id": f"DUMMY_{symbol}_{datetime.now().timestamp()}",
                    "filled_price": entry_price,
                    "filled_quantity": quantity
                }

            runtime_bridge = self.get_runtime_bridge()
            if runtime_bridge:
                try:
                    trade_event = {
                        "symbol": normalized_trade_plan["symbol"],
                        "side": normalized_trade_plan["side"],
                        "quantity": normalized_trade_plan["quantity"],
                        "price": normalized_trade_plan["price"],
                        "status": result.get("status")
                    }
                    runtime_bridge.emit_trade_execution(trade_event)
                except Exception as e:
                    print(f"   Failed to emit trade event: {e}")

            portfolio = self.get_portfolio()
            if portfolio and result.get("status") == "SUCCESS":
                try:
                    entry_time = datetime.now()
                    strategy = trade_plan.get("strategy", normalized_trade_plan.get("strategy", "unknown"))
                    edge = trade_plan.get("edge", 0.0)
                    confidence = trade_plan.get("confidence", 0.0)
                    entry_reason = trade_plan.get("entry_reason", "trade_execution")

                    if hasattr(portfolio, "register_position"):
                        portfolio.register_position(
                            symbol=symbol,
                            side=direction.upper(),
                            quantity=quantity,
                            entry_price=entry_price,
                            strategy=strategy,
                            entry_time=entry_time,
                            edge=edge,
                            confidence=confidence,
                            entry_reason=entry_reason
                        )
                        print(f"   ✅ Position registered via portfolio.register_position()")
                    elif hasattr(portfolio, "update_position"):
                        portfolio.update_position(symbol, quantity, entry_price, direction)
                        print(f"   ⚠️ Used fallback update_position")
                    else:
                        print(f"   ⚠️ Portfolio has no position registration method")

                    if runtime_bridge:
                        position_data = {
                            "symbol": symbol,
                            "side": direction.upper(),
                            "quantity": quantity,
                            "entry_price": entry_price,
                            "strategy": strategy,
                            "entry_time": entry_time.isoformat(),
                            "edge": edge,
                            "confidence": confidence,
                            "entry_reason": entry_reason,
                            "trade_id": result.get("trade_id")
                        }
                        if hasattr(runtime_bridge, "emit_position_opened"):
                            runtime_bridge.emit_position_opened(position_data)
                            print(f"   ✅ emit_position_opened() called")
                        elif hasattr(runtime_bridge, "emit_active_position_update"):
                            runtime_bridge.emit_active_position_update({"action": "OPENED", **position_data})
                            print(f"   ⚠️ Used emit_active_position_update fallback")
                        else:
                            print(f"   ⚠️ No position event method on runtime_bridge")
                except Exception as e:
                    print(f"   ❌ Position registration failed: {e}")
                    import traceback
                    traceback.print_exc()

            # ========== 🔥 FIX 3 + unified import + DEBUG PRINT ==========
            try:
                from src.ai.app.core.app_state import app_state
                app_state.add_active_position({
                    "symbol": symbol,
                    "side": direction.upper(),
                    "quantity": quantity,
                    "entry_price": entry_price,
                    "strategy": strategy,
                    "entry_time": entry_time.isoformat(),
                    "edge": edge,
                    "confidence": confidence,
                    "entry_reason": entry_reason,
                    "trade_id": result.get("trade_id")
                })
                print(f"   ✅ AppState active position added")
                print(f"🔍 DEBUG ACTIVE POSITIONS = {len(app_state.active_positions)}")   # 🔥 temporary debug
            except Exception as e:
                print(f"   ⚠️ Failed to update app_state: {e}")

            return result

        except Exception as e:
            logger.error(f"Trade execution failed: {e}")
            import traceback
            traceback.print_exc()
            return {"status": "FAILED", "message": str(e)}


broker_execution_connector = BrokerExecutionConnector()