from typing import Dict, Any, List
from datetime import datetime
import uuid

# =========================================================
# MEMORY
# =========================================================

from src.ai.memory.structured_memory_engine import (
    structured_memory_engine
)

# =========================================================
# MASTER AI
# =========================================================

from src.ai.master.master_ai_governor import (
    master_ai_governor
)

# =========================================================
# GROQ
# =========================================================

from src.ai.cognition.groq_cognitive_layer import (
    groq_cognitive_layer
)

# =========================================================
# OBSERVABILITY
# =========================================================

from src.ai.app.core.runtime_bridge import (
    runtime_bridge
)

# =========================================================


class StrategyResearchLab:

    """
    =====================================================
    STRATEGY RESEARCH LAB
    =====================================================

    Responsibilities:
    - strategy registry
    - paper validation
    - AI-assisted research
    - strategy scoring
    - confidence evolution
    - promotion readiness
    - failure analysis
    - adaptive experimentation
    """

    def __init__(self):

        # =================================================
        # STRATEGY STORAGE
        # =================================================

        self.strategy_registry = {}

        self.paper_strategies = {}

        self.live_ready_strategies = {}

        self.rejected_strategies = {}

        self.strategy_history = []

        # =================================================
        # LAB CONFIG
        # =================================================

        self.min_trades_for_promotion = 25

        self.min_win_rate = 58

        self.min_confidence_score = 70

        self.max_drawdown_pct = 12

        print(
            "🧪 StrategyResearchLab initialized"
        )

    # =====================================================
    # REGISTER STRATEGY
    # =====================================================

    def register_strategy(
        self,
        strategy_data: Dict[str, Any]
    ):

        strategy_id = str(
            uuid.uuid4()
        )[:10]

        payload = {

            "strategy_id":
                strategy_id,

            "strategy_name":
                strategy_data.get(
                    "strategy_name"
                ),

            "description":
                strategy_data.get(
                    "description"
                ),

            "created_at":
                self._timestamp(),

            "status":
                "RESEARCH",

            "paper_trades":
                [],

            "metrics": {

                "trades": 0,

                "wins": 0,

                "losses": 0,

                "win_rate": 0,

                "total_pnl": 0,

                "drawdown": 0,

                "confidence_score": 50
            }
        }

        self.strategy_registry[
            strategy_id
        ] = payload

        runtime_bridge.emit_ai_analysis(

            source="StrategyLab",

            category="STRATEGY",

            message=(
                f"Strategy registered | "
                f"{payload['strategy_name']}"
            )
        )

        return payload

    # =====================================================
    # PAPER TRADE RESULT
    # =====================================================

    def record_paper_trade(
        self,
        strategy_id: str,
        trade_result: Dict[str, Any]
    ):

        if strategy_id not in self.strategy_registry:

            return {

                "success": False,

                "reason": "Strategy not found"
            }

        strategy = self.strategy_registry[
            strategy_id
        ]

        # =================================================
        # STORE TRADE
        # =================================================

        strategy["paper_trades"].append(
            trade_result
        )

        pnl = trade_result.get(
            "pnl",
            0
        )

        win = pnl > 0

        metrics = strategy["metrics"]

        metrics["trades"] += 1

        if win:

            metrics["wins"] += 1

        else:

            metrics["losses"] += 1

        metrics["total_pnl"] += pnl

        # =================================================
        # WIN RATE
        # =================================================

        metrics["win_rate"] = round(

            (
                metrics["wins"]
                /
                max(metrics["trades"], 1)
            ) * 100,

            2
        )

        # =================================================
        # CONFIDENCE EVOLUTION
        # =================================================

        metrics["confidence_score"] = (
            self._calculate_confidence(
                metrics
            )
        )

        # =================================================
        # MEMORY
        # =================================================

        structured_memory_engine.record_trade_outcome({

            "symbol":
                trade_result.get(
                    "symbol"
                ),

            "strategy":
                strategy["strategy_name"],

            "pnl":
                pnl,

            "confidence":
                metrics[
                    "confidence_score"
                ],

            "market_regime":
                trade_result.get(
                    "market_regime",
                    "UNKNOWN"
                )
        })

        # =================================================
        # OBSERVABILITY
        # =================================================

        runtime_bridge.emit_ai_analysis(

            source="StrategyLab",

            category="PAPER",

            message=(
                f"{strategy['strategy_name']} | "
                f"Paper PnL=₹{round(pnl,2)}"
            )
        )

        # =================================================
        # PROMOTION CHECK
        # =================================================

        promotion = (
            self.evaluate_promotion(
                strategy_id
            )
        )

        return {

            "success": True,

            "promotion":
                promotion,

            "metrics":
                metrics
        }

    # =====================================================
    # PROMOTION EVALUATION
    # =====================================================

    def evaluate_promotion(
        self,
        strategy_id: str
    ):

        if strategy_id not in self.strategy_registry:

            return {

                "approved": False
            }

        strategy = self.strategy_registry[
            strategy_id
        ]

        metrics = strategy["metrics"]

        # =================================================
        # CONDITIONS
        # =================================================

        approved = (

            metrics["trades"]
            >= self.min_trades_for_promotion

            and

            metrics["win_rate"]
            >= self.min_win_rate

            and

            metrics["confidence_score"]
            >= self.min_confidence_score
        )

        # =================================================

        if approved:

            strategy["status"] = (
                "LIVE_READY"
            )

            self.live_ready_strategies[
                strategy_id
            ] = strategy

            runtime_bridge.emit_ai_analysis(

                source="StrategyLab",

                category="PROMOTION",

                message=(
                    f"{strategy['strategy_name']} "
                    f"promoted to LIVE_READY"
                )
            )

            return {

                "approved": True,

                "status":
                    "LIVE_READY"
            }

        return {

            "approved": False,

            "status":
                "PAPER_ONLY"
        }

    # =====================================================
    # RESEARCH DISCUSSION
    # =====================================================

    def discuss_strategy(
        self,
        strategy_id: str,
        question: str
    ):

        if strategy_id not in self.strategy_registry:

            return {

                "success": False,

                "response":
                    "Strategy not found"
            }

        strategy = self.strategy_registry[
            strategy_id
        ]

        context = {

            "strategy":
                strategy,

            "master_ai":
                master_ai_governor
                .get_master_snapshot()
        }

        return groq_cognitive_layer.ask_ai(

            trader_question=(
                f"""
                Strategy Discussion:

                Strategy:
                {strategy['strategy_name']}

                Question:
                {question}
                """
            ),

            runtime_context=context
        )

    # =====================================================
    # CONFIDENCE CALCULATION
    # =====================================================

    def _calculate_confidence(
        self,
        metrics
    ):

        score = 50

        trades = metrics["trades"]

        win_rate = metrics["win_rate"]

        pnl = metrics["total_pnl"]

        # -------------------------------------------------

        if trades >= 10:

            score += 10

        if trades >= 25:

            score += 15

        if trades >= 50:

            score += 20

        # -------------------------------------------------

        if win_rate >= 55:

            score += 10

        if win_rate >= 65:

            score += 15

        # -------------------------------------------------

        if pnl > 0:

            score += 10

        return min(score, 100)

    # =====================================================
    # LAB SNAPSHOT
    # =====================================================

    def get_lab_snapshot(self):

        return {

            "registered_strategies":
                len(self.strategy_registry),

            "live_ready":
                len(self.live_ready_strategies),

            "rejected":
                len(self.rejected_strategies),

            "paper_only":
                len(self.paper_strategies)
        }

    # =====================================================
    # STRATEGY DETAILS
    # =====================================================

    def get_strategy_details(
        self,
        strategy_id: str
    ):

        return self.strategy_registry.get(
            strategy_id,
            {}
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

strategy_research_lab = (
    StrategyResearchLab()
)