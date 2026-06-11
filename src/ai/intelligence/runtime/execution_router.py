"""
EXECUTION ROUTER
📍 TRADE EXECUTION + BROKER ROUTING
MONEY MEMORY INTEGRATION: Post-trade learning
"""

from datetime import datetime
from typing import Dict, Any, Optional
import time
import random

# Import Money Memory Self Improvement Controller
try:
    from src.ai.intelligence.money_memory.self_improvement_controller import SelfImprovementController
    MONEY_MEMORY_AVAILABLE = True
except ImportError:
    MONEY_MEMORY_AVAILABLE = False
    SelfImprovementController = None


class ExecutionRouter:
    """
    Routes trades to appropriate broker (paper/live)
    MONEY MEMORY INTEGRATION: Records completed trades for learning
    """
    
    def __init__(self, mode="paper", self_improver=None):
        self.mode = mode  # "paper" or "live"
        self.executed_trades = []
        self.pending_orders = []
        
        # Money Memory reference
        self.self_improver = self_improver
        
        print(f"\n{'='*60}")
        print(f"🚀 EXECUTION ROUTER INITIALIZED")
        print(f"{'='*60}")
        print(f"   Mode: {mode.upper()}")
        print(f"   Money Memory: {'✅ CONNECTED' if self.self_improver else '❌ NOT AVAILABLE'}")
        print(f"{'='=60}\n")
    
    def execute_trade(self, trade_signal: Dict[str, Any], broker=None) -> Dict[str, Any]:
        """
        Execute trade through appropriate broker
        Records trade result for Money Memory learning
        """
        print(f"\n📈 EXECUTING TRADE: {trade_signal.get('symbol')} {trade_signal.get('direction')}")
        
        # Generate trade ID
        trade_id = self._generate_trade_id()
        
        # Simulate execution
        execution_result = self._simulate_execution(trade_signal, trade_id)
        
        if execution_result["status"] == "FILLED":
            self.executed_trades.append(execution_result)
            print(f"✅ TRADE EXECUTED: ID={trade_id}, Price={execution_result.get('fill_price', 0):.2f}")
        else:
            print(f"❌ TRADE FAILED: {execution_result.get('reason', 'Unknown')}")
            return execution_result
        
        # ======================================================================
        # 🔥 MONEY MEMORY INJECTION #4 - Post-trade learning
        # ======================================================================
        if self.self_improver:
            # Wait for trade to complete (in paper mode, we simulate)
            time.sleep(2)  # Simulate trade duration
            
            # Simulate trade result (in real system, this would come from broker)
            trade_result = self._simulate_trade_result(trade_signal, execution_result)
            
            # Send to Money Memory for learning
            learning_result = self.self_improver.record_trade(trade_result)
            
            print(f"🧠 MONEY MEMORY LEARNING: {learning_result.get('status', 'UNKNOWN')}")
            if learning_result.get('journal_entry'):
                print(f"📓 {learning_result['journal_entry'][:100]}...")
        
        return execution_result
    
    def _generate_trade_id(self) -> str:
        """Generate unique trade ID"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        random_suffix = str(random.randint(1000, 9999))
        return f"TRD_{timestamp}_{random_suffix}"
    
    def _simulate_execution(self, trade_signal: Dict[str, Any], trade_id: str) -> Dict[str, Any]:
        """Simulate trade execution (for paper mode)"""
        # Simulate slight slippage
        entry_price = trade_signal.get("entry_price", 0)
        slippage = entry_price * 0.0005  # 0.05% slippage
        fill_price = entry_price + (slippage if random.random() > 0.5 else -slippage)
        
        return {
            "trade_id": trade_id,
            "symbol": trade_signal.get("symbol"),
            "direction": trade_signal.get("direction"),
            "quantity": trade_signal.get("quantity", 1),
            "order_type": "MARKET",
            "fill_price": round(fill_price, 2),
            "fill_time": datetime.now().isoformat(),
            "status": "FILLED",
            "mode": self.mode
        }
    
    def _simulate_trade_result(self, trade_signal: Dict[str, Any], execution: Dict[str, Any]) -> Dict[str, Any]:
        """Simulate trade result (for paper mode learning)"""
        entry_price = execution["fill_price"]
        direction = trade_signal.get("direction", "NEUTRAL")
        stop_loss = trade_signal.get("stop_loss", entry_price * 0.99)
        target = trade_signal.get("target_price", entry_price * 1.01)
        
        # Simulate price movement
        import random
        move_percent = random.uniform(-2.5, 3.0) / 100  # -2.5% to +3.0%
        
        if direction == "BULLISH":
            exit_price = entry_price * (1 + move_percent)
            # Check if stop loss or target hit
            if exit_price <= stop_loss:
                exit_price = stop_loss
                result = "LOSS"
                exit_reason = "STOP_LOSS_HIT"
            elif exit_price >= target:
                exit_price = target
                result = "WIN"
                exit_reason = "TARGET_HIT"
            else:
                # Random exit
                result = "WIN" if exit_price > entry_price else "LOSS"
                exit_reason = "MANUAL_EXIT"
        else:  # BEARISH
            exit_price = entry_price * (1 - move_percent)
            if exit_price >= stop_loss:
                exit_price = stop_loss
                result = "LOSS"
                exit_reason = "STOP_LOSS_HIT"
            elif exit_price <= target:
                exit_price = target
                result = "WIN"
                exit_reason = "TARGET_HIT"
            else:
                result = "WIN" if exit_price < entry_price else "LOSS"
                exit_reason = "MANUAL_EXIT"
        
        pnl_amount = (exit_price - entry_price) * trade_signal.get("quantity", 1)
        if direction == "BEARISH":
            pnl_amount = -pnl_amount
        
        pnl_percent = ((exit_price / entry_price) - 1) * 100
        if direction == "BEARISH":
            pnl_percent = -pnl_percent
        
        return {
            "trade_id": execution["trade_id"],
            "timestamp": datetime.now().isoformat(),
            "segment": trade_signal.get("asset_class", "UNKNOWN"),
            "market": trade_signal.get("symbol"),
            "strategy": trade_signal.get("strategy_type", "UNKNOWN"),
            "direction": direction,
            "entry_price": entry_price,
            "exit_price": round(exit_price, 2),
            "pnl_amount": round(pnl_amount, 2),
            "pnl_percent": round(pnl_percent, 2),
            "result": result,
            "exit_reason": exit_reason,
            "edge_score": trade_signal.get("edge", 0.5),
            "time_regime": trade_signal.get("time_regime", "UNKNOWN"),
            "market_mood": trade_signal.get("market_mood", "NEUTRAL"),
            "volatility": trade_signal.get("volatility", 0.15),
            "context": {
                "regime": trade_signal.get("regime"),
                "iv": trade_signal.get("iv", 20),
                "days_to_expiry": trade_signal.get("days_to_expiry", 7)
            }
        }
    
    def get_execution_stats(self) -> Dict[str, Any]:
        """Get execution statistics"""
        total = len(self.executed_trades)
        if total == 0:
            return {"total_executed": 0, "mode": self.mode}
        
        filled = len([t for t in self.executed_trades if t.get("status") == "FILLED"])
        
        return {
            "total_executed": total,
            "filled": filled,
            "mode": self.mode,
            "last_trade": self.executed_trades[-1] if self.executed_trades else None
        }