"""
PHASE-5 STEP-3: Trade Lifecycle Intelligence
Tracks active positions and manages lifecycle events
FIXED: Safe dictionary access with .get() fallbacks
FIXED: Removed extra quotes causing SyntaxError
🔥 V2.0: GLOBAL SINGLETON PATTERN ADDED
🔥 Now ScanEngine and ScanLoop share the SAME instance
"""

from typing import Dict, Any, List, Optional
from datetime import datetime
import logging

logger = logging.getLogger(__name__)


class TradeLifecycleIntelligence:
    """
    Tracks active positions and manages lifecycle events
    🔥 SAFE: All dictionary access uses .get() with fallbacks
    🔥 SINGLETON: Global instance shared across entire system
    """
    
    # 🔥🔥🔥 SINGLETON INSTANCE 🔥🔥🔥
    _instance = None
    
    def __new__(cls, *args, **kwargs):
        """Create single instance only once"""
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance
    
    def __init__(self, position_tracker=None):
        """Initialize only once"""
        if self._initialized:
            return
        
        self.position_tracker = position_tracker
        self.active_positions = []
        self.closed_positions = []
        self._initialized = True
        print("✅ PHASE-5 STEP-3: TradeLifecycleIntelligence (GLOBAL SINGLETON) initialized")
        print(f"   🔥 Same instance will be used by ScanEngine AND ScanLoop")
    
    def process_trade(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        """
        Process trade with safety fallbacks
        🔥 SAFE: All dictionary access uses .get() with fallbacks
        """
        try:
            # 🔥 SAFE EXTRACTION WITH FALLBACKS
            symbol = payload.get("symbol", "UNKNOWN")
            quantity = payload.get("qty", payload.get("quantity", payload.get("lot_size", 1)))
            entry_price = payload.get("entry_price", payload.get("price", payload.get("entry", 0)))
            exit_price = payload.get("exit_price", payload.get("exit", 0))
            strategy = payload.get("strategy", payload.get("strategy_type", "AUTO_ASSIGNED"))
            direction = payload.get("direction", payload.get("side", "BUY"))
            status = payload.get("status", "OPEN")
            order_id = payload.get("order_id", f"ORD_{datetime.now().strftime('%Y%m%d_%H%M%S')}")
            edge = payload.get("edge", payload.get("meta", {}).get("edge", 0.5))
            confidence = payload.get("confidence", payload.get("meta", {}).get("confidence", 0.5))
            
            # 🔥 ENSURE QUANTITY IS POSITIVE INTEGER
            try:
                quantity = int(quantity)
                if quantity <= 0:
                    quantity = 1
            except:
                quantity = 1
            
            # 🔥 ENSURE PRICES ARE VALID
            try:
                entry_price = float(entry_price)
                if entry_price <= 0:
                    entry_price = 0
            except:
                entry_price = 0
            
            try:
                exit_price = float(exit_price)
                if exit_price <= 0:
                    exit_price = 0
            except:
                exit_price = 0
            
            # Create trade record
            trade_record = {
                "symbol": symbol,
                "qty": quantity,
                "quantity": quantity,
                "entry_price": entry_price,
                "exit_price": exit_price,
                "strategy": strategy,
                "direction": direction,
                "status": status,
                "order_id": order_id,
                "entry_time": payload.get("entry_time", datetime.now().isoformat()),
                "exit_time": payload.get("exit_time"),
                "edge": edge,
                "confidence": confidence,
                "pnl": payload.get("pnl", 0),
                "pnl_percent": payload.get("pnl_percent", 0),
                "meta": payload.get("meta", {}),
                "context": payload.get("context", {})
            }
            
            if status == "OPEN":
                self.active_positions.append(trade_record)
                print(f"📈 Position OPEN: {symbol} {direction} {quantity} lots @ {entry_price}")
                print(f"   📊 Total active positions: {len(self.active_positions)}")
            else:
                self.closed_positions.append(trade_record)
                # Remove from active if present
                self.active_positions = [p for p in self.active_positions if p.get("order_id") != order_id]
                print(f"📉 Position CLOSED: {symbol} | PnL: ₹{trade_record['pnl']:.2f}")
            
            return trade_record
            
        except Exception as e:
            logger.error(f"Error processing trade: {e}")
            return {
                "symbol": "ERROR",
                "qty": 1,
                "status": "ERROR",
                "error": str(e)
            }
    
    def update_position(self, order_id: str, updates: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """
        Update an existing position
        🔥 SAFE: Uses .get() for all dictionary access
        """
        for i, pos in enumerate(self.active_positions):
            if pos.get("order_id") == order_id:
                # 🔥 SAFE UPDATE
                for key, value in updates.items():
                    self.active_positions[i][key] = value
                
                # Check if position closed
                if updates.get("status") == "CLOSED":
                    closed_pos = self.active_positions.pop(i)
                    self.closed_positions.append(closed_pos)
                    print(f"❌ Position CLOSED via update: {order_id}")
                    return closed_pos
                
                return self.active_positions[i]
        
        return None
    
    def get_active_positions(self) -> List[Dict[str, Any]]:
        """Get all active positions"""
        print(f"   📊 Lifecycle.get_active_positions() returning {len(self.active_positions)} positions")
        return self.active_positions
    
    def get_closed_positions(self) -> List[Dict[str, Any]]:
        """Get all closed positions"""
        return self.closed_positions
    
    def has_active_position(self) -> bool:
        """Check if any active positions exist"""
        return len(self.active_positions) > 0
    
    def has_position_for_symbol(self, symbol: str) -> bool:
        """Check if specific symbol has active position"""
        for pos in self.active_positions:
            if pos.get("symbol") == symbol:
                return True
        return False
    
    def calculate_pnl(self, order_id: str, current_price: float) -> Optional[float]:
        """
        Calculate current PnL for a position
        🔥 SAFE: Uses .get() with fallbacks
        """
        for pos in self.active_positions:
            if pos.get("order_id") == order_id:
                entry = pos.get("entry_price", 0)
                qty = pos.get("qty", 1)
                direction = pos.get("direction", "BUY")
                
                if entry <= 0 or current_price <= 0:
                    return 0
                
                if direction == "BUY" or direction == "CE" or direction == "CALL":
                    pnl = (current_price - entry) * qty
                else:
                    pnl = (entry - current_price) * qty
                
                return pnl
        
        return None
    
    def clear_closed_positions(self):
        """Clear closed positions history"""
        self.closed_positions.clear()
        print("✅ Cleared closed positions history")


# 🔥🔥🔥 GLOBAL SINGLETON INSTANCE 🔥🔥🔥
# Yeh ek hi instance hai - poori system mein same object
trade_lifecycle = TradeLifecycleIntelligence()

print("="*60)
print("🔥 TRADE LIFECYCLE GLOBAL SINGLETON CREATED")
print("   Same instance will be shared across:")
print("   - ScanEngine (entry registration)")
print("   - ScanLoop (exit checking)")
print("="*60)