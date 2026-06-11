# src/ai/intelligence/runtime/ui_signal_bridge.py
"""
PHASE-2A: UI SIGNAL BRIDGE (PRO UPGRADE – TRADE JOURNAL PUSH)
READ-ONLY bridge between AI and UI
✅ Stores market snapshots AND trade lifecycle journals
✅ Push structured trade data: trade_id, edge, confidence, peak_pnl, max_dd, hold_time, lifecycle_events
✅ Thread‑safe singleton
"""

import time
from datetime import datetime
from typing import Dict, Any, Optional, List
from threading import Lock
from collections import deque

class UISignalBridge:
    """
    Thread‑safe bridge for AI → UI signal passing.
    READ‑ONLY: No execution, only visualization.
    **PRO UPGRADE**: Supports detailed trade lifecycle journaling.
    """
    
    _instance = None
    _lock = Lock()
    
    def __new__(cls):
        with cls._lock:
            if cls._instance is None:
                cls._instance = super().__new__(cls)
                cls._instance._init()
            return cls._instance
    
    def _init(self):
        """Initialize bridge"""
        self.last_snapshot = {}
        self.snapshot_history = deque(maxlen=1000)   # market snapshots
        self.trade_history = deque(maxlen=2000)       # trade lifecycle journals
        
        print("\n" + "="*80)
        print("🌉 PHASE-2A: UI SIGNAL BRIDGE INITIALIZED (PRO UPGRADE)")
        print("="*80)
        print("   📡 Mode: Live Data → AI → UI")
        print("   🔒 Execution: DISABLED (Read-Only)")
        print("   📊 Snapshot History: 1000 entries max")
        print("   📋 Trade Journal History: 2000 entries max")
        print("   ⚡ Thread‑Safe: Yes")
        print("="*80)
    
    def push(self, snapshot: Dict[str, Any], trade_journal: Optional[Dict[str, Any]] = None):
        """
        Push AI snapshot to bridge.
        Optionally push a trade journal alongside.
        Called by ScanLoop after each scan.
        """
        with self._lock:
            # Add metadata
            snapshot["_bridge_timestamp"] = datetime.now().isoformat()
            snapshot["_bridge_version"] = "2A_PRO"
            
            # Store snapshot
            self.last_snapshot = snapshot
            self.snapshot_history.append(snapshot.copy())
            
            # If a trade journal was provided, push it as well
            if trade_journal:
                self._push_trade_journal_internal(trade_journal)
            
            # Debug print
            symbol = snapshot.get("symbol", "UNKNOWN")
            edge = snapshot.get("edge", 0)
            decision = snapshot.get("status", "UNKNOWN")
            live = snapshot.get("live_data", False)
            trade_note = f" | Trade: {trade_journal.get('trade_id', 'N/A')}" if trade_journal else ""
            print(f"📤 UI BRIDGE: {symbol} | Edge: {edge:.3f} | Decision: {decision} | Live: {live}{trade_note}")
    
    # ------------------------------------------------------------------
    # 🔥 PRO UPGRADE: TRADE JOURNAL PUSH
    # ------------------------------------------------------------------
    def push_trade_journal(self, trade_data: Dict[str, Any]):
        """
        Push a detailed trade lifecycle record to the bridge.
        
        Required / expected fields:
            trade_id       : str
            symbol         : str
            direction      : str
            entry_price    : float
            exit_price     : float
            entry_reason   : str
            exit_reason    : str
            edge           : float
            confidence     : float
            peak_pnl       : float
            max_dd         : float
            hold_time      : str   (e.g. "12m 48s")
            lifecycle_events : List[Dict]  (list of HOLD/REDUCE/EXIT events)
            entry_time     : str (ISO format)
            exit_time      : str (ISO format)
            final_pnl      : float
            trade_quality  : str (optional)
        """
        with self._lock:
            self._push_trade_journal_internal(trade_data)
    
    def _push_trade_journal_internal(self, trade_data: Dict[str, Any]):
        """Internal method – caller already holds lock."""
        # Enrich with bridge metadata
        trade_data["_bridge_timestamp"] = datetime.now().isoformat()
        trade_data["_bridge_version"] = "2A_PRO"
        
        # Default missing fields to keep UI consistent
        trade_data.setdefault("trade_id", "N/A")
        trade_data.setdefault("symbol", "UNKNOWN")
        trade_data.setdefault("direction", "UNKNOWN")
        trade_data.setdefault("entry_price", 0.0)
        trade_data.setdefault("exit_price", 0.0)
        trade_data.setdefault("entry_reason", "Unknown")
        trade_data.setdefault("exit_reason", "Unknown")
        trade_data.setdefault("edge", 0.0)
        trade_data.setdefault("confidence", 0.0)
        trade_data.setdefault("peak_pnl", 0.0)
        trade_data.setdefault("max_dd", 0.0)
        trade_data.setdefault("hold_time", "0m 0s")
        trade_data.setdefault("lifecycle_events", [])
        trade_data.setdefault("entry_time", "")
        trade_data.setdefault("exit_time", "")
        trade_data.setdefault("final_pnl", 0.0)
        trade_data.setdefault("trade_quality", "UNKNOWN")
        
        self.trade_history.append(trade_data.copy())
        print(f"   📋 TRADE JOURNAL REGISTERED: {trade_data.get('trade_id')} | {trade_data.get('symbol')} | PnL: ₹{trade_data.get('final_pnl', 0):.2f}")
    
    # ------------------------------------------------------------------
    # RETRIEVAL METHODS
    # ------------------------------------------------------------------
    def pull(self, latest_only=True) -> Dict[str, Any]:
        """
        Pull snapshot from bridge.
        Called by UI to get latest AI state.
        """
        with self._lock:
            if latest_only:
                return self.last_snapshot.copy()
            else:
                return {
                    "latest": self.last_snapshot.copy(),
                    "history": list(self.snapshot_history.copy()),
                    "count": len(self.snapshot_history),
                    "timestamp": datetime.now().isoformat()
                }
    
    def get_latest(self) -> Optional[Dict[str, Any]]:
        """Get latest snapshot only."""
        with self._lock:
            if not self.snapshot_history:
                return None
            return self.snapshot_history[-1].copy()
    
    def get_all_snapshots(self) -> List[Dict]:
        """Get all market snapshots."""
        with self._lock:
            return list(self.snapshot_history.copy())
    
    # 🔥 PRO UPGRADE: Trade journal retrieval
    def get_trade_journals(self, limit: int = 20) -> List[Dict]:
        """Return the most recent trade journals."""
        with self._lock:
            history = list(self.trade_history)
            return history[-limit:] if history else []
    
    def get_trade_by_id(self, trade_id: str) -> Optional[Dict[str, Any]]:
        """Find a specific trade by its trade_id."""
        with self._lock:
            for trade in reversed(self.trade_history):
                if trade.get("trade_id") == trade_id:
                    return trade.copy()
        return None
    
    def get_recent_trades_summary(self, count: int = 5) -> Dict:
        """Compact summary of last N trades for dashboard widgets."""
        recent = self.get_trade_journals(count)
        summary = []
        for t in recent:
            summary.append({
                "trade_id": t.get("trade_id"),
                "symbol": t.get("symbol"),
                "direction": t.get("direction"),
                "final_pnl": t.get("final_pnl", 0),
                "hold_time": t.get("hold_time", ""),
                "trade_quality": t.get("trade_quality", ""),
                "exit_time": t.get("exit_time", "")
            })
        return {
            "trades": summary,
            "count": len(summary),
            "total_pnl": round(sum(t.get("final_pnl", 0) for t in summary), 2)
        }
    
    # ------------------------------------------------------------------
    # FORMATTED DISPLAY (unchanged)
    # ------------------------------------------------------------------
    def get_formatted_snapshot(self) -> Dict[str, Any]:
        """Get UI‑friendly formatted snapshot."""
        snapshot = self.pull()
        
        if not snapshot:
            return {
                "status": "NO_DATA", 
                "message": "Bridge empty",
                "ui_mode": "WAITING_FOR_DATA"
            }
        
        formatted = {
            "status": "LIVE",
            "timestamp": snapshot.get("_bridge_timestamp", ""),
            "ui_mode": "PHASE_2A_LIVE",
            "market": {
                "symbol": snapshot.get("symbol", "NIFTY"),
                "spot": snapshot.get("spot", 0),
                "open": snapshot.get("open", 0),
                "high": snapshot.get("high", 0),
                "low": snapshot.get("low", 0),
                "close": snapshot.get("close", 0),
                "volume": snapshot.get("volume", 0),
                "data_source": snapshot.get("data_source", "UNKNOWN"),
                "live": snapshot.get("live_data", False)
            },
            "ai_decision": {
                "status": snapshot.get("status", "NO_TRADE"),
                "edge": snapshot.get("edge", 0),
                "confidence": snapshot.get("confidence", 0),
                "hunt_mode": snapshot.get("hunt_mode", "SILENT"),
                "reason": snapshot.get("reason", "No reason"),
                "strategy": snapshot.get("strategy_type", "UNKNOWN"),
                "direction": snapshot.get("direction", "NEUTRAL"),
                "message": snapshot.get("message", "")
            },
            "context": {
                "regime": snapshot.get("regime", "UNKNOWN"),
                "time": snapshot.get("timestamp", ""),
                "market_hours": snapshot.get("market_open", False),
                "days_to_expiry": snapshot.get("days_to_expiry", 7),
                "volatility": snapshot.get("volatility", 0)
            },
            "system": {
                "phase": "2A",
                "mode": "READ_ONLY",
                "execution_allowed": False,
                "live_feed": snapshot.get("live_data", False),
                "bridge_version": "2A_PRO",
                "kotak_connected": snapshot.get("data_source") == "KOTAK_NEO"
            },
            "ui_columns": [
                {"title": "Symbol", "value": snapshot.get("symbol", "NIFTY"), "type": "text"},
                {"title": "Spot", "value": f"{snapshot.get('spot', 0):.2f}", "type": "price"},
                {"title": "AI Edge", "value": f"{snapshot.get('edge', 0):.3f}", "type": "metric"},
                {"title": "Decision", "value": snapshot.get("status", "NO_TRADE"), "type": "status"},
                {"title": "Regime", "value": snapshot.get("regime", "UNKNOWN"), "type": "tag"},
                {"title": "Live", "value": "✅" if snapshot.get("live_data") else "❌", "type": "icon"}
            ]
        }
        
        if not snapshot.get("live_data"):
            formatted["warnings"] = ["Using mock data – Kotak not connected"]
        
        return formatted
    
    # ------------------------------------------------------------------
    # UTILITY
    # ------------------------------------------------------------------
    def clear(self):
        """Clear all data (debug/emergency)."""
        with self._lock:
            self.last_snapshot = {}
            self.snapshot_history.clear()
            self.trade_history.clear()
            print("🧹 UI BRIDGE: Cleared all snapshots & trade journals")
    
    def status(self) -> Dict[str, Any]:
        """Get bridge status."""
        with self._lock:
            last_update = self.last_snapshot.get("_bridge_timestamp")
            if last_update:
                try:
                    last_time = datetime.fromisoformat(last_update.replace('Z', '+00:00'))
                    seconds_ago = (datetime.now() - last_time).total_seconds()
                    freshness = f"{seconds_ago:.1f}s ago"
                except:
                    freshness = "unknown"
            else:
                freshness = "never"
            
            return {
                "initialized": True,
                "last_update": last_update,
                "freshness": freshness,
                "snapshots_stored": len(self.snapshot_history),
                "trades_stored": len(self.trade_history),
                "mode": "READ_ONLY",
                "phase": "2A",
                "execution_blocked": True,
                "health": "GOOD" if len(self.snapshot_history) > 0 else "EMPTY"
            }
    
    def get_recent_decisions(self, limit=20):
        """Get recent AI decisions for trend analysis."""
        with self._lock:
            history_list = list(self.snapshot_history)
            recent = history_list[-limit:] if history_list else []
            
            decisions = []
            for snap in recent:
                decisions.append({
                    "time": snap.get("timestamp", ""),
                    "symbol": snap.get("symbol", ""),
                    "edge": snap.get("edge", 0),
                    "decision": snap.get("status", ""),
                    "regime": snap.get("regime", "")
                })
            
            return {
                "decisions": decisions,
                "count": len(decisions),
                "time_range": f"Last {len(decisions)} scans"
            }


# Singleton instance
ui_bridge = UISignalBridge()