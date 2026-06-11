# app_state.py
# 🔥 THIRD FIX: Ensures active_positions.append() on position open
# V1.1 - Added add_active_position() method

from dataclasses import dataclass, field
from typing import Dict, List, Any
import threading


@dataclass
class AppState:
    """
    Global live application state.
    Shared between runtime, UI and AI.
    """

    # -------------------------------------------------
    # Runtime status
    # -------------------------------------------------

    runtime_status: Dict[str, Any] = field(default_factory=dict)

    # -------------------------------------------------
    # Positions
    # -------------------------------------------------

    active_positions: List[Dict] = field(default_factory=list)

    closed_positions: List[Dict] = field(default_factory=list)

    # -------------------------------------------------
    # AI feed
    # -------------------------------------------------

    ai_feed: List[Dict] = field(default_factory=list)

    # -------------------------------------------------
    # Trade lifecycle feed
    # -------------------------------------------------

    trade_feed: List[Dict] = field(default_factory=list)

    # -------------------------------------------------
    # Memory feed
    # -------------------------------------------------

    memory_feed: List[Dict] = field(default_factory=list)

    # -------------------------------------------------
    # Portfolio metrics
    # -------------------------------------------------

    portfolio_metrics: Dict[str, Any] = field(default_factory=dict)

    # -------------------------------------------------
    # System logs
    # -------------------------------------------------

    system_logs: List[str] = field(default_factory=list)

    # -------------------------------------------------
    # Logs (legacy compatibility)
    # -------------------------------------------------

    logs: List[str] = field(default_factory=list)

    # -------------------------------------------------
    # Thread lock
    # -------------------------------------------------

    _lock: threading.Lock = field(default_factory=threading.Lock)

    def __init__(self):
        # Ensure all fields are properly initialized
        self.runtime_status = {}
        self.active_positions = []
        self.closed_positions = []
        self.ai_feed = []
        self.trade_feed = []
        self.memory_feed = []
        self.portfolio_metrics = {}
        self.system_logs = []
        self.logs = []
        self._lock = threading.Lock()

    # =================================================
    # ACTIVE POSITIONS
    # =================================================

    def update_active_positions(self, positions):
        """
        Replace the entire active positions list.
        Used for batch updates or sync.
        """
        with self._lock:
            self.active_positions = positions
            print(f"📈 AppState updated active_positions: {len(positions)}")

    # ========== 🔥 NEW: Append a single active position ==========
    def add_active_position(self, position: Dict) -> None:
        """
        Append a newly opened position to active_positions.
        Called immediately after trade execution success.
        """
        with self._lock:
            self.active_positions.append(position)
            print(f"✅ Active position added: {position.get('symbol')} | side={position.get('side')} | qty={position.get('quantity')}")

    # =================================================
    # CLOSED POSITIONS
    # =================================================

    def add_closed_position(self, position):
        with self._lock:
            self.closed_positions.append(position)
            print(f"📦 Closed position added: {position.get('symbol')}")

    # =================================================
    # TRADE EVENTS
    # =================================================

    def add_trade_event(self, event):
        with self._lock:
            self.trade_feed.append(event)
            print(f"⚡ Trade event added: {event.get('type')}")

    # =================================================
    # AI EVENTS
    # =================================================

    def add_ai_event(self, event):
        with self._lock:
            self.ai_feed.append(event)
            print("🧠 AI event added")

    # =================================================
    # MEMORY EVENTS
    # =================================================

    def add_memory_event(self, event):
        with self._lock:
            self.memory_feed.append(event)
            print("📦 Memory event added")

    # =================================================
    # PORTFOLIO METRICS
    # =================================================

    def update_portfolio_metrics(self, metrics):
        with self._lock:
            self.portfolio_metrics = metrics
            print("📊 Portfolio metrics updated")

    # =================================================
    # SYSTEM LOGS
    # =================================================

    def add_system_log(self, log_message: str):
        with self._lock:
            self.system_logs.append(log_message)
            self.logs.append(log_message)
            print(f"📝 System log: {log_message[:80]}...")


# -------------------------------------------------
# Global singleton
# -------------------------------------------------

app_state = AppState()