from typing import Dict, Any
from datetime import datetime

# =========================================================
# STRATEGY PROMOTION
# =========================================================

from src.ai.research.strategy_promotion_engine import (
    strategy_promotion_engine
)

# =========================================================
# GOVERNANCE
# =========================================================

from src.ai.governance.execution_governance_hub import (
    execution_governance_hub
)

# =========================================================
# MASTER AI
# =========================================================

from src.ai.master.master_ai_governor import (
    master_ai_governor
)

# =========================================================
# BROKER
# =========================================================

from src.ai.broker.broker_execution_connector import (
    broker_execution_connector
)

# =========================================================
# MEMORY
# =========================================================

from src.ai.memory.structured_memory_engine import (
    structured_memory_engine
)

# =========================================================
# OBSERVABILITY
# =========================================================

from src.ai.app.core.runtime_bridge import (
    runtime_bridge
)

# =========================================================


class LiveExecutionPromotionBridge:

    """
    =====================================================
    LIVE EXECUTION PROMOTION BRIDGE
    =====================================================

    Responsibilities:
    - paper → live deployment
    - strategy runtime activation
    - governance integration
    - broker execution bridge
    - runtime health monitoring
    - emergency shutdown
    - live strategy lifecycle
    """

    def __init__(self):

        # =================================================
        # ACTIVE LIVE STRATEGIES
        # =================================================

        self.live_runtime_registry = {}

        self.live_strategy_health = {}

        self.live_trade_history = []

        self.emergency_mode = False

        print(
            "🚀 LiveExecutionPromotionBridge initialized"
        )

    # =====================================================
    # ACTIVATE LIVE STRATEGY
    # =====================================================

    def activate_live_strategy(
        self,
        strategy_id: str,
        trader_name: str = "TRADER"
    ) -> Dict[str, Any]:

        try:

            # =================================================
            # PROMOTION ENGINE VALIDATION
            # =================================================

            promotion = (
                strategy_promotion_engine
                .trader_confirm_live_activation(

                    strategy_id=strategy_id,

                    trader_name=trader_name
                )
            )

            if not promotion.get("success"):

                return {

                    "success": False,

                    "reason":
                        promotion.get("reason")
                }

            # =================================================
            # FETCH STRATEGY
            # =================================================

            strategy = (

                strategy_promotion_engine
                .live_strategies
                .get(strategy_id)
            )

            if not strategy:

                return {

                    "success": False,

                    "reason":
                        "Strategy activation failed"
                }

            strategy_name = strategy[
                "strategy_name"
            ]

            # =================================================
            # REGISTER LIVE RUNTIME
            # =================================================

            self.live_runtime_registry[
                strategy_id
            ] = {

                "strategy":
                    strategy,

                "runtime_state":
                    "LIVE_ACTIVE",

                "activation_time":
                    self._timestamp(),

                "activated_by":
                    trader_name,

                "trades_executed":
                    0,

                "runtime_health":
                    "STABLE"
            }

            # =================================================
            # HEALTH TRACKER
            # =================================================

            self.live_strategy_health[
                strategy_id
            ] = {

                "confidence":
                    strategy["metrics"][
                        "confidence_score"
                    ],

                "risk_level":
                    "MODERATE",

                "execution_quality":
                    "GOOD",

                "broker_health":
                    "CONNECTED",

                "last_runtime_check":
                    self._timestamp()
            }

            # =================================================
            # MEMORY
            # =================================================

            structured_memory_engine.store_strategy_observation({

                "strategy":
                    strategy_name,

                "event":
                    "LIVE_RUNTIME_ACTIVATED",

                "trader":
                    trader_name
            })

            # =================================================
            # OBSERVABILITY
            # =================================================

            runtime_bridge.emit_ai_analysis(

                source="LiveBridge",

                category="LIVE_RUNTIME",

                message=(
                    f"{strategy_name} "
                    f"connected to LIVE runtime"
                )
            )

            # =================================================

            return {

                "success": True,

                "strategy":
                    strategy_name,

                "runtime_state":
                    "LIVE_ACTIVE"
            }

        except Exception as e:

            return {

                "success": False,

                "reason": str(e)
            }

    # =====================================================
    # EXECUTE LIVE TRADE
    # =====================================================

    def execute_live_trade(
        self,
        strategy_id: str,
        trade_plan: Dict[str, Any]
    ):

        try:

            if self.emergency_mode:

                return {

                    "success": False,

                    "reason":
                        "Emergency mode active"
                }

            if strategy_id not in self.live_runtime_registry:

                return {

                    "success": False,

                    "reason":
                        "Strategy not LIVE"
                }

            # =================================================
            # MASTER AI REVIEW
            # =================================================

            ai_review = (
                master_ai_governor
                .review_trade_execution(
                    trade_plan
                )
            )

            if not ai_review.get(
                "approved"
            ):

                return {

                    "success": False,

                    "reason":
                        ai_review.get("reason")
                }

            # =================================================
            # GOVERNANCE APPROVAL
            # =================================================

            governance = (
                execution_governance_hub
                .govern_trade_execution(
                    trade_plan
                )
            )

            if not governance.get(
                "approved"
            ):

                return {

                    "success": False,

                    "reason":
                        governance.get("reason")
                }

            # =================================================
            # BROKER EXECUTION
            # =================================================

            broker_result = (
                broker_execution_connector
                .place_order(
                    governance
                )
            )

            if not broker_result.get(
                "success"
            ):

                return {

                    "success": False,

                    "reason":
                        broker_result.get("reason")
                }

            # =================================================
            # RUNTIME UPDATE
            # =================================================

            self.live_runtime_registry[
                strategy_id
            ]["trades_executed"] += 1

            # =================================================
            # HISTORY
            # =================================================

            self.live_trade_history.append({

                "strategy_id":
                    strategy_id,

                "trade_plan":
                    trade_plan,

                "broker_result":
                    broker_result,

                "timestamp":
                    self._timestamp()
            })

            # =================================================
            # OBSERVABILITY
            # =================================================

            runtime_bridge.emit_ai_analysis(

                source="LiveBridge",

                category="LIVE_EXECUTION",

                message=(
                    f"{trade_plan.get('symbol')} "
                    f"executed LIVE"
                )
            )

            # =================================================

            return {

                "success": True,

                "broker_result":
                    broker_result
            }

        except Exception as e:

            return {

                "success": False,

                "reason": str(e)
            }

    # =====================================================
    # MONITOR LIVE HEALTH
    # =====================================================

    def monitor_live_health(self):

        try:

            for strategy_id, runtime in (

                self.live_runtime_registry.items()
            ):

                health = self.live_strategy_health[
                    strategy_id
                ]

                trades = runtime[
                    "trades_executed"
                ]

                # -------------------------------------------------

                if trades >= 50:

                    health[
                        "risk_level"
                    ] = "ELEVATED"

                # -------------------------------------------------

                runtime_bridge.emit_ai_analysis(

                    source="LiveBridge",

                    category="HEALTH",

                    message=(
                        f"{strategy_id} | "
                        f"Health="
                        f"{health['risk_level']}"
                    )
                )

        except Exception as e:

            runtime_bridge.emit_ai_analysis(

                source="LiveBridge",

                category="HEALTH_ERROR",

                message=str(e)
            )

    # =====================================================
    # EMERGENCY SHUTDOWN
    # =====================================================

    def emergency_shutdown(
        self,
        reason: str
    ):

        self.emergency_mode = True

        runtime_bridge.emit_ai_analysis(

            source="LiveBridge",

            category="EMERGENCY",

            message=(
                f"Emergency shutdown | "
                f"{reason}"
            )
        )

        return {

            "success": True,

            "emergency_mode": True
        }

    # =====================================================
    # RESUME OPERATIONS
    # =====================================================

    def resume_operations(self):

        self.emergency_mode = False

        runtime_bridge.emit_ai_analysis(

            source="LiveBridge",

            category="RESUME",

            message="Live operations resumed"
        )

        return {

            "success": True
        }

    # =====================================================
    # DISABLE STRATEGY
    # =====================================================

    def disable_live_strategy(
        self,
        strategy_id: str,
        reason: str
    ):

        if strategy_id not in self.live_runtime_registry:

            return {

                "success": False
            }

        runtime = self.live_runtime_registry.pop(
            strategy_id
        )

        strategy_name = runtime[
            "strategy"
        ]["strategy_name"]

        strategy_promotion_engine.suspend_strategy(

            strategy_id,

            reason
        )

        runtime_bridge.emit_ai_analysis(

            source="LiveBridge",

            category="DISABLE",

            message=(
                f"{strategy_name} disabled | "
                f"{reason}"
            )
        )

        return {

            "success": True
        }

    # =====================================================
    # SNAPSHOT
    # =====================================================

    def get_live_runtime_snapshot(self):

        return {

            "live_strategies":
                len(self.live_runtime_registry),

            "live_trade_history":
                len(self.live_trade_history),

            "emergency_mode":
                self.emergency_mode,

            "health":
                self.live_strategy_health
        }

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

live_execution_promotion_bridge = (
    LiveExecutionPromotionBridge()
)