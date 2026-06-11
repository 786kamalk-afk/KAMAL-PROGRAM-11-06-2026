from datetime import datetime
from typing import Dict, Any, List
import uuid


# =========================================================
# EXECUTION AUDIT LAYER
# =========================================================

class ExecutionAuditLayer:

    """
    =====================================================
    ADVANCED EXECUTION AUDIT LAYER
    =====================================================

    Responsibilities:
    - order lifecycle tracking
    - broker transparency
    - rejection analysis
    - fill tracking
    - slippage monitoring
    - execution governance
    - audit journaling
    - trader observability
    """

    def __init__(self):

        # -------------------------------------------------

        self.execution_log: List[Dict] = []

        self.active_orders = {}

        self.completed_orders = {}

        self.rejected_orders = {}

        self.execution_stats = {

            "orders_sent": 0,

            "orders_filled": 0,

            "orders_rejected": 0,

            "avg_slippage": 0,

            "broker_failures": 0
        }

        print(
            "🧾 ExecutionAuditLayer initialized"
        )

    # =====================================================
    # CREATE EXECUTION RECORD
    # =====================================================

    def create_execution_record(
        self,
        symbol: str,
        side: str,
        quantity: int,
        expected_price: float,
        strategy: str,
        market_context: Dict[str, Any]
    ) -> str:

        execution_id = str(
            uuid.uuid4()
        )[:12]

        record = {

            "execution_id": execution_id,

            "timestamp":
                self._timestamp(),

            "symbol":
                symbol,

            "side":
                side,

            "quantity":
                quantity,

            "expected_price":
                expected_price,

            "strategy":
                strategy,

            "market_context":
                market_context,

            "status":
                "CREATED",

            "broker_order_id":
                None,

            "fill_price":
                None,

            "slippage":
                0,

            "rejection_reason":
                None
        }

        self.active_orders[
            execution_id
        ] = record

        self.execution_log.append(
            record.copy()
        )

        return execution_id

    # =====================================================
    # ORDER SENT
    # =====================================================

    def mark_order_sent(
        self,
        execution_id: str
    ):

        order = self.active_orders.get(
            execution_id
        )

        if not order:

            return

        order["status"] = "ORDER_SENT"

        order["sent_timestamp"] = (
            self._timestamp()
        )

        self.execution_stats[
            "orders_sent"
        ] += 1

        self._log_event(
            execution_id,
            "📤 Order sent to broker"
        )

    # =====================================================
    # BROKER ACKNOWLEDGED
    # =====================================================

    def broker_acknowledged(
        self,
        execution_id: str,
        broker_order_id: str
    ):

        order = self.active_orders.get(
            execution_id
        )

        if not order:

            return

        order["status"] = (
            "BROKER_ACKNOWLEDGED"
        )

        order["broker_order_id"] = (
            broker_order_id
        )

        self._log_event(
            execution_id,
            f"🏦 Broker acknowledged order | BrokerID={broker_order_id}"
        )

    # =====================================================
    # ORDER FILLED
    # =====================================================

    def mark_order_filled(
        self,
        execution_id: str,
        fill_price: float
    ):

        order = self.active_orders.get(
            execution_id
        )

        if not order:

            return

        expected_price = order.get(
            "expected_price",
            0
        )

        slippage = abs(
            fill_price - expected_price
        )

        order["status"] = "FILLED"

        order["fill_price"] = fill_price

        order["slippage"] = slippage

        order["fill_timestamp"] = (
            self._timestamp()
        )

        # -------------------------------------------------

        self.completed_orders[
            execution_id
        ] = order

        # -------------------------------------------------

        self.execution_stats[
            "orders_filled"
        ] += 1

        self._update_avg_slippage()

        # -------------------------------------------------

        self._log_event(
            execution_id,
            f"✅ Order filled @ {fill_price}"
        )

    # =====================================================
    # ORDER REJECTED
    # =====================================================

    def mark_order_rejected(
        self,
        execution_id: str,
        reason: str
    ):

        order = self.active_orders.get(
            execution_id
        )

        if not order:

            return

        order["status"] = "REJECTED"

        order["rejection_reason"] = (
            reason
        )

        order["rejected_timestamp"] = (
            self._timestamp()
        )

        # -------------------------------------------------

        self.rejected_orders[
            execution_id
        ] = order

        # -------------------------------------------------

        self.execution_stats[
            "orders_rejected"
        ] += 1

        # -------------------------------------------------

        self._log_event(
            execution_id,
            f"❌ Order rejected | {reason}"
        )

    # =====================================================
    # ORDER CANCELLED
    # =====================================================

    def mark_order_cancelled(
        self,
        execution_id: str,
        reason: str = "Manual cancel"
    ):

        order = self.active_orders.get(
            execution_id
        )

        if not order:

            return

        order["status"] = "CANCELLED"

        order["cancel_reason"] = reason

        order["cancel_timestamp"] = (
            self._timestamp()
        )

        self._log_event(
            execution_id,
            f"🚫 Order cancelled | {reason}"
        )

    # =====================================================
    # EXECUTION QUALITY
    # =====================================================

    def get_execution_quality_report(self):

        total = max(
            self.execution_stats[
                "orders_sent"
            ],
            1
        )

        fill_rate = (

            self.execution_stats[
                "orders_filled"
            ]

            / total

        ) * 100

        reject_rate = (

            self.execution_stats[
                "orders_rejected"
            ]

            / total

        ) * 100

        return {

            "orders_sent":
                self.execution_stats[
                    "orders_sent"
                ],

            "orders_filled":
                self.execution_stats[
                    "orders_filled"
                ],

            "orders_rejected":
                self.execution_stats[
                    "orders_rejected"
                ],

            "fill_rate_pct":
                round(fill_rate, 2),

            "reject_rate_pct":
                round(reject_rate, 2),

            "avg_slippage":
                round(
                    self.execution_stats[
                        "avg_slippage"
                    ],
                    2
                )
        }

    # =====================================================
    # FULL SNAPSHOT
    # =====================================================

    def get_full_execution_snapshot(self):

        return {

            "active_orders":
                self.active_orders,

            "completed_orders":
                self.completed_orders,

            "rejected_orders":
                self.rejected_orders,

            "stats":
                self.get_execution_quality_report()
        }

    # =====================================================
    # EVENT LOGGING
    # =====================================================

    def _log_event(
        self,
        execution_id: str,
        message: str
    ):

        print(
            f"[EXECUTION] "
            f"{execution_id} | "
            f"{message}"
        )

    # =====================================================
    # AVG SLIPPAGE
    # =====================================================

    def _update_avg_slippage(self):

        filled = [

            x.get("slippage", 0)

            for x in
            self.completed_orders.values()
        ]

        if not filled:

            return

        self.execution_stats[
            "avg_slippage"
        ] = (

            sum(filled)
            / len(filled)
        )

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

execution_audit_layer = (
    ExecutionAuditLayer()
)