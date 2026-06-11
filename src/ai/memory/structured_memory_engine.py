from typing import Dict, Any, List
from datetime import datetime
import traceback

# =========================================================
# EXISTING MEMORY SYSTEMS
# =========================================================

try:

    from src.ai.intelligence.money_memory.market_memory import (
        MarketMemory
    )

except:

    MarketMemory = None

# ---------------------------------------------------------

try:

    from src.ai.intelligence.money_memory.self_improvement_controller import (
        SelfImprovementController
    )

except:

    SelfImprovementController = None

# ---------------------------------------------------------

try:

    from src.ai.intelligence.money_memory.performance_tracker import (
        PerformanceTracker
    )

except:

    PerformanceTracker = None

# ---------------------------------------------------------

try:

    from src.ai.intelligence.money_memory.pattern_recognition_brain import (
        PatternRecognitionBrain
    )

except:

    PatternRecognitionBrain = None

# ---------------------------------------------------------

try:

    from src.ai.intelligence.money_memory.confidence_calibrator import (
        ConfidenceCalibrator
    )

except:

    ConfidenceCalibrator = None

# ---------------------------------------------------------

try:

    from src.ai.intelligence.money_memory.confidence_evolution_engine import (
        ConfidenceEvolutionEngine
    )

except:

    ConfidenceEvolutionEngine = None

# =========================================================
# MASTER AI
# =========================================================

from src.ai.master.master_ai_governor import (
    master_ai_governor
)

# =========================================================
# OBSERVABILITY
# =========================================================

from src.ai.app.core.runtime_bridge import (
    runtime_bridge
)

# =========================================================


class StructuredMemoryEngine:

    """
    =====================================================
    STRUCTURED MEMORY ENGINE
    =====================================================

    MEMORY GOVERNOR / ORCHESTRATOR

    Responsibilities:
    - unify memory systems
    - cognitive learning aggregation
    - strategy memory
    - performance memory
    - confidence evolution
    - runtime memory snapshots
    - trader behavior learning
    - AI historical cognition
    """

    def __init__(self):

        # =================================================
        # MEMORY SYSTEMS
        # =================================================

        self.market_memory = (
            MarketMemory()
            if MarketMemory else None
        )

        self.self_improver = (
            SelfImprovementController()
            if SelfImprovementController else None
        )

        self.performance_tracker = (
            PerformanceTracker()
            if PerformanceTracker else None
        )

        self.pattern_brain = (
            PatternRecognitionBrain()
            if PatternRecognitionBrain else None
        )

        self.confidence_calibrator = (
            ConfidenceCalibrator()
            if ConfidenceCalibrator else None
        )

        self.confidence_evolution = (
            ConfidenceEvolutionEngine()
            if ConfidenceEvolutionEngine else None
        )

        # =================================================
        # STRUCTURED MEMORY
        # =================================================

        self.runtime_memory = []

        self.strategy_memory = []

        self.regime_memory = []

        self.trade_memory = []

        self.ai_memory = []

        self.learning_events = []

        # =================================================

        print("\n" + "=" * 80)
        print("🧠 STRUCTURED MEMORY ENGINE INITIALIZED")
        print("=" * 80)

        print(
            f"   MarketMemory: "
            f"{'✅' if self.market_memory else '❌'}"
        )

        print(
            f"   SelfImprovement: "
            f"{'✅' if self.self_improver else '❌'}"
        )

        print(
            f"   PerformanceTracker: "
            f"{'✅' if self.performance_tracker else '❌'}"
        )

        print(
            f"   PatternBrain: "
            f"{'✅' if self.pattern_brain else '❌'}"
        )

        print(
            f"   ConfidenceCalibrator: "
            f"{'✅' if self.confidence_calibrator else '❌'}"
        )

        print(
            f"   ConfidenceEvolution: "
            f"{'✅' if self.confidence_evolution else '❌'}"
        )

        print("=" * 80 + "\n")

    # =====================================================
    # RECORD TRADE OUTCOME
    # =====================================================

    def record_trade_outcome(
        self,
        trade: Dict[str, Any]
    ):

        try:

            pnl = trade.get(
                "pnl",
                0
            )

            symbol = trade.get(
                "symbol",
                "UNKNOWN"
            )

            strategy = trade.get(
                "strategy",
                "UNKNOWN"
            )

            win = pnl > 0

            # =================================================
            # STORE STRUCTURED MEMORY
            # =================================================

            memory = {

                "symbol":
                    symbol,

                "strategy":
                    strategy,

                "pnl":
                    pnl,

                "win":
                    win,

                "confidence":
                    trade.get(
                        "confidence",
                        0
                    ),

                "market_regime":
                    trade.get(
                        "market_regime",
                        "UNKNOWN"
                    ),

                "timestamp":
                    self._timestamp()
            }

            self.trade_memory.append(
                memory
            )

            # =================================================
            # MARKET MEMORY
            # =================================================

            try:

                if self.market_memory:

                    self.market_memory.store_signal(
                        memory
                    )

            except:

                pass

            # =================================================
            # PERFORMANCE TRACKER
            # =================================================

            try:

                if self.performance_tracker:

                    self.performance_tracker.record_trade(
                        trade
                    )

            except:

                pass

            # =================================================
            # PATTERN BRAIN
            # =================================================

            try:

                if self.pattern_brain:

                    self.pattern_brain.learn_from_trade(
                        trade
                    )

            except:

                pass

            # =================================================
            # CONFIDENCE CALIBRATION
            # =================================================

            try:

                if self.confidence_calibrator:

                    self.confidence_calibrator.calibrate(
                        trade
                    )

            except:

                pass

            # =================================================
            # CONFIDENCE EVOLUTION
            # =================================================

            try:

                if self.confidence_evolution:

                    self.confidence_evolution.evolve(
                        trade
                    )

            except:

                pass

            # =================================================
            # SELF IMPROVEMENT
            # =================================================

            try:

                if self.self_improver:

                    self.self_improver.process_trade(
                        trade
                    )

            except:

                pass

            # =================================================
            # OBSERVABILITY
            # =================================================

            runtime_bridge.emit_ai_analysis(

                source="MemoryEngine",

                category="LEARNING",

                message=(
                    f"Trade learned | "
                    f"{symbol} | "
                    f"PnL=₹{round(pnl,2)}"
                )
            )

            # =================================================

            return {

                "success": True,

                "memory_stored": True
            }

        except Exception as e:

            traceback.print_exc()

            return {

                "success": False,

                "error": str(e)
            }

    # =====================================================
    # STORE MARKET REGIME
    # =====================================================

    def store_market_regime(
        self,
        regime_data: Dict[str, Any]
    ):

        self.regime_memory.append({

            **regime_data,

            "timestamp":
                self._timestamp()
        })

    # =====================================================
    # STORE AI COGNITION
    # =====================================================

    def store_ai_cognition(
        self,
        cognition: Dict[str, Any]
    ):

        self.ai_memory.append({

            **cognition,

            "timestamp":
                self._timestamp()
        })

    # =====================================================
    # STORE STRATEGY OBSERVATION
    # =====================================================

    def store_strategy_observation(
        self,
        strategy_data: Dict[str, Any]
    ):

        self.strategy_memory.append({

            **strategy_data,

            "timestamp":
                self._timestamp()
        })

    # =====================================================
    # STORE RUNTIME EVENT
    # =====================================================

    def store_runtime_event(
        self,
        event: Dict[str, Any]
    ):

        self.runtime_memory.append({

            **event,

            "timestamp":
                self._timestamp()
        })

    # =====================================================
    # MEMORY SNAPSHOT
    # =====================================================

    def get_memory_snapshot(self):

        return {

            "trade_memory":
                len(self.trade_memory),

            "runtime_memory":
                len(self.runtime_memory),

            "strategy_memory":
                len(self.strategy_memory),

            "regime_memory":
                len(self.regime_memory),

            "ai_memory":
                len(self.ai_memory),

            "learning_events":
                len(self.learning_events)
        }

    # =====================================================
    # AI LEARNING SUMMARY
    # =====================================================

    def generate_learning_summary(self):

        total = len(self.trade_memory)

        if total == 0:

            return {

                "status":
                    "NO_MEMORY"
            }

        wins = sum(

            1 for t in self.trade_memory

            if t.get("win")
        )

        losses = total - wins

        total_pnl = sum(

            t.get("pnl", 0)

            for t in self.trade_memory
        )

        win_rate = round(
            (wins / total) * 100,
            2
        )

        best_strategy = self._best_strategy()

        summary = {

            "total_trades":
                total,

            "wins":
                wins,

            "losses":
                losses,

            "win_rate":
                win_rate,

            "total_pnl":
                total_pnl,

            "best_strategy":
                best_strategy
        }

        runtime_bridge.emit_ai_analysis(

            source="MemoryEngine",

            category="SUMMARY",

            message=(
                f"Learning Summary | "
                f"WinRate={win_rate}%"
            )
        )

        return summary

    # =====================================================
    # BEST STRATEGY
    # =====================================================

    def _best_strategy(self):

        strategy_stats = {}

        for trade in self.trade_memory:

            strategy = trade.get(
                "strategy",
                "UNKNOWN"
            )

            pnl = trade.get(
                "pnl",
                0
            )

            if strategy not in strategy_stats:

                strategy_stats[strategy] = 0

            strategy_stats[strategy] += pnl

        if not strategy_stats:

            return "UNKNOWN"

        return max(
            strategy_stats,
            key=strategy_stats.get
        )

    # =====================================================
    # MASTER MEMORY REPORT
    # =====================================================

    def get_master_memory_report(self):

        return {

            "memory_snapshot":
                self.get_memory_snapshot(),

            "learning_summary":
                self.generate_learning_summary(),

            "master_ai":
                master_ai_governor
                .get_master_snapshot()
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

structured_memory_engine = (
    StructuredMemoryEngine()
)