# src/ai/app/core/runtime_bridge.py - FINAL LOCKED (DEBUG PRINTS REMOVED)
# 🔥 RuntimeBridge = EVENT EMITTER ONLY + STATE ACCESSOR (copies)
# 🔥 ONLY listens to event_bus.emit(...) patterns
# 🔥 NO direct UI updates (ui.update, etc.)
# 🔥 NO pattern violations
# 🔥 PATCHED: emit_position_opened() adds to app_state FIRST (silent)

from src.ai.app.core.event_bus import (
    event_bus
)

from src.ai.app.core.events import (
    POSITION_OPENED,
    POSITION_UPDATED,
    POSITION_CLOSED,
    ENTRY_SIGNAL,
    EXIT_SIGNAL,
    REDUCE_SIGNAL,
    AI_ANALYSIS,
)

from src.ai.app.core.system_logger import (
    system_logger
)

from src.ai.app.core.app_state import (
    app_state
)

from datetime import datetime   # 🔥 ADDED for exit_time


class RuntimeBridge:

    """
    =================================================

    SHARPE-X RUNTIME BRIDGE

    PURPOSE:
    --------
    Central bridge between:

        REAL BACKEND RUNTIME
                ↓
          Event Translation
                ↓
             EventBus
                ↓
             AppState
                ↓
             AI Terminal

    =================================================

    RESPONSIBILITIES:
    -----------------
    - Runtime observability
    - Backend → UI event translation (via event_bus.emit)
    - AI cognition propagation
    - Position lifecycle sync
    - Strategy signal visibility
    - Centralized system instrumentation
    - **Provide snapshot access to positions (copies only)**

    🔥 STRICT RULE: 
       - ONLY emit events via event_bus.emit()
       - NO direct ui.update() or UI manipulation
       - NO patterns that bypass event_bus
       - get_positions() returns copies, not live references

    =================================================
    """

    def __init__(self):

        self.initialized = False

        self.attach()

    # =================================================
    # INITIALIZE
    # =================================================

    def attach(self):

        if self.initialized:
            return

        self.initialized = True

        system_logger.log(
            "BRIDGE",
            "RuntimeBridge initialized (EVENT EMITTER ONLY + STATE COPIES)"
        )

    # =================================================
    # ENTRY SIGNAL
    # =================================================

    def emit_entry_signal(
        self,
        symbol,
        strategy,
        confidence=None,
        metadata=None
    ):

        payload = {
            "symbol": symbol,
            "strategy": strategy,
            "confidence": confidence,
            "metadata": metadata or {}
        }

        # 🔥 ONLY event_bus.emit - NO UI
        event_bus.emit(ENTRY_SIGNAL, payload)

        system_logger.log(
            "ENTRY",
            f"{symbol} | Strategy={strategy} | Confidence={confidence}"
        )

    # =================================================
    # EXIT SIGNAL
    # =================================================

    def emit_exit_signal(
        self,
        symbol,
        reason,
        metadata=None
    ):

        payload = {
            "symbol": symbol,
            "reason": reason,
            "metadata": metadata or {}
        }

        # 🔥 ONLY event_bus.emit - NO UI
        event_bus.emit(EXIT_SIGNAL, payload)

        system_logger.log(
            "EXIT",
            f"{symbol} | Reason={reason}"
        )

    # =================================================
    # REDUCE SIGNAL
    # =================================================

    def emit_reduce_signal(
        self,
        symbol,
        reduction_reason,
        metadata=None
    ):

        payload = {
            "symbol": symbol,
            "reason": reduction_reason,
            "metadata": metadata or {}
        }

        # 🔥 ONLY event_bus.emit - NO UI
        event_bus.emit(REDUCE_SIGNAL, payload)

        system_logger.log(
            "REDUCE",
            f"{symbol} | Reason={reduction_reason}"
        )

    # =================================================
    # POSITION OPENED (🔥 PATCHED - SOURCE OF TRUTH, NO PRINT)
    # =================================================

    def emit_position_opened(
        self,
        position
    ):
        # 🔥 CRITICAL: Add to app_state BEFORE event emit
        app_state.add_active_position(position)
        # 🔥 DEBUG PRINT REMOVED

        payload = {
            "symbol": position.get("symbol"),
            "entry_price": position.get("entry_price"),
            "quantity": position.get("quantity"),
            "strategy": position.get("strategy"),
            "strike": position.get("strike"),
            "option_type": position.get("direction"),
            "sl": position.get("sl"),
            "target": position.get("target")
        }

        # 🔥 ONLY event_bus.emit - NO UI
        event_bus.emit(POSITION_OPENED, payload)

        system_logger.log(
            "POSITION",
            f"OPENED | {payload['symbol']} | Entry={payload['entry_price']}"
        )

    # =================================================
    # POSITION UPDATED
    # =================================================

    def emit_position_updated(
        self,
        position
    ):

        payload = {
            "symbol": position.get("symbol"),
            "current_price": position.get("current_price", 0),
            "pnl": position.get("pnl", 0),
            "quantity": position.get("quantity", 0),
            "sl": position.get("sl", 0),
            "target": position.get("target", 0),
            "ai_reason": position.get(
                "ai_reason",
                "Bhai momentum monitor kar raha hu 😈"
            )
        }

        # 🔥 ONLY event_bus.emit - NO UI
        event_bus.emit(POSITION_UPDATED, payload)

        system_logger.log(
            "LIVE",
            f"{payload['symbol']} | LTP={payload['current_price']} | PnL={round(payload['pnl'], 2)}"
        )

    # =================================================
    # POSITION CLOSED (🔥 UPDATED - REMOVE FROM ACTIVE + ADD TO CLOSED)
    # =================================================

    def emit_position_closed(
        self,
        position,
        final_pnl,
        exit_reason,
        exit_price=None
    ):
        # 1. Remove from active positions
        app_state.remove_active_position(position.get("symbol"))

        # 2. Add to closed positions
        closed_record = {
            "symbol": position.get("symbol"),
            "entry_price": position.get("entry_price"),
            "exit_price": exit_price,
            "quantity": position.get("quantity"),
            "final_pnl": final_pnl,
            "exit_reason": exit_reason,
            "strategy": position.get("strategy"),
            "exit_time": datetime.now().isoformat()
        }
        app_state.add_closed_position(closed_record)

        # 3. Emit event
        payload = {
            "symbol": position.get("symbol"),
            "final_pnl": final_pnl,
            "exit_reason": exit_reason,
            "exit_price": exit_price
        }

        # 🔥 ONLY event_bus.emit - NO UI
        event_bus.emit(POSITION_CLOSED, payload)

        system_logger.log(
            "POSITION",
            f"CLOSED | {payload['symbol']} | PnL={round(final_pnl, 2)}"
        )

    # =================================================
    # AI ANALYSIS
    # =================================================

    def emit_ai_analysis(
        self,
        category,
        message,
        metadata=None
    ):

        payload = {
            "category": category,
            "message": message,
            "metadata": metadata or {}
        }

        # 🔥 ONLY event_bus.emit - NO UI
        event_bus.emit(AI_ANALYSIS, payload)

        # AppState is allowed (state management, not UI)
        app_state.add_ai_event(f"[{category}] {message}")

        system_logger.log(
            "AI",
            f"[{category}] {message}"
        )

    # =================================================
    # SCAN EVENT
    # =================================================

    def emit_scan_event(
        self,
        message
    ):
        # 🔥 NO UI - just logging
        system_logger.log("SCAN", message)

    # =================================================
    # RISK EVENT
    # =================================================

    def emit_risk_event(
        self,
        message
    ):
        # 🔥 NO UI - just logging
        system_logger.log("RISK", message)

    # =================================================
    # SAFETY EVENT
    # =================================================

    def emit_safety_event(
        self,
        message
    ):
        # 🔥 NO UI - just logging
        system_logger.log("SAFETY", message)

    # =================================================
    # BRAIN EVENT
    # =================================================

    def emit_brain_event(
        self,
        message
    ):
        # 🔥 NO UI - just logging
        system_logger.log("BRAIN", message)

    # =================================================
    # 🔥🔥🔥 CRITICAL: POSITION ACCESSOR (RETURNS COPY, NO DEBUG)
    # =================================================

    def get_positions(self):
        """
        Returns a SNAPSHOT COPY of active positions from app_state.
        This prevents UI from accidentally mutating the live runtime state.
        """
        # 🔥 DEBUG PRINT REMOVED
        return [dict(pos) for pos in app_state.active_positions]

    # =================================================
    # 🔥🔥🔥 TRADE EXECUTION EVENT EMITTER
    # =================================================

    def emit_trade_execution(self, trade):
        """
        Emit trade execution event (FIX)
        """
        print(f"[EVENT] Trade executed: {trade}")
        system_logger.log("EXECUTION", f"Trade executed: {trade}")


# =================================================
# GLOBAL SINGLETON
# =================================================

runtime_bridge = RuntimeBridge()