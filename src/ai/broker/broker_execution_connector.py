# src/ai/execution/paper_broker.py - FINAL V2.3 LAZY IMPORTS
# 🔥 PaperBroker = EXECUTION ONLY, ONLY called by ExecutionGovernanceHub
# 🔥 PortfolioManager = TRUTH (MAIN ENGINE)
# 🔥 NO position storage, NO SL/target tracking, NO double tracking
# 🔥 GOVERNANCE LOCK: All orders must carry governance_approved=True
# 🔥 CIRCULAR IMPORT FIXED: No top-level import of broker_execution_connector

from datetime import datetime


class PaperBroker:
    """
    PAPER BROKER V2.3 - EXECUTION ONLY, SINGLE ENTRY POINT
    
    🔥 Responsibilities:
       - Simulate order fills
       - Return execution result
       - Enforce governance_approved flag
    
    ❌ NOT Responsibilities:
       - Store positions (PortfolioManager)
       - Track SL/Target (PortfolioManager)
       - Update prices (PortfolioManager)
       - Close positions (PortfolioManager)
       - PnL updates (PortfolioManager)
       - Lifecycle tracking (PortfolioManager)
       - UI updates (never here)
    """

    def __init__(self):
        print("   ✅ PaperBroker V2.3 initialized - EXECUTION ONLY + GOV LOCK + LAZY IMPORTS")

    # =====================================================
    # 🔥 LAZY GETTER FOR BROKER EXECUTION CONNECTOR
    # =====================================================
    def _get_broker_connector(self):
        """Lazy load BrokerExecutionConnector to avoid circular import."""
        try:
            from src.ai.execution.broker_execution_connector import broker_execution_connector
            return broker_execution_connector
        except ImportError as e:
            print(f"   ⚠️ BrokerExecutionConnector not available: {e}")
            return None

    # =====================================================
    # 🔥 PLACE ORDER – SINGLE EXECUTION METHOD
    # =====================================================

    def place_order(self, order):
        """
        Execute order and return execution result.
        🔥 SAFETY LOCK: Rejects if governance_approved != True
        
        This method should be called ONLY by ExecutionGovernanceHub.
        No other module should ever call PaperBroker directly.
        """
        if not order.get("governance_approved"):
            print(f"   🔒 Order REJECTED: governance_approved missing/False for {order.get('symbol', 'UNKNOWN')}")
            return {
                "success": False,
                "reason": "Governance approval missing",
                "status": "REJECTED",
                "symbol": order.get("symbol", "UNKNOWN")
            }

        try:
            symbol = order.get("symbol", "UNKNOWN")
            entry_price = order.get("entry_price", 0)
            lot_size = order.get("lot_size", 1)
            quantity = order.get("quantity", lot_size * 25)   # NIFTY default

            if entry_price <= 0:
                return {"success": False, "status": "REJECTED", "reason": "INVALID_PRICE", "symbol": symbol}
            if quantity <= 0:
                return {"success": False, "status": "REJECTED", "reason": "INVALID_QUANTITY", "symbol": symbol}

            order_id = f"PAPER_{symbol}_{int(datetime.now().timestamp())}"

            print("\n" + "─"*50)
            print("📄 PAPER ORDER EXECUTED (SIMULATION)")
            print("─"*50)
            print(f"   Order ID:   {order_id}")
            print(f"   Symbol:     {symbol}")
            print(f"   Direction:  {order.get('direction', 'CE')}")
            print(f"   Strike:     {order.get('strike', 'N/A')}")
            print(f"   Quantity:   {quantity}")
            print(f"   Lots:       {lot_size}")
            print(f"   Entry:      ₹{entry_price:.2f}")
            print("─"*50)

            # 🔥 Notify broker connector if available (lazy import)
            broker_connector = self._get_broker_connector()
            if broker_connector:
                try:
                    broker_connector.on_order_filled(order_id, symbol, quantity, entry_price)
                except Exception as e:
                    print(f"   ⚠️ Broker connector notification failed: {e}")

            return {
                "success": True,
                "status": "FILLED",
                "order_id": order_id,
                "symbol": symbol,
                "quantity": quantity,
                "lot_size": lot_size,
                "price": entry_price,
                "direction": order.get("direction", "CE"),
                "strike": order.get("strike", 0),
                "timestamp": datetime.now().isoformat()
            }

        except Exception as e:
            print(f"   ❌ PaperBroker.place_order error: {e}")
            return {"success": False, "status": "ERROR", "reason": str(e)}

    # =====================================================
    # 🔥 ALIAS – for compatibility (still governance‑locked)
    # =====================================================
    def execute_order(self, order):
        """Alias for place_order"""
        return self.place_order(order)


def create_paper_broker():
    """Factory function"""
    return PaperBroker()