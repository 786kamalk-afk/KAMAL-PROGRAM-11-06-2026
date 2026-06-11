from datetime import datetime
from copy import deepcopy
import threading

# =========================================================
# EVENT BUS
# =========================================================

from src.ai.app.core.event_bus import (
    event_bus
)

# =========================================================
# RUNTIME BRIDGE
# =========================================================

from src.ai.app.core.runtime_bridge import (
    runtime_bridge
)

# =========================================================
# ❌ REMOVED TOP-LEVEL IMPORT OF structured_memory_engine
# ✅ WILL IMPORT LAZILY INSIDE close_position()
# =========================================================

# =========================================================
# PORTFOLIO
# =========================================================

from src.ai.intelligence.risk.portfolio_manager import (
    get_portfolio_manager
)

# =========================================================


class PositionLifecycleGovernor:

    """
    =====================================================
    SINGLE SOURCE OF TRUTH
    =====================================================

    ONLY THIS SYSTEM CAN:
    - open positions
    - close positions
    - update pnl
    - update lifecycle
    - emit position events
    - synchronize runtime state
    """

    def __init__(self):

        self.positions = {}

        self.closed_positions = []

        self.position_counter = 0

        self.lock = threading.Lock()

        self.portfolio_manager = (
            get_portfolio_manager()
        )

        print(
            "🧠 PositionLifecycleGovernor ACTIVE"
        )

    # =====================================================
    # OPEN POSITION
    # =====================================================

    def open_position(
        self,
        trade_data: dict
    ):

        with self.lock:

            self.position_counter += 1

            position_id = (
                f"POS-{self.position_counter}"
            )

            position = {

                "position_id":
                    position_id,

                "symbol":
                    trade_data["symbol"],

                "side":
                    trade_data["side"],

                "quantity":
                    trade_data["quantity"],

                "entry_price":
                    trade_data["entry_price"],

                "current_price":
                    trade_data["entry_price"],

                "status":
                    "OPEN",

                "opened_at":
                    self._timestamp(),

                "strategy":
                    trade_data.get(
                        "strategy",
                        "UNKNOWN"
                    ),

                "ai_confidence":
                    trade_data.get(
                        "ai_confidence",
                        0
                    ),

                "pnl":
                    0,

                "max_profit":
                    0,

                "max_drawdown":
                    0,

                "trade_data":
                    deepcopy(trade_data)
            }

            self.positions[position_id] = position

            # =================================================
            # PORTFOLIO UPDATE
            # =================================================

            self.portfolio_manager.register_position(
                position
            )

            # =================================================
            # EVENT BUS
            # =================================================

            event_bus.emit(

                "POSITION_OPENED",

                position
            )

            # =================================================
            # UI RUNTIME
            # =================================================

            runtime_bridge.emit_ai_analysis(

                source="POSITION",

                category="OPEN",

                message=(
                    f"{position['symbol']} "
                    f"{position['side']} "
                    f"opened"
                )
            )

            print(
                f"✅ POSITION OPENED: "
                f"{position_id}"
            )

            return {

                "success": True,

                "position_id":
                    position_id,

                "position":
                    position
            }

    # =====================================================
    # CLOSE POSITION
    # =====================================================

    def close_position(
        self,
        position_id: str,
        exit_price: float,
        reason: str = "UNKNOWN"
    ):

        with self.lock:

            if position_id not in self.positions:

                return {

                    "success": False,

                    "reason":
                        "Position not found"
                }

            position = self.positions[
                position_id
            ]

            position["exit_price"] = exit_price

            position["closed_at"] = (
                self._timestamp()
            )

            position["status"] = "CLOSED"

            position["close_reason"] = reason

            pnl = self._calculate_pnl(

                position
            )

            position["pnl"] = pnl

            # =================================================
            # PORTFOLIO UPDATE
            # =================================================

            self.portfolio_manager.close_position(
                position
            )

            # =================================================
            # 🔥 FIX: LAZY IMPORT TO BREAK CIRCULAR DEPENDENCY
            # =================================================
            from src.ai.memory.structured_memory_engine import (
                structured_memory_engine
            )

            structured_memory_engine.store_trade_memory(

                trade_record=position
            )

            # =================================================
            # EVENT BUS
            # =================================================

            event_bus.emit(

                "POSITION_CLOSED",

                position
            )

            # =================================================
            # UI RUNTIME
            # =================================================

            runtime_bridge.emit_ai_analysis(

                source="POSITION",

                category="CLOSE",

                message=(
                    f"{position['symbol']} "
                    f"closed | "
                    f"PnL={pnl}"
                )
            )

            self.closed_positions.append(
                position
            )

            del self.positions[position_id]

            print(
                f"❌ POSITION CLOSED: "
                f"{position_id}"
            )

            return {

                "success": True,

                "position": position
            }

    # =====================================================
    # UPDATE MARKET PRICE
    # =====================================================

    def update_market_price(
        self,
        position_id: str,
        market_price: float
    ):

        with self.lock:

            if position_id not in self.positions:

                return

            position = self.positions[
                position_id
            ]

            position["current_price"] = (
                market_price
            )

            pnl = self._calculate_live_pnl(
                position
            )

            position["pnl"] = pnl

            if pnl > position["max_profit"]:

                position["max_profit"] = pnl

            if pnl < position["max_drawdown"]:

                position["max_drawdown"] = pnl

            # =================================================
            # EVENT BUS
            # =================================================

            event_bus.emit(

                "POSITION_UPDATED",

                position
            )

    # =====================================================
    # GET ACTIVE POSITIONS
    # =====================================================

    def get_active_positions(self):

        return deepcopy(
            self.positions
        )

    # =====================================================
    # GET CLOSED POSITIONS
    # =====================================================

    def get_closed_positions(self):

        return deepcopy(
            self.closed_positions
        )

    # =====================================================
    # POSITION SNAPSHOT
    # =====================================================

    def get_position_snapshot(self):

        return {

            "active":
                len(self.positions),

            "closed":
                len(self.closed_positions),

            "positions":
                deepcopy(self.positions)
        }

    # =====================================================
    # CALCULATE PNL
    # =====================================================

    def _calculate_pnl(
        self,
        position
    ):

        entry = position["entry_price"]

        exit_price = position["exit_price"]

        qty = position["quantity"]

        side = position["side"]

        if side.upper() == "BUY":

            return (
                exit_price - entry
            ) * qty

        return (
            entry - exit_price
        ) * qty

    # =====================================================
    # LIVE PNL
    # =====================================================

    def _calculate_live_pnl(
        self,
        position
    ):

        entry = position["entry_price"]

        current = position["current_price"]

        qty = position["quantity"]

        side = position["side"]

        if side.upper() == "BUY":

            return (
                current - entry
            ) * qty

        return (
            entry - current
        ) * qty

    # =====================================================
    # TIMESTAMP
    # =====================================================

    def _timestamp(self):

        return datetime.now().strftime(
            "%Y-%m-%d %H:%M:%S"
        )


# =========================================================
# GLOBAL SINGLETON
# =========================================================

position_lifecycle_governor = (
    PositionLifecycleGovernor()
)