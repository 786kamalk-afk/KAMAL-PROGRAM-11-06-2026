from typing import Dict, Any
from datetime import datetime

# =========================================================
# STRATEGY LAB
# =========================================================

from src.ai.research.strategy_research_lab import (
    strategy_research_lab
)

# =========================================================
# MASTER AI
# =========================================================

from src.ai.master.master_ai_governor import (
    master_ai_governor
)

# =========================================================
# MEMORY
# =========================================================

from src.ai.memory.structured_memory_engine import (
    structured_memory_engine
)

# =========================================================
# GOVERNANCE
# =========================================================

from src.ai.governance.execution_governance_hub import (
    execution_governance_hub
)

# =========================================================
# OBSERVABILITY
# =========================================================

from src.ai.app.core.runtime_bridge import (
    runtime_bridge
)

# =========================================================


class StrategyPromotionEngine:

    """
    =====================================================
    STRATEGY PROMOTION ENGINE
    =====================================================

    Responsibilities:
    - paper → live promotion
    - trader confirmation governance
    - live activation
    - confidence monitoring
    - degradation detection
    - auto suspension
    - emergency rollback
    - lifecycle governance
    """

    def __init__(self):

        # =================================================
        # STRATEGY STATES
        # =================================================

        self.live_strategies = {}

        self.paper_strategies = {}

        self.suspended_strategies = {}

        self.retired_strategies = {}

        self.strategy_health = {}

        self.strategy_runtime = {}

        # =================================================

        self.min_live_confidence = 70

        self.max_live_drawdown_pct = 15

        self.min_live_win_rate = 52

        print(
            "🚀 StrategyPromotionEngine initialized"
        )

    # =====================================================
    # TRADER CONFIRMATION
    # =====================================================

    def trader_confirm_live_activation(
        self,
        strategy_id: str,
        trader_name: str = "TRADER"
    ) -> Dict[str, Any]:

        strategy = (
            strategy_research_lab
            .get_strategy_details(
                strategy_id
            )
        )

        if not strategy:

            return {

                "success": False,

                "reason":
                    "Strategy not found"
            }

        # =================================================
        # VALIDATION
        # =================================================

        promotion_check = (
            strategy_research_lab
            .evaluate_promotion(
                strategy_id
            )
        )

        if not promotion_check.get(
            "approved"
        ):

            return {

                "success": False,

                "reason":
                    "Strategy not promotion ready"
            }

        # =================================================
        # MASTER AI REVIEW
        # =================================================

        ai_review = (
            self._master_ai_review(
                strategy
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
        # ACTIVATE LIVE
        # =================================================

        strategy["status"] = (
            "LIVE_ACTIVE"
        )

        strategy["live_activated_at"] = (
            self._timestamp()
        )

        strategy["activated_by"] = (
            trader_name
        )

        self.live_strategies[
            strategy_id
        ] = strategy

        # =================================================
        # HEALTH TRACKER
        # =================================================

        self.strategy_health[
            strategy_id
        ] = {

            "confidence":
                strategy["metrics"][
                    "confidence_score"
                ],

            "drawdown": 0,

            "runtime_health":
                "STABLE",

            "monitoring":
                True,

            "last_check":
                self._timestamp()
        }

        # =================================================
        # MEMORY
        # =================================================

        structured_memory_engine.store_strategy_observation({

            "strategy":
                strategy["strategy_name"],

            "event":
                "LIVE_ACTIVATION",

            "confidence":
                strategy["metrics"][
                    "confidence_score"
                ],

            "timestamp":
                self._timestamp()
        })

        # =================================================
        # OBSERVABILITY
        # =================================================

        runtime_bridge.emit_ai_analysis(

            source="PromotionEngine",

            category="LIVE_ACTIVATION",

            message=(
                f"{strategy['strategy_name']} "
                f"activated LIVE by "
                f"{trader_name}"
            )
        )

        # =================================================

        return {

            "success": True,

            "status":
                "LIVE_ACTIVE",

            "strategy":
                strategy["strategy_name"]
        }

    # =====================================================
    # MONITOR LIVE STRATEGY
    # =====================================================

    def monitor_live_strategy(
        self,
        strategy_id: str,
        latest_trade: Dict[str, Any]
    ):

        if strategy_id not in self.live_strategies:

            return

        strategy = self.live_strategies[
            strategy_id
        ]

        health = self.strategy_health[
            strategy_id
        ]

        pnl = latest_trade.get(
            "pnl",
            0
        )

        metrics = strategy["metrics"]

        # =================================================
        # UPDATE METRICS
        # =================================================

        metrics["total_pnl"] += pnl

        if pnl > 0:

            metrics["wins"] += 1

        else:

            metrics["losses"] += 1

        metrics["trades"] += 1

        metrics["win_rate"] = round(

            (
                metrics["wins"]
                /
                max(metrics["trades"], 1)
            ) * 100,

            2
        )

        # =================================================
        # CONFIDENCE
        # =================================================

        health["confidence"] = (
            self._calculate_live_confidence(
                metrics
            )
        )

        # =================================================
        # AUTO SUSPEND
        # =================================================

        if (

            health["confidence"]
            <
            self.min_live_confidence

        ):

            return self.suspend_strategy(

                strategy_id,

                "Confidence collapse"
            )

        if (

            metrics["win_rate"]
            <
            self.min_live_win_rate

        ):

            return self.suspend_strategy(

                strategy_id,

                "Win rate degraded"
            )

        # =================================================
        # OBSERVABILITY
        # =================================================

        runtime_bridge.emit_ai_analysis(

            source="PromotionEngine",

            category="LIVE_MONITOR",

            message=(
                f"{strategy['strategy_name']} | "
                f"Confidence="
                f"{health['confidence']}%"
            )
        )

    # =====================================================
    # SUSPEND STRATEGY
    # =====================================================

    def suspend_strategy(
        self,
        strategy_id: str,
        reason: str
    ):

        if strategy_id not in self.live_strategies:

            return {

                "success": False
            }

        strategy = self.live_strategies.pop(
            strategy_id
        )

        strategy["status"] = "SUSPENDED"

        strategy["suspend_reason"] = (
            reason
        )

        strategy["suspended_at"] = (
            self._timestamp()
        )

        self.suspended_strategies[
            strategy_id
        ] = strategy

        # =================================================
        # MEMORY
        # =================================================

        structured_memory_engine.store_strategy_observation({

            "strategy":
                strategy["strategy_name"],

            "event":
                "SUSPENDED",

            "reason":
                reason
        })

        # =================================================
        # OBSERVABILITY
        # =================================================

        runtime_bridge.emit_ai_analysis(

            source="PromotionEngine",

            category="SUSPEND",

            message=(
                f"{strategy['strategy_name']} "
                f"suspended | "
                f"{reason}"
            )
        )

        return {

            "success": True,

            "status":
                "SUSPENDED"
        }

    # =====================================================
    # RETIRE STRATEGY
    # =====================================================

    def retire_strategy(
        self,
        strategy_id: str,
        reason: str
    ):

        strategy = None

        if strategy_id in self.live_strategies:

            strategy = self.live_strategies.pop(
                strategy_id
            )

        elif strategy_id in self.suspended_strategies:

            strategy = (
                self.suspended_strategies.pop(
                    strategy_id
                )
            )

        if not strategy:

            return {

                "success": False
            }

        strategy["status"] = "RETIRED"

        strategy["retired_reason"] = (
            reason
        )

        strategy["retired_at"] = (
            self._timestamp()
        )

        self.retired_strategies[
            strategy_id
        ] = strategy

        runtime_bridge.emit_ai_analysis(

            source="PromotionEngine",

            category="RETIRE",

            message=(
                f"{strategy['strategy_name']} "
                f"retired | "
                f"{reason}"
            )
        )

        return {

            "success": True,

            "status":
                "RETIRED"
        }

    # =====================================================
    # MASTER AI REVIEW
    # =====================================================

    def _master_ai_review(
        self,
        strategy
    ):

        metrics = strategy.get(
            "metrics",
            {}
        )

        confidence = metrics.get(
            "confidence_score",
            0
        )

        win_rate = metrics.get(
            "win_rate",
            0
        )

        total_pnl = metrics.get(
            "total_pnl",
            0
        )

        # =================================================

        if confidence < 70:

            return {

                "approved": False,

                "reason":
                    "MasterAI confidence low"
            }

        if win_rate < 55:

            return {

                "approved": False,

                "reason":
                    "Win rate weak"
            }

        if total_pnl <= 0:

            return {

                "approved": False,

                "reason":
                    "PnL weak"
            }

        # =================================================

        runtime_bridge.emit_ai_analysis(

            source="MasterAI",

            category="PROMOTION_REVIEW",

            message=(
                f"{strategy['strategy_name']} "
                f"approved for LIVE"
            )
        )

        return {

            "approved": True
        }

    # =====================================================
    # LIVE CONFIDENCE
    # =====================================================

    def _calculate_live_confidence(
        self,
        metrics
    ):

        score = 50

        if metrics["win_rate"] >= 55:

            score += 10

        if metrics["win_rate"] >= 65:

            score += 15

        if metrics["total_pnl"] > 0:

            score += 15

        if metrics["trades"] >= 50:

            score += 10

        return min(score, 100)

    # =====================================================
    # SNAPSHOT
    # =====================================================

    def get_promotion_snapshot(self):

        return {

            "live":
                len(self.live_strategies),

            "suspended":
                len(self.suspended_strategies),

            "retired":
                len(self.retired_strategies),

            "health":
                self.strategy_health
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

strategy_promotion_engine = (
    StrategyPromotionEngine()
)