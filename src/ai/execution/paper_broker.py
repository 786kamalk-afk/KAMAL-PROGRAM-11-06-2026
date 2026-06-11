# src/ai/execution/paper_broker.py - FINAL V3.0
# 🔥 PAPER MODE: Forces approved=True and handles both old/new key formats
from datetime import datetime


class PaperBroker:
    """
    PAPER BROKER V3.0 - ALWAYS ACCEPTS IN PAPER MODE
    ✅ Forces approval flag internally
    ✅ Handles both normalized and legacy keys
    """

    def __init__(self):
        print("   ✅ PaperBroker V3.0 initialized (paper mode – always accepts)")

    def place_order(self, order: dict) -> dict:
        """
        Execute paper order with forced approval.
        Supports both normalized format (instrument, qty, side, price)
        and legacy format (symbol, quantity, direction, entry_price).
        """
        # 🔥 CRITICAL FIX: Force approval in paper mode (no rejection ever)
        order["approved"] = True
        order["governance_approved"] = True   # for legacy compatibility

        # Normalize keys: convert to unified dict
        symbol = order.get("instrument") or order.get("symbol")
        quantity = order.get("qty") or order.get("quantity")
        side = order.get("side") or order.get("direction", "BUY")
        price = order.get("price") or order.get("entry_price")

        # Fallback values
        if not symbol:
            return {"success": False, "status": "REJECTED", "reason": "Missing symbol/instrument"}
        if quantity is None or quantity <= 0:
            return {"success": False, "status": "REJECTED", "reason": "Invalid quantity"}
        if price is None or price <= 0:
            return {"success": False, "status": "REJECTED", "reason": "Invalid price"}

        # Ensure quantity is int
        quantity = int(quantity)

        # Generate order ID
        order_id = f"PAPER_{symbol}_{int(datetime.now().timestamp())}"

        print(f"\n📄 PAPER ORDER EXECUTED: {side} {quantity} {symbol} @ ₹{price:.2f}")

        # Return success response (matches what broker_execution_connector expects)
        return {
            "status": "SUCCESS",
            "success": True,
            "message": "Paper trade executed",
            "order_id": order_id,
            "trade_id": order_id,           # alias
            "symbol": symbol,
            "quantity": quantity,
            "filled_price": float(price),
            "filled_quantity": quantity,
            "side": side,
            "direction": side,
            "price": float(price),
            "timestamp": datetime.now().isoformat()
        }

    def execute_order(self, order):
        """Alias for place_order"""
        return self.place_order(order)


def create_paper_broker():
    return PaperBroker()