"""
POSITION LIFECYCLE BRAIN – HARDENED VERSION WITH MEMORY PERSISTENCE + CAPITAL PROTECTION
🔥 Thread‑safe, strict ownership, close cleanup, memory persistence, and structured memory storage
🔥 V3.1 – Production ready with full trade journaling + profit‑lock drawdown protection
🔥 FIX: Added get_position_lifecycle_brain() factory function for scan_engine import
"""

import threading
import json
import os
from typing import Dict, List, Optional
from datetime import datetime


class PositionLifecycleBrain:
    """
    POSITION LIFECYCLE BRAIN (v3.1 – WITH STRUCTURED MEMORY + PROFIT‑LOCK DRAWDOWN)

    Role:
    - Manage already OPEN positions (thread‑safe)
    - Decide: HOLD / REDUCE / EXIT / ROLL / DO NOTHING
    - Uses market intent, time decay, PnL, expiry pressure
    - After close: cleanup active_trade_keys + persist to JSON + store in structured memory
    - **NEW** Rule 1: Profit lock – if drawdown from peak > 30% → REDUCE (capital protection)

    This engine NEVER opens new positions.
    Thread‑safe with _lock.
    """

    VERSION = "3.1_CAPITAL_PROTECTION"
    # 🔥 NEW: drawdown threshold from peak that triggers a reduce
    PROFIT_LOCK_DRAWDOWN_THRESHOLD = 0.30   # 30% drawdown from peak triggers REDUCE

    def __init__(self, broker_connector=None, persistence_file="closed_positions.json"):
        self.action = "DO_NOTHING"
        self.reasons: List[str] = []
        
        self._lock = threading.Lock()
        self.broker_connector = broker_connector
        
        self.persistence_file = persistence_file
        self._closed_positions = []
        self._load_persistence()
        
        self._structured_memory = None

        # trade_events and trade_metrics
        self.trade_events: Dict[str, List[dict]] = {}
        self.trade_metrics: Dict[str, dict] = {}
        self.trade_journal_file = "trade_journal.json"
        self._load_trade_journal()
        
        print(f"✅ PositionLifecycleBrain v{self.VERSION} initialized with lock, persistence, structured memory, pro journaling, and profit‑lock drawdown protection")

    # ------------------------------------------------------------------
    # ENTRY EVENT (unchanged)
    # ------------------------------------------------------------------
    def on_entry(self, position: Dict, edge: float, confidence: float):
        with self._lock:
            trade_id = position.get("trade_id")
            if not trade_id:
                print("⚠️ on_entry: position has no trade_id, skipping journal")
                return
            if trade_id not in self.trade_events:
                self.trade_events[trade_id] = []
            if trade_id not in self.trade_metrics:
                now = datetime.now()
                self.trade_metrics[trade_id] = {
                    "entry_time": now.isoformat(),
                    "peak_pnl_pct": 0.0,
                    "max_drawdown_pct": 0.0,
                    "edge": edge,
                    "confidence": confidence,
                    "entry_price": position.get("entry_price", 0.0),
                    "quantity": position.get("quantity", 0.0),
                    "symbol": position.get("symbol", "UNKNOWN"),
                    "direction": position.get("direction", "UNKNOWN"),
                }
            entry_event = {
                "timestamp": now.isoformat(),
                "action": "ENTRY",
                "reason": "Position opened",
                "edge": edge,
                "confidence": confidence,
                "pnl": 0.0,
                "pnl_pct": 0.0
            }
            self.trade_events[trade_id].append(entry_event)
            self._save_trade_journal()
            print(f"📌 Trade journal ENTRY recorded for {trade_id}")

    def evaluate(
        self,
        position: Dict,
        market_intent: str,
        intent_confidence: float,
        days_to_expiry: int,
        unrealized_pnl_pct: float,
        theta_state: str,
        iv_state: str,
        time_of_day: str,
        unrealized_pnl_abs: Optional[float] = None,
    ) -> Dict:
        """
        Evaluate position and decide action.
        Also updates trade journal with HOLD/REDUCE/EXIT events and peak metrics.
        **NEW** Rule 1: if peak PnL > 0 and drawdown from peak exceeds threshold → REDUCE.
        """
        with self._lock:
            self.reasons.clear()
            self.action = "DO_NOTHING"

            # ------------------------------------------------
            # HARD CAPITAL PROTECTION
            # ------------------------------------------------
            if unrealized_pnl_pct <= -0.35:
                self.action = "EXIT"
                self.reasons.append("Loss exceeded -35% (capital protection)")

            # ------------------------------------------------
            # PROFIT PROTECTION (EARLY BOOKING)
            # ------------------------------------------------
            elif unrealized_pnl_pct >= 0.40:
                self.action = "REDUCE"
                self.reasons.append("40%+ profit captured (early reduce – protect gains, free capital)")

            # ------------------------------------------------
            # MARKET INTENT CONFLICT
            # ------------------------------------------------
            if market_intent == "TAKE":
                self.action = "EXIT"
                self.reasons.append("Market intent turned TAKE")

            elif market_intent == "NEUTRAL" and intent_confidence < 0.50:
                self.action = "REDUCE"
                self.reasons.append("Intent unclear (reduce exposure)")

            # ------------------------------------------------
            # EXPIRY PRESSURE LOGIC
            # ------------------------------------------------
            if days_to_expiry <= 1:
                if unrealized_pnl_pct > 0.30:
                    self.action = "EXIT"
                    self.reasons.append("Expiry tomorrow + profit on table")
                else:
                    self.action = "ROLL"
                    self.reasons.append("Expiry tomorrow (roll position)")

            elif days_to_expiry <= 3:
                self.reasons.append("Near expiry (tight monitoring)")

            # ------------------------------------------------
            # THETA & IV INTERACTION
            # ------------------------------------------------
            if theta_state == "ACCELERATING" and iv_state == "COMPRESSING":
                if position.get("type") == "SELL":
                    self.reasons.append("Theta acceleration favorable (hold seller)")
                else:
                    self.action = "EXIT"
                    self.reasons.append("Theta decay hurting buyer")

            if iv_state == "EXPANDING" and position.get("type") == "SELL":
                self.action = "REDUCE"
                self.reasons.append("IV expansion against seller")

            # ------------------------------------------------
            # TIME OF DAY DISCIPLINE
            # ------------------------------------------------
            if time_of_day == "OPEN":
                self.reasons.append("Opening volatility (avoid impulsive exits)")
            elif time_of_day == "LATE" and unrealized_pnl_pct > 0.25:
                self.action = "EXIT"
                self.reasons.append("Late session + profits booked")

            # ------------------------------------------------------------------
            # 🔥 NEW RULE 1: PROFIT LOCK – DRAWDOWN FROM PEAK
            # ------------------------------------------------------------------
            trade_id = position.get("trade_id")
            if trade_id and trade_id in self.trade_metrics:
                peak = self.trade_metrics[trade_id].get("peak_pnl_pct", 0.0)
                if peak > 0 and unrealized_pnl_pct < peak:
                    drawdown_from_peak = (peak - unrealized_pnl_pct) / peak
                    if drawdown_from_peak >= self.PROFIT_LOCK_DRAWDOWN_THRESHOLD:
                        if self.action not in ("EXIT", "REDUCE"):
                            self.action = "REDUCE"
                            self.reasons.append(
                                f"Profit lock: -{drawdown_from_peak*100:.1f}% from peak (capital protection)"
                            )

            # ------------------------------------------------------------------
            # UPDATE TRADE JOURNAL & METRICS (existing logic)
            # ------------------------------------------------------------------
            if trade_id and trade_id in self.trade_events:
                if unrealized_pnl_abs is None:
                    entry_price = position.get("entry_price", 0)
                    quantity = position.get("quantity", 0)
                    unrealized_pnl_abs = (unrealized_pnl_pct / 100.0) * (entry_price * quantity) if entry_price and quantity else 0.0

                reason = "Flow intact"
                if self.action == "REDUCE":
                    reason = "Profit lock" if "Profit lock" in str(self.reasons) else "Risk reduction"
                elif self.action == "EXIT":
                    reason = "Flow reversal" if self.reasons else "Exit triggered"
                else:
                    reason = self.reasons[0] if self.reasons else "No specific reason"

                event = {
                    "timestamp": datetime.now().isoformat(),
                    "action": self.action,
                    "reason": reason,
                    "pnl": round(unrealized_pnl_abs, 2),
                    "pnl_pct": round(unrealized_pnl_pct, 4),
                    "market_intent": market_intent,
                    "intent_confidence": intent_confidence
                }
                self.trade_events[trade_id].append(event)

                metrics = self.trade_metrics[trade_id]
                metrics["peak_pnl_pct"] = max(metrics["peak_pnl_pct"], unrealized_pnl_pct)
                metrics["max_drawdown_pct"] = min(metrics["max_drawdown_pct"], unrealized_pnl_pct)

                self._save_trade_journal()

            return self._response()

    def _response(self) -> Dict:
        return {
            "engine": "PositionLifecycleBrain",
            "version": self.VERSION,
            "recommended_action": self.action,
            "reasons": self.reasons.copy()
        }

    def position_size(self, capital: float, confidence: float) -> float:
        with self._lock:
            base_risk = 0.01
            if confidence > 0.75:
                base_risk = 0.02
            elif confidence < 0.4:
                base_risk = 0.005
            return round(capital * base_risk, 2)

    def get_trade_metrics(self, trade_id: str) -> Optional[dict]:
        with self._lock:
            metrics = self.trade_metrics.get(trade_id)
            if metrics:
                entry_dt = datetime.fromisoformat(metrics["entry_time"])
                hold_seconds = (datetime.now() - entry_dt).total_seconds()
                return {**metrics, "hold_duration_seconds": hold_seconds}
            return None

    def get_trade_events(self, trade_id: str) -> List[dict]:
        with self._lock:
            return self.trade_events.get(trade_id, []).copy()

    # ------------------------------------------------------------------
    # PERSISTENCE
    # ------------------------------------------------------------------
    def _save_trade_journal(self):
        try:
            data = {
                "trade_events": self.trade_events,
                "trade_metrics": self.trade_metrics
            }
            with open(self.trade_journal_file, 'w') as f:
                json.dump(data, f, indent=2, default=str)
        except Exception as e:
            print(f"⚠️ Failed to save trade journal: {e}")

    def _load_trade_journal(self):
        if os.path.exists(self.trade_journal_file):
            try:
                with open(self.trade_journal_file, 'r') as f:
                    data = json.load(f)
                self.trade_events = data.get("trade_events", {})
                self.trade_metrics = data.get("trade_metrics", {})
                print(f"📂 Loaded trade journal with {len(self.trade_events)} trades")
            except Exception as e:
                print(f"⚠️ Failed to load trade journal: {e}")
                self.trade_events = {}
                self.trade_metrics = {}
        else:
            self.trade_events = {}
            self.trade_metrics = {}

    def on_position_closed(self, position: Dict, final_pnl: float, exit_price: float = None):
        with self._lock:
            symbol = position.get("symbol", "UNKNOWN")
            direction = position.get("direction", "UNKNOWN")
            trade_key = f"{symbol}_{direction}"
            
            if self.broker_connector and hasattr(self.broker_connector, 'cleanup_trade_key'):
                self.broker_connector.cleanup_trade_key(trade_key)
                print(f"🧹 PositionLifecycleBrain: Cleaned up active key: {trade_key}")
            else:
                print(f"⚠️ PositionLifecycleBrain: No broker_connector or cleanup method – key {trade_key} not cleaned")
            
            exit_price = exit_price or position.get("exit_price", position.get("current_price"))
            entry_price = position.get("entry_price", 0)
            quantity = position.get("quantity", 0)
            opened_at = position.get("opened_at", datetime.now().isoformat())
            closed_at = datetime.now().isoformat()
            strategy = position.get("strategy", "UNKNOWN")
            trade_id = position.get("trade_id", "N/A")
            
            closed_record = {
                "closed_at": closed_at,
                "symbol": symbol,
                "direction": direction,
                "entry_price": entry_price,
                "exit_price": exit_price,
                "quantity": quantity,
                "final_pnl": final_pnl,
                "final_pnl_percent": (final_pnl / (entry_price * quantity)) * 100 if entry_price and quantity else 0,
                "strategy": strategy,
                "trade_id": trade_id,
                "opened_at": opened_at
            }
            
            self._closed_positions.append(closed_record)
            self._save_persistence()
            print(f"📁 Position closed and persisted to JSON: {symbol} {direction} | PnL: ₹{final_pnl:.2f}")
            
            memory_data = {
                "symbol": symbol,
                "side": direction,
                "entry_price": entry_price,
                "exit_price": exit_price,
                "quantity": quantity,
                "pnl": final_pnl,
                "strategy": strategy,
                "opened_at": opened_at,
                "closed_at": closed_at,
                "trade_id": trade_id
            }
            
            structured_mem = self._get_structured_memory()
            if structured_mem is not None:
                try:
                    if hasattr(structured_mem, 'store_trade'):
                        structured_mem.store_trade(memory_data)
                        print(f"📝 Trade stored in StructuredMemoryEngine: {symbol} {direction}")
                    elif hasattr(structured_mem, 'record_trade'):
                        structured_mem.record_trade(memory_data)
                        print(f"📝 Trade recorded in StructuredMemoryEngine: {symbol} {direction}")
                    else:
                        print(f"⚠️ StructuredMemoryEngine has no store_trade/record_trade method")
                except Exception as e:
                    print(f"⚠️ Failed to store trade in structured memory: {e}")
            else:
                print(f"⚠️ StructuredMemoryEngine not available – trade not journaled")

            if trade_id in self.trade_metrics:
                self.trade_metrics[trade_id]["closed"] = True
                self._save_trade_journal()
                print(f"📌 Trade journal finalised for {trade_id}")

    def _get_structured_memory(self):
        if self._structured_memory is None:
            try:
                from src.ai.memory.structured_memory_engine import structured_memory_engine
                self._structured_memory = structured_memory_engine
                print("   ✅ StructuredMemoryEngine connected")
            except ImportError as e:
                print(f"   ⚠️ StructuredMemoryEngine not available: {e} - trade journaling disabled")
                self._structured_memory = None
        return self._structured_memory

    def _load_persistence(self):
        if os.path.exists(self.persistence_file):
            try:
                with open(self.persistence_file, 'r') as f:
                    self._closed_positions = json.load(f)
                print(f"📂 Loaded {len(self._closed_positions)} closed positions from {self.persistence_file}")
            except Exception as e:
                print(f"⚠️ Failed to load persistence: {e}")
                self._closed_positions = []
        else:
            self._closed_positions = []

    def _save_persistence(self):
        try:
            with open(self.persistence_file, 'w') as f:
                json.dump(self._closed_positions, f, indent=2)
        except Exception as e:
            print(f"⚠️ Failed to save persistence: {e}")

    def get_closed_positions(self) -> List[Dict]:
        with self._lock:
            return self._closed_positions.copy()

    def get_performance_summary(self) -> Dict:
        with self._lock:
            if not self._closed_positions:
                return {"total_trades": 0, "win_rate": 0, "total_pnl": 0, "avg_pnl": 0}
            total_pnl = sum(p.get("final_pnl", 0) for p in self._closed_positions)
            wins = [p for p in self._closed_positions if p.get("final_pnl", 0) > 0]
            win_rate = len(wins) / len(self._closed_positions) * 100
            return {
                "total_trades": len(self._closed_positions),
                "winning_trades": len(wins),
                "losing_trades": len(self._closed_positions) - len(wins),
                "win_rate": round(win_rate, 2),
                "total_pnl": round(total_pnl, 2),
                "avg_pnl": round(total_pnl / len(self._closed_positions), 2)
            }


def get_position_lifecycle_brain(broker_connector=None):
    return PositionLifecycleBrain(broker_connector=broker_connector)


# 🔥 LEGACY CLASS – kept for reference but not used in new runtime
class PositionLifecycleEngineLegacy:
    def __init__(self, payload):
        self.payload = payload
        self.state = "CREATED"
        self.entry_price = None
        self.exit_price = None
        self.pnl = 0.0
        self.open_qty = payload["meta"]["qty"]
        self.created_at = datetime.now()
        self.logs = []

    def on_entry(self, fill_price):
        self.entry_price = fill_price
        self.state = "OPEN"
        self._log("ENTRY", fill_price)

    def on_tick(self, ltp):
        if self.state not in ("OPEN", "MANAGING", "PARTIAL_EXIT"):
            return
        self.pnl = (ltp - self.entry_price) * self.open_qty
        self.state = "MANAGING"
        if self._hit_stop_loss(ltp):
            self.force_exit(ltp, reason="STOP_LOSS")
        elif self._hit_target(ltp):
            self.partial_exit(ltp)

    def partial_exit(self, ltp):
        exit_qty = int(self.open_qty * 0.5)
        self.open_qty -= exit_qty
        self._log("PARTIAL_EXIT", ltp, qty=exit_qty)
        self.state = "PARTIAL_EXIT"

    def force_exit(self, ltp, reason="MANUAL"):
        self.exit_price = ltp
        self.pnl = (ltp - self.entry_price) * self.open_qty
        self.state = "CLOSED"
        self._log("EXIT", ltp, reason=reason)

    def _hit_stop_loss(self, ltp):
        sl = self.payload["risk"]["stop_loss"]["value"]
        return (self.entry_price - ltp) >= sl

    def _hit_target(self, ltp):
        tgt = self.payload["risk"]["target"]["value"]
        return (ltp - self.entry_price) >= tgt

    def _log(self, event, price, **kwargs):
        self.logs.append({
            "time": datetime.now().isoformat(),
            "event": event,
            "price": price,
            "open_qty": self.open_qty,
            **kwargs
        })