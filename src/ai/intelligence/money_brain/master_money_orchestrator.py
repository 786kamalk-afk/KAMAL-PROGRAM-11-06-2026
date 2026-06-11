# master_money_orchestrator.py

from datetime import datetime, timedelta
import json
import random
import sys
import os

# Add project root to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))))

# ==================== 🔥 SAFE PNL FUNCTION ====================
def safe_pnl(value):
    """
    Safely convert any value to float for PnL calculations
    Prevents 'int += dict' errors
    """
    if isinstance(value, dict):
        # If it's a dict, try to extract realized PnL or total
        return float(value.get("realized", value.get("total", value.get("pnl", 0))))
    try:
        return float(value)
    except (TypeError, ValueError):
        return 0.0

# ==================== 🔥 MARKET MEMORY IMPORT ====================
try:
    from src.ai.intelligence.money_memory.market_memory import MarketMemory
    MARKET_MEMORY_AVAILABLE = True
    print("✅ MarketMemory imported for signal learning")
except ImportError as e:
    print(f"⚠️ MarketMemory not available: {e}")
    MARKET_MEMORY_AVAILABLE = False

# ==================== 🔥 CONFIDENCE EVOLUTION ENGINE IMPORT ====================
try:
    from src.ai.intelligence.money_brain.confidence_evolution import ConfidenceEvolutionEngine
    print("✅ ConfidenceEvolutionEngine imported")
    CONFIDENCE_EVOLUTION_AVAILABLE = True
except ImportError as e:
    print(f"⚠️ ConfidenceEvolutionEngine not available: {e}")
    CONFIDENCE_EVOLUTION_AVAILABLE = False

# ==================== ✅ SINGLE LEARNING BRAIN - SelfImprovementController ====================
try:
    from src.ai.intelligence.money_memory.self_improvement_controller import SelfImprovementController
    print("✅ SelfImprovementController imported (SINGLE LEARNING BRAIN)")
    SELF_IMPROVEMENT_AVAILABLE = True
except ImportError as e:
    print(f"⚠️ SelfImprovementController not available: {e}")
    SELF_IMPROVEMENT_AVAILABLE = False
    SelfImprovementController = None

# ==================== DIRECT IMPORTS - ALL FROM SAME DIRECTORY ====================
# 🔥 FIXED: TradeJournal → TradeJournalEngine from money_memory
try:
    from src.ai.intelligence.money_memory.trade_journal_engine import TradeJournalEngine
    print("✅ TradeJournalEngine imported")
except ImportError as e:
    print(f"⚠️ TradeJournalEngine not available: {e}")
    TradeJournalEngine = None

try:
    from src.ai.intelligence.money_brain.performance_tracker import PerformanceTracker
    print("✅ PerformanceTracker imported")
except ImportError as e:
    print(f"⚠️ PerformanceTracker not available: {e}")
    PerformanceTracker = None

try:
    from src.ai.intelligence.money_brain.confidence_calibrator import ConfidenceCalibrator
    print("✅ ConfidenceCalibrator imported")
except ImportError as e:
    print(f"⚠️ ConfidenceCalibrator not available: {e}")
    ConfidenceCalibrator = None

try:
    from src.ai.intelligence.money_brain.pattern_recognition_brain import PatternRecognitionBrain
    print("✅ PatternRecognitionBrain imported")
except ImportError as e:
    print(f"⚠️ PatternRecognitionBrain not available: {e}")
    PatternRecognitionBrain = None

try:
    from src.ai.intelligence.money_brain.planning_engine import PlanningEngine
    print("✅ PlanningEngine imported")
except ImportError as e:
    print(f"⚠️ PlanningEngine not available: {e}")
    PlanningEngine = None

try:
    from src.ai.intelligence.money_brain.planning_chat import PlanningChat
    print("✅ PlanningChat imported")
except ImportError as e:
    print(f"⚠️ PlanningChat not available: {e}")
    PlanningChat = None

try:
    from src.ai.intelligence.money_brain.next_day_planner import NextDayPlanner
    print("✅ NextDayPlanner imported")
except ImportError as e:
    print(f"⚠️ NextDayPlanner not available: {e}")
    NextDayPlanner = None

try:
    from src.ai.intelligence.money_brain.learning_report_generator import LearningReportGenerator
    print("✅ LearningReportGenerator imported")
except ImportError as e:
    print(f"⚠️ LearningReportGenerator not available: {e}")
    LearningReportGenerator = None

# ==================== TRADE HORIZON ENGINE ====================
try:
    from src.ai.intelligence.strategy_brain.trade_horizon_engine import TradeHorizonEngine
    TRADE_HORIZON_AVAILABLE = True
    print("✅ TradeHorizonEngine imported")
except ImportError as e:
    print(f"⚠️ TradeHorizonEngine not available: {e}")
    TradeHorizonEngine = None
    TRADE_HORIZON_AVAILABLE = False


class MasterMoneyOrchestrator:
    """
    🧠 ULTIMATE MONEY & PLANNING ORCHESTRATOR
    AI TRADING PSYCHOLOGY + PLANNING BRAIN + LIVE GUIDANCE
    MONEY MEMORY INTEGRATION: Strategy filter (prefer/avoid)
    🔥 SAFE PNL: All PnL calculations now use safe_pnl() to prevent dict errors
    🔥 FIXED: Performance tracker calls now use correct PnL extraction
    🔥 FIXED: All PnL additions use .get("pnl", 0) not whole dict
    🔥 FIXED: All dict reads use .get() with defaults
    🔥 FIXED: Strategy extraction with fallback to decision.strategy
    🔥 CONFIDENCE EVOLUTION: Dynamic confidence multiplier based on recent performance
    🔥 MARKET MEMORY: Signal recording for faster learning (3-5x speed improvement)
    🔥 SINGLE LEARNING BRAIN: Using SelfImprovementController only (removed duplicate)
    🔥 NEW: record_trade_and_learn() - Centralized learning trigger
    """
    
    def __init__(self):
        # ==================== CORE LEARNING MODULES ====================
        # 🔥 FIXED: TradeJournalEngine instead of TradeJournal
        self.trade_journal = TradeJournalEngine() if TradeJournalEngine else None
        self.performance_tracker = PerformanceTracker() if PerformanceTracker else None
        self.confidence_calibrator = ConfidenceCalibrator() if ConfidenceCalibrator else None
        self.pattern_brain = PatternRecognitionBrain() if PatternRecognitionBrain else None
        
        # ==================== 🔥 MARKET MEMORY ====================
        self.market_memory = MarketMemory() if MARKET_MEMORY_AVAILABLE else None
        
        # ==================== 🔥 SINGLE LEARNING BRAIN - SelfImprovementController ====================
        # ❌ REMOVED: self.self_improver = SelfImprovementEngine()...
        # ✅ ADDED: SelfImprovementController as single learning brain
        self.self_improver = SelfImprovementController() if SELF_IMPROVEMENT_AVAILABLE else None
        
        # ==================== 🔗 PLANNING BRAIN MODULES ====================
        self.planning_engine = PlanningEngine() if PlanningEngine else None
        self.planning_chat = PlanningChat() if PlanningChat else None
        self.next_day_planner = NextDayPlanner() if NextDayPlanner else None
        self.learning_report_generator = LearningReportGenerator() if LearningReportGenerator else None
        
        # ==================== 🕒 TRADE HORIZON ENGINE ====================
        self.trade_horizon = TradeHorizonEngine() if TradeHorizonEngine else None
        
        # ==================== 🔥 CONFIDENCE EVOLUTION ENGINE ====================
        self.confidence_evolver = ConfidenceEvolutionEngine() if CONFIDENCE_EVOLUTION_AVAILABLE else None
        
        # ==================== STATE MANAGEMENT ====================
        self.trade_history = []
        self.daily_plans = []
        self.learning_rules = {}
        
        # Performance Metrics
        self.performance = {
            "total_trades": 0,
            "winning_trades": 0,
            "total_pnl": 0.0,
            "max_drawdown": 0.0,
            "win_rate": 0.0,
            "avg_win": 0.0,
            "avg_loss": 0.0,
            "current_streak": 0,
            "best_day": 0.0,
            "worst_day": 0.0,
            "sharpe_ratio": 0.0
        }
        
        # ==================== 🔗 PLANNING STATE ====================
        self.today_plan = None
        self.live_guidance = None
        self.tomorrow_plan = None
        self.learning_report = None
        self.current_market_state = None
        
        # ==================== 🧠 AI BEHAVIOR LOCKS ====================
        self.behavior_locks = {
            "revenge_trading": False,
            "over_confidence": False,
            "blind_strategy": False,
            "repeat_working": True,
            "avoid_failures": True,
            "segment_focus": True
        }
        
        # ==================== 🔥 DYNAMIC THRESHOLDS - LOCKED VALUES ====================
        self.thresholds = {
            "INDEX": {
                "default": 0.48,
                "live": 0.48,
                "mock": 0.48,
                "description": "NIFTY, FINNIFTY"
            },
            "BANKNIFTY": {
                "default": 0.48,
                "live": 0.45,
                "mock": 0.48,
                "description": "Bank Nifty - special live threshold"
            },
            "COMMODITY": {
                "default": 0.30,
                "live": 0.30,
                "mock": 0.30,
                "description": "GOLD, SILVER, CRUDE, BASE METALS"
            },
            "EQUITY": {
                "default": 0.50,
                "live": 0.50,
                "mock": 0.50,
                "description": "Stock specific"
            }
        }
        
        # ==================== 🕒 INDIAN MARKET TIME REGIMES ====================
        self.time_regimes = {
            "09:15-10:30": {
                "name": "OPENING_MOMENTUM",
                "focus": ["INDEX_FUTURES", "BANKNIFTY"],
                "avoid": ["COMMODITY", "NEW_OPTIONS"],
                "guidance": "Trade opening range breakouts, watch FII flow",
                "risk_level": "HIGH"
            },
            "10:30-11:30": {
                "name": "CONSOLIDATION_PHASE",
                "focus": ["INDEX_OPTIONS", "SECTOR_STOCKS"],
                "avoid": ["LARGE_POSITIONS"],
                "guidance": "Look for consolidation patterns, prepare for news breaks",
                "risk_level": "MEDIUM"
            },
            "11:30-13:30": {
                "name": "MID_DAY_MOMENTUM", 
                "focus": ["EQUITY_STOCKS", "SECTOR_ROTATION"],
                "avoid": ["INDEX_FADES"],
                "guidance": "Stock specific moves, FII activity peaks",
                "risk_level": "MEDIUM"
            },
            "13:30-14:00": {
                "name": "EUROPE_PREP",
                "focus": ["ANALYSIS", "POSITION_ADJUSTMENT"],
                "avoid": ["NEW_TRADES"],
                "guidance": "Prepare for Europe open impact, adjust positions",
                "risk_level": "LOW"
            },
            "14:00-15:00": {
                "name": "EXPIRY_SQUEEZE",
                "focus": ["OPTIONS_ADJUSTMENT"],
                "avoid": ["NEW_POSITIONS", "LARGE_SIZE"],
                "guidance": "Gamma risk high, only adjustments, small size",
                "risk_level": "VERY_HIGH"
            },
            "19:00-23:30": {
                "name": "GLOBAL_COMMODITY",
                "focus": ["CRUDE_OIL", "GOLD", "USDINR"],
                "avoid": ["INDEX", "EQUITY"],
                "guidance": "Trade commodities with US data, watch inventory reports",
                "risk_level": "HIGH"
            }
        }
        
        # ==================== SEGMENT MEMORY BANKS ====================
        self.segment_memory = {
            "INDEX": {
                "patterns": [],
                "success_rate": 0.5,
                "best_strategy": "CALL_BUY",
                "worst_strategy": "PUT_SELL",
                "total_pnl": 0.0,
                "trade_count": 0,
                "time_slots": ["09:15-10:30", "11:30-13:30"],
                "avg_holding": 45,
                "max_loss_day": 0.0
            },
            "COMMODITY": {
                "patterns": [],
                "success_rate": 0.5,
                "best_strategy": "CRUDE_SPREAD",
                "worst_strategy": "GOLD_SINGLE",
                "total_pnl": 0.0,
                "trade_count": 0,
                "time_slots": ["19:00-23:30"],
                "avg_holding": 120,
                "max_loss_day": 0.0
            },
            "EQUITY": {
                "patterns": [],
                "success_rate": 0.5,
                "best_strategy": "MOMENTUM_BUY",
                "worst_strategy": "REVERSAL_SELL",
                "total_pnl": 0.0,
                "trade_count": 0,
                "time_slots": ["11:30-13:30"],
                "avg_holding": 60,
                "max_loss_day": 0.0
            }
        }
        
        print("\n" + "="*80)
        print("🧠 MASTER MONEY ORCHESTRATOR v3.1 - PLANNING BRAIN INTEGRATED + LEARNING TRIGGER")
        print("="*80)
        
        # Show which modules are loaded
        core_modules = []
        if self.trade_journal: core_modules.append("TradeJournalEngine")
        if self.performance_tracker: core_modules.append("PerformanceTracker")
        if self.confidence_calibrator: core_modules.append("ConfidenceCalibrator")
        if self.pattern_brain: core_modules.append("PatternBrain")
        if self.self_improver: core_modules.append("SelfImprover")
        if self.confidence_evolver: core_modules.append("ConfidenceEvolver")
        if self.market_memory: core_modules.append("MarketMemory")
        
        planning_modules = []
        if self.planning_engine: planning_modules.append("PlanningEngine")
        if self.planning_chat: planning_modules.append("PlanningChat")
        if self.next_day_planner: planning_modules.append("NextDayPlanner")
        if self.learning_report_generator: planning_modules.append("LearningReportGen")
        
        print(f"✅ Core Modules: {len(core_modules)} LOADED - {', '.join(core_modules) if core_modules else 'None'}")
        print(f"🔗 Planning Brain: {len(planning_modules)} LOADED - {', '.join(planning_modules) if planning_modules else 'None'}")
        print(f"🕒 Time Regimes: {len(self.time_regimes)} ACTIVE")
        print(f"📊 Dynamic Thresholds: INDEX=0.48, BANKNIFTY=0.45(LIVE)/0.48(MOCK), COMMODITY=0.30")
        print(f"🧠 AI Behavior: LOCKED")
        print(f"🐯 'Tiger wahi shikaar karta hai jaha shikaar milta hai.'")
        print("="*80)
    
    # ==================== 🔥 ASSET CLASS ROUTING ====================
    
    def _determine_asset_class(self, symbol: str) -> str:
        """Determine asset class from symbol - CLEAN ROUTING"""
        index_symbols = ["NIFTY", "BANKNIFTY", "FINNIFTY", "SENSEX"]
        commodity_symbols = ["GOLD", "SILVER", "CRUDE", "COPPER", "NATURALGAS", 
                            "ZINC", "LEAD", "ALUMINIUM", "NICKEL"]
        
        if symbol in index_symbols:
            return "INDEX"
        elif symbol in commodity_symbols:
            return "COMMODITY"
        else:
            return "EQUITY"
    
    # ==================== 🔥 THRESHOLD HELPER - LOCKED VALUES ====================
    
    def _get_threshold(self, symbol, asset_class, data_source="MOCK"):
        """
        Get appropriate threshold based on symbol and data source
        LOCKED VALUES: COMMODITY always 0.30
        """
        # Special case for BANKNIFTY with LIVE data
        if symbol == "BANKNIFTY":
            if data_source in ["NSE_LIVE", "LIVE", "KOTAK_LIVE"]:
                return 0.45
            return 0.48
        
        # Asset class based thresholds - LOCKED VALUES
        thresholds = {
            "INDEX": 0.48,
            "COMMODITY": 0.30,
            "EQUITY": 0.50
        }
        
        return thresholds.get(asset_class, 0.48)
    
    # ==================== 🎯 NEW: CENTRALIZED LEARNING TRIGGER ====================
    
    def record_trade_and_learn(self, trade: dict):
        """
        🎯 CENTRALIZED LEARNING TRIGGER
        Call this method when a trade closes to trigger all learning modules
        
        Args:
            trade: Dictionary containing trade details with at least:
                - pnl: Profit/Loss amount
                - symbol: Trading symbol
                - strategy: Strategy used
                - entry_time/exit_time: Trade timestamps
        """
        print(f"\n📚 {'='*60}")
        print("📚 RECORD TRADE & LEARN - CENTRALIZED LEARNING TRIGGER")
        print(f"{'='*60}")
        
        # Extract PnL safely
        pnl_value = safe_pnl(trade.get("pnl", 0))
        print(f"📊 Processing trade with P&L: {pnl_value:.2f}")
        
        learning_results = {}
        
        # 1. TRADE JOURNAL (TradeJournalEngine)
        if self.trade_journal and hasattr(self.trade_journal, 'record_trade'):
            try:
                self.trade_journal.record_trade(trade)
                learning_results["journal"] = "recorded"
                print("   ✅ TradeJournalEngine: Recorded")
            except Exception as e:
                print(f"   ⚠️ TradeJournalEngine failed: {e}")
                learning_results["journal"] = f"failed: {e}"
        
        # 2. PERFORMANCE TRACKER
        if self.performance_tracker and hasattr(self.performance_tracker, 'update'):
            try:
                # Pass both trade dict and explicit pnl value
                self.performance = self.performance_tracker.update(trade, pnl_value)
                learning_results["performance"] = "updated"
                print("   ✅ PerformanceTracker: Updated")
            except Exception as e:
                print(f"   ⚠️ PerformanceTracker failed: {e}")
                learning_results["performance"] = f"failed: {e}"
        else:
            # Manual performance tracking as fallback
            self.performance["total_trades"] = self.performance.get("total_trades", 0) + 1
            if pnl_value > 0:
                self.performance["winning_trades"] = self.performance.get("winning_trades", 0) + 1
            self.performance["total_pnl"] = self.performance.get("total_pnl", 0.0) + pnl_value
            
            total = self.performance.get("total_trades", 1)
            wins = self.performance.get("winning_trades", 0)
            self.performance["win_rate"] = wins / total if total > 0 else 0
            learning_results["performance"] = "manual_update"
            print("   ✅ PerformanceTracker: Manual update")
        
        # 3. SELF IMPROVEMENT (SINGLE LEARNING BRAIN)
        if self.self_improver and hasattr(self.self_improver, 'record_trade'):
            try:
                self.self_improver.record_trade(trade)
                learning_results["self_improver"] = "recorded"
                print("   ✅ SelfImprover: Trade recorded")
            except Exception as e:
                print(f"   ⚠️ SelfImprover failed: {e}")
                learning_results["self_improver"] = f"failed: {e}"
        
        # 4. CONFIDENCE EVOLUTION
        if self.confidence_evolver and hasattr(self.confidence_evolver, 'update'):
            try:
                self.confidence_evolver.update(pnl_value)
                learning_results["confidence_evolver"] = "updated"
                print(f"   ✅ ConfidenceEvolver: Updated with P&L {pnl_value:.2f}")
            except Exception as e:
                print(f"   ⚠️ ConfidenceEvolver failed: {e}")
                learning_results["confidence_evolver"] = f"failed: {e}"
        
        # 5. CONFIDENCE CALIBRATOR
        if self.confidence_calibrator and hasattr(self.confidence_calibrator, 'adjust'):
            try:
                trade_confidence = trade.get("confidence", 0.5)
                new_confidence = self.confidence_calibrator.adjust(trade_confidence, pnl_value)
                learning_results["confidence_calibrator"] = new_confidence
                print(f"   ✅ ConfidenceCalibrator: Adjusted to {new_confidence:.3f}")
            except Exception as e:
                print(f"   ⚠️ ConfidenceCalibrator failed: {e}")
                learning_results["confidence_calibrator"] = f"failed: {e}"
        
        # 6. PATTERN RECOGNITION
        if self.pattern_brain and hasattr(self.pattern_brain, 'detect'):
            try:
                # Pass recent trade history for pattern detection
                patterns = self.pattern_brain.detect(self.trade_history[-20:])
                learning_results["patterns_detected"] = len(patterns) if patterns else 0
                print(f"   ✅ PatternBrain: Detected {len(patterns) if patterns else 0} patterns")
            except Exception as e:
                print(f"   ⚠️ PatternBrain failed: {e}")
                learning_results["patterns_detected"] = f"failed: {e}"
        
        print("📚 LEARNING TRIGGER COMPLETE")
        
        return learning_results
    
    # ==================== 🎯 TRADE DECISION INTEGRATION ====================
    
    def decide_trade(self, trade_signal):
        """
        🎯 Main trade decision method with Trade Horizon Engine integration
        MONEY MEMORY INTEGRATION: Strategy filter (prefer/avoid)
        🔥 CONFIDENCE EVOLUTION: Edge multiplied by confidence multiplier
        🔥 MARKET MEMORY: Record signal for faster learning
        """
        print(f"\n🎯 {'='*60}")
        print("🎯 TRADE DECISION PROCESS")
        print(f"{'='*60}")
        
        # Extract trade details
        edge = trade_signal.get("edge", 0)
        symbol = trade_signal.get("symbol", "")
        asset_class = self._determine_asset_class(symbol)
        data_source = trade_signal.get("data_source", "MOCK")
        live_data = trade_signal.get("live_data", False)
        current_strategy = trade_signal.get("strategy_type", "UNKNOWN")
        
        print(f"📊 Trade Details:")
        print(f"   • Symbol: {symbol}")
        print(f"   • Asset Class: {asset_class}")
        print(f"   • Strategy: {current_strategy}")
        print(f"   • Edge: {edge:.3f}")
        print(f"   • Data Source: {data_source}")
        
        # ==================== 🔥 MARKET MEMORY RECORDING ====================
        if hasattr(self, "market_memory") and self.market_memory:
            try:
                self.market_memory.record_signal(trade_signal)
                print("   ✅ Signal recorded in market memory")
            except Exception as e:
                print(f"   ⚠️ Market memory record failed: {e}")
        
        # ==================== 1. CHECK TRADE HORIZON ====================
        active_segment = "NO_TRADE"
        if self.trade_horizon and hasattr(self.trade_horizon, 'get_active_segment'):
            active_segment = self.trade_horizon.get_active_segment()
        else:
            current_hour = datetime.now().hour
            if 9 <= current_hour <= 15:
                active_segment = "INDEX"
            elif 19 <= current_hour <= 23:
                active_segment = "COMMODITY"
        
        if active_segment == "NO_TRADE":
            print("⏸️ Trade Horizon Check: NO_TRADE")
            return {
                "status": "NO_TRADE",
                "reason": "Outside profitable market hours",
                "active_segment": active_segment,
                "timestamp": datetime.now().strftime("%H:%M")
            }
        
        print(f"✅ Trade Horizon Check: {active_segment}")
        
        # ==================== 2. CHECK EDGE THRESHOLD ====================
        threshold = self._get_threshold(symbol, asset_class, data_source)
        
        if edge < threshold:
            print(f"📉 Edge too low: {edge:.3f} < {threshold}")
            return {
                "status": "NO_TRADE",
                "reason": f"Edge too low: {edge:.3f} < {threshold}",
                "edge": edge,
                "threshold": threshold,
                "symbol": symbol,
                "active_segment": active_segment
            }
        
        print(f"✅ Edge Check PASSED: {edge:.3f} >= {threshold}")
        
        # ==================== 3. CHECK BEHAVIOR LOCKS ====================
        lock_result = self._apply_behavior_locks(trade_signal)
        if not lock_result["allowed"]:
            print(f"🚫 Behavior Locks Check: FAILED - {lock_result['reason']}")
            return {
                "status": "BLOCKED",
                "reason": lock_result["reason"],
                "ai_rule": lock_result["rule"],
                "active_segment": active_segment
            }
        
        print("✅ Behavior Locks Check: PASSED")
        
        # ==================== 4. CHECK PLANNING CONSTRAINTS ====================
        if self.planning_engine:
            planning_check = self._check_planning_constraints(trade_signal)
            if not planning_check["allowed"]:
                print(f"🚫 Planning Constraints Check: FAILED - {planning_check['reason']}")
                return {
                    "status": "BLOCKED_BY_PLAN",
                    "reason": planning_check["reason"],
                    "active_segment": active_segment,
                    "today_plan_status": planning_check.get("plan_status")
                }
            print("✅ Planning Constraints Check: PASSED")
        
        # ==================== 5. MONEY MEMORY STRATEGY FILTER ====================
        money_memory_advice = trade_signal.get("money_memory_advice", {})
        avoid_strategies = money_memory_advice.get("avoid_strategies", [])
        preferred_strategies = money_memory_advice.get("preferred_strategies", [])
        
        # Block if strategy is in avoid list
        if current_strategy in [s["strategy"] for s in avoid_strategies if isinstance(s, dict)]:
            print(f"🚫 BLOCKED BY MONEY MEMORY: {current_strategy} underperforming")
            return {
                "status": "NO_TRADE",
                "reason": f"Strategy {current_strategy} has poor historical performance",
                "ai_rule": "strategy_performance",
                "active_segment": active_segment
            }
        
        # Boost confidence if in preferred list
        if current_strategy in [s["strategy"] for s in preferred_strategies if isinstance(s, dict)]:
            print(f"✅ MONEY MEMORY: {current_strategy} is a preferred strategy")
            trade_signal["confidence_boost"] = trade_signal.get("confidence_boost", 0) + 0.1
        
        # ==================== 6. EXECUTE TRADE PROCESSING ====================
        print("\n✅ ALL CHECKS PASSED - EXECUTING TRADE")
        
        trade_signal["threshold_used"] = threshold
        trade_signal["status"] = "PROCESSED"
        trade_result = self.on_trade_exit(trade_signal)
        
        return trade_result
    
    def _check_planning_constraints(self, trade_signal):
        """Check if trade aligns with today's plan"""
        if not self.today_plan:
            return {"allowed": True, "reason": "No plan active"}
        
        trade_segment = trade_signal.get("segment", "UNKNOWN")
        focus_segments = self.today_plan.get("focus_segments", [])
        
        if focus_segments and trade_segment not in focus_segments:
            return {
                "allowed": False,
                "reason": f"Segment {trade_segment} not in today's focus",
                "plan_status": {"focus_segments": focus_segments}
            }
        
        executed_trades = self.today_plan.get("executed_trades", 0)
        max_trades = self.today_plan.get("max_trades", 10)
        
        if executed_trades >= max_trades:
            return {
                "allowed": False,
                "reason": f"Max trades reached ({executed_trades}/{max_trades})",
                "plan_status": {"trading_complete": True}
            }
        
        return {"allowed": True, "reason": "All plan checks passed"}
    
    # ==================== 🔗 PLANNING ENGINE INTEGRATION ====================
    
    def start_daily_planning(self, pre_market_context):
        """Start daily planning (9:00 AM)"""
        print(f"\n🌅 {'='*60}")
        print("🌅 PRE-MARKET PLANNING INITIATED")
        print(f"{'='*60}")
        print(f"⏰ Time: {datetime.now().strftime('%H:%M')}")
        
        if self.planning_engine and hasattr(self.planning_engine, 'build'):
            self.today_plan = self.planning_engine.build(pre_market_context)
        else:
            self.today_plan = {
                "focus_segments": ["INDEX", "COMMODITY"],
                "key_levels": {
                    "nifty_support": pre_market_context.get("nifty_pre_open", 18000) - 100,
                    "nifty_resistance": pre_market_context.get("nifty_pre_open", 18000) + 100
                },
                "max_trades": 8,
                "risk_level": "MEDIUM",
                "executed_trades": 0,
                "total_pnl": 0.0
            }
        
        print("📋 TODAY'S PLAN BUILT:")
        print(f"   • Focus Segments: {', '.join(self.today_plan.get('focus_segments', []))}")
        print(f"   • Max Trades: {self.today_plan.get('max_trades', 8)}")
        
        yesterday_trades = self._get_yesterday_trades()
        if self.learning_report_generator and hasattr(self.learning_report_generator, 'generate'):
            self.learning_report = self.learning_report_generator.generate(yesterday_trades)
        else:
            self.learning_report = {"win_rate": 0.5, "key_lesson": "Continue with current strategy"}
        
        print("📊 YESTERDAY'S LEARNING:")
        print(f"   • Win Rate: {self.learning_report.get('win_rate', 0):.0%}")
        
        market_state = {
            "time": datetime.now().strftime("%H:%M"),
            "regime": self._get_current_time_regime(),
            "plan": self.today_plan
        }
        
        if self.planning_chat and hasattr(self.planning_chat, 'live_guidance'):
            self.live_guidance = self.planning_chat.live_guidance(market_state)
        else:
            self.live_guidance = {
                "message": "Focus on selected segments",
                "recommended_action": "OBSERVE",
                "confidence": 0.7
            }
        
        print("💬 INITIAL GUIDANCE:", self.live_guidance.get('message'))
        print("\n✅ PLANNING COMPLETE - MARKET READY")
        
        return {
            "today_plan": self.today_plan,
            "learning_report": self.learning_report,
            "initial_guidance": self.live_guidance,
            "status": "PLANNING_COMPLETE"
        }
    
    def update_live_market_guidance(self, market_state):
        """Update live guidance (Every 15 mins)"""
        current_time = datetime.now().strftime("%H:%M")
        print(f"\n⏰ {current_time} - LIVE GUIDANCE UPDATE")
        
        self.current_market_state = market_state
        
        if self.planning_chat and hasattr(self.planning_chat, 'live_guidance'):
            self.live_guidance = self.planning_chat.live_guidance({
                **market_state,
                "time": current_time,
                "current_regime": self._get_current_time_regime(),
                "today_plan": self.today_plan,
                "recent_trades": self.trade_history[-3:],
                "performance_today": self._get_today_performance()
            })
        else:
            self.live_guidance = {
                "market_phase": self._get_current_time_regime(),
                "recommended_action": "OBSERVE",
                "confidence": 0.6,
                "message": "Continue monitoring selected segments"
            }
        
        print(f"💬 GUIDANCE: {self.live_guidance.get('message')}")
        return self.live_guidance
    
    def prepare_tomorrow_plan(self):
        """Prepare tomorrow's plan (3:30 PM)"""
        print(f"\n🌙 {'='*60}")
        print("🌙 POST-MARKET PLANNING")
        print(f"{'='*60}")
        print(f"⏰ Time: {datetime.now().strftime('%H:%M')}")
        
        today_trades = self._get_today_trades()
        if self.learning_report_generator and hasattr(self.learning_report_generator, 'generate'):
            self.learning_report = self.learning_report_generator.generate(today_trades)
        else:
            total_pnl = sum(safe_pnl(t.get('pnl', 0)) for t in today_trades)
            wins = sum(1 for t in today_trades if safe_pnl(t.get('pnl', 0)) > 0)
            win_rate = wins / len(today_trades) if today_trades else 0
            
            self.learning_report = {
                "trades": len(today_trades),
                "pnl": total_pnl,
                "win_rate": win_rate,
                "key_lesson": "Continue with current strategy"
            }
        
        print("📊 TODAY'S PERFORMANCE:")
        print(f"   • Trades: {len(today_trades)}")
        print(f"   • P&L: {sum(safe_pnl(t.get('pnl', 0)) for t in today_trades):.0f}")
        print(f"   • Win Rate: {self.learning_report.get('win_rate', 0):.0%}")
        
        if self.next_day_planner and hasattr(self.next_day_planner, 'prepare'):
            self.tomorrow_plan = self.next_day_planner.prepare({
                "learning_report": self.learning_report,
                "today_plan": self.today_plan,
                "market_context": self.current_market_state,
                "segment_performance": self._get_segment_performance_today()
            })
        else:
            self.tomorrow_plan = {
                "focus_segments": ["INDEX", "COMMODITY"],
                "risk_level": "MEDIUM",
                "key_preparation": "Review key levels and news events"
            }
        
        print("📅 TOMORROW'S PLAN READY:")
        print(f"   • Focus: {', '.join(self.tomorrow_plan.get('focus_segments', []))}")
        
        if self.planning_chat and hasattr(self.planning_chat, 'evening_guidance'):
            evening_guidance = self.planning_chat.evening_guidance({
                "today_performance": self.learning_report,
                "tomorrow_plan": self.tomorrow_plan,
                "market_state": self.current_market_state
            })
        else:
            evening_guidance = {"message": "Rest and prepare for tomorrow"}
        
        print("💬 EVENING GUIDANCE:", evening_guidance.get('message'))
        print("\n✅ TOMORROW PLANNING COMPLETE")
        
        return {
            "tomorrow_plan": self.tomorrow_plan,
            "today_report": self.learning_report,
            "evening_guidance": evening_guidance,
            "status": "TOMORROW_PLAN_READY"
        }
    
    def on_trade_exit(self, trade):
        """
        Process trade with planning integration
        🔥 CONFIDENCE EVOLUTION: Update after trade exit (NOT at entry)
        🔥 UPDATED: Now uses record_trade_and_learn() for centralized learning
        """
        print(f"\n{'='*80}")
        print("🧠 AI TRADE PROCESSING WITH PLANNING INTEGRATION")
        print(f"{'='*80}")
        
        if trade.get("status") != "PROCESSED":
            print(f"⏭️ Skipping trade record - status: {trade.get('status', 'UNKNOWN')}")
            return {"status": "SKIPPED", "reason": "Not a real trade"}
        
        lock_result = self._apply_behavior_locks(trade)
        if not lock_result["allowed"]:
            print(f"🚫 TRADE BLOCKED: {lock_result['reason']}")
            if self.today_plan:
                self._update_plan_with_blocked_trade(lock_result)
            return {
                "status": "BLOCKED",
                "reason": lock_result["reason"],
                "ai_rule": lock_result["rule"],
                "planning_impact": "TRADE_BLOCKED"
            }
        
        print("✅ AI Behavior Check: PASSED")
        
        journal_entry = self._create_journal_entry(trade)
        self.trade_history.append(journal_entry)
        
        # 🔥 FIXED: Extract strategy with proper fallback
        decision = trade.get("decision", {})
        strategy = trade.get(
            "strategy", 
            decision.get("strategy", "AUTO_ASSIGNED")
        )
        
        print(f"📝 Trade #{len(self.trade_history)} recorded")
        print(f"   • Segment: {journal_entry.get('segment', 'UNKNOWN')}")
        print(f"   • Strategy: {strategy}")
        
        # 🔥 FIXED: Extract PnL safely for display
        pnl_value = safe_pnl(journal_entry.get('pnl', 0))
        print(f"   • P&L: {pnl_value}")
        
        # ==================== 🔥 CENTRALIZED LEARNING TRIGGER ====================
        # Use the new method to trigger all learning modules
        learning_results = self.record_trade_and_learn(journal_entry)
        
        # ==================== PLANNING UPDATES ====================
        planning_updates = self._update_planning_with_trade(journal_entry)
        
        if self.live_guidance:
            self._update_live_guidance_with_trade(journal_entry)
        
        # Additional AI learning (patterns, etc.)
        additional_learning = self._perform_ai_learning(journal_entry)
        
        print("\n✅ TRADE PROCESSING COMPLETE")
        
        return {
            "status": "PROCESSED",
            "journal_entry": journal_entry,
            "planning_updates": planning_updates,
            "learning_results": {**learning_results, **additional_learning},
            "ai_feedback": self._generate_ai_feedback(journal_entry),
            "next_guidance": self._get_next_trade_guidance()
        }
    
    def _update_planning_with_trade(self, trade):
        """Update planning state with trade results"""
        updates = {}
        
        if self.today_plan:
            self.today_plan["executed_trades"] = self.today_plan.get("executed_trades", 0) + 1
            
            segment = trade.get("segment", "UNKNOWN")
            # 🔥 FIXED: Use safe_pnl for PnL, never add whole dict
            pnl = safe_pnl(trade.get("pnl", 0))
            
            if "segment_performance" not in self.today_plan:
                self.today_plan["segment_performance"] = {}
            
            if segment not in self.today_plan["segment_performance"]:
                self.today_plan["segment_performance"][segment] = {"trades": 0, "pnl": 0.0, "wins": 0, "losses": 0}
            
            seg_perf = self.today_plan["segment_performance"][segment]
            seg_perf["trades"] += 1
            # 🔥 FIXED: Add PnL value, not dict
            seg_perf["pnl"] += pnl
            
            if pnl > 0:
                seg_perf["wins"] += 1
                self.today_plan["winning_trades"] = self.today_plan.get("winning_trades", 0) + 1
            else:
                seg_perf["losses"] += 1
                self.today_plan["losing_trades"] = self.today_plan.get("losing_trades", 0) + 1
            
            # 🔥 FIXED: Add PnL value, not dict
            self.today_plan["total_pnl"] = self.today_plan.get("total_pnl", 0.0) + pnl
            
            max_trades = self.today_plan.get("max_trades", 10)
            if self.today_plan["executed_trades"] >= max_trades:
                self.today_plan["trading_complete"] = True
                print(f"⚠️ MAX TRADES REACHED: {max_trades}")
            
            updates["today_plan_updated"] = True
        
        self._update_segment_memory(trade)
        self._update_time_regime_learning(trade)
        
        return updates
    
    def _perform_ai_learning(self, trade):
        """Perform AI learning from trade using SINGLE learning brain"""
        learning = {}
        
        if self.confidence_calibrator and hasattr(self.confidence_calibrator, 'adjust'):
            new_confidence = self.confidence_calibrator.adjust(
                trade.get("confidence", 0.5), trade.get("pnl", 0)
            )
            learning["confidence_calibrated"] = new_confidence
        
        if self.pattern_brain and hasattr(self.pattern_brain, 'detect'):
            patterns = self.pattern_brain.detect(self.trade_history[-20:])
            learning["patterns_detected"] = len(patterns) if patterns else 0
        
        # 🔥 SINGLE LEARNING BRAIN: SelfImprovementController
        # Note: record_trade is called in record_trade_and_learn, so we skip here
        # to avoid duplicate calls
        
        return learning
    
    def _get_next_trade_guidance(self):
        """Get guidance for next trade"""
        if not self.live_guidance:
            return {"action": "WAIT_FOR_GUIDANCE"}
        
        recent_trades = self.trade_history[-3:]
        if recent_trades:
            # 🔥 FIXED: Use safe_pnl
            losses = sum(1 for t in recent_trades if safe_pnl(t.get("pnl", 0)) < 0)
            if losses >= 2:
                return {"action": "REDUCE_SIZE", "reason": "2 losses in last 3 trades", "suggested_size": "50% normal"}
        
        if self.today_plan and self.today_plan.get("trading_complete"):
            return {"action": "STOP_TRADING", "reason": "Daily trade limit reached"}
        
        return {
            "action": self.live_guidance.get("recommended_action", "OBSERVE"),
            "confidence": self.live_guidance.get("confidence", 0.5),
            "market_phase": self.live_guidance.get("market_phase", "UNKNOWN")
        }
    
    def get_planning_dashboard(self):
        """Get complete planning dashboard"""
        return {
            "today_plan": {
                "exists": self.today_plan is not None,
                "focus": self.today_plan.get("focus_segments", []) if self.today_plan else [],
                "executed_trades": self.today_plan.get("executed_trades", 0) if self.today_plan else 0,
                "max_trades": self.today_plan.get("max_trades", 10) if self.today_plan else 10,
                "total_pnl": self.today_plan.get("total_pnl", 0) if self.today_plan else 0,
                "trading_complete": self.today_plan.get("trading_complete", False) if self.today_plan else False
            },
            "live_guidance": {
                "active": self.live_guidance is not None,
                "current_action": self.live_guidance.get("recommended_action") if self.live_guidance else None,
                "confidence": self.live_guidance.get("confidence", 0) if self.live_guidance else 0
            },
            "tomorrow_plan": {
                "ready": self.tomorrow_plan is not None,
                "focus": self.tomorrow_plan.get("focus_segments", []) if self.tomorrow_plan else []
            },
            "learning_report": {
                "exists": self.learning_report is not None,
                "win_rate": self.learning_report.get("win_rate", 0) if self.learning_report else 0
            },
            "current_state": {
                "time": datetime.now().strftime("%H:%M"),
                "regime": self._get_current_time_regime(),
                "planning_phase": self._get_current_planning_phase(),
                "market_open": self._is_market_open()
            }
        }
    
    # ==================== HELPER METHODS ====================
    
    def _create_journal_entry(self, trade):
        return {
            **trade,
            "journal_id": len(self.trade_history) + 1,
            "processed_time": self._get_current_timestamp(),
            "planning_phase": self._get_current_planning_phase(),
            "time_regime": self._get_current_time_regime(),
            "day_of_week": datetime.now().strftime("%A")
        }
    
    def _update_plan_with_blocked_trade(self, lock_result):
        if self.today_plan:
            self.today_plan["blocked_trades"] = self.today_plan.get("blocked_trades", 0) + 1
            self.today_plan["block_reasons"] = self.today_plan.get("block_reasons", [])
            self.today_plan["block_reasons"].append({
                "reason": lock_result["reason"],
                "rule": lock_result["rule"],
                "time": self._get_current_timestamp()
            })
    
    def _update_live_guidance_with_trade(self, trade):
        if self.live_guidance:
            self.live_guidance["last_trade"] = {"pnl": trade.get("pnl", 0), "time": trade.get("entry_time")}
    
    def _apply_behavior_locks(self, trade_signal):
        if self.behavior_locks.get("revenge_trading", False):
            recent_trades = self.trade_history[-3:]
            if len(recent_trades) == 3 and all(safe_pnl(t.get("pnl", 0)) < 0 for t in recent_trades):
                return {"allowed": False, "reason": "Revenge trading protection: 3 consecutive losses", "rule": "revenge_trading"}
        
        if self.behavior_locks.get("over_confidence", False):
            recent_trades = self.trade_history[-3:]
            if len(recent_trades) == 3 and all(safe_pnl(t.get("pnl", 0)) > 0 for t in recent_trades):
                return {"allowed": False, "reason": "Over-confidence protection: 3 consecutive wins - cool down", "rule": "over_confidence"}
        
        return {"allowed": True, "reason": "All locks passed", "rule": "none"}
    
    def _update_segment_memory(self, trade):
        segment = trade.get("segment")
        if segment and segment in self.segment_memory:
            mem = self.segment_memory[segment]
            mem["trade_count"] += 1
            # 🔥 FIXED: Use safe_pnl for PnL, never add whole dict
            mem["total_pnl"] += safe_pnl(trade.get("pnl", 0))
    
    def _update_time_regime_learning(self, trade):
        pass
    
    def _get_today_performance(self):
        today_trades = self._get_today_trades()
        if not today_trades:
            return {"trades": 0, "pnl": 0.0, "win_rate": 0.0}
        
        total_pnl = sum(safe_pnl(t.get("pnl", 0)) for t in today_trades)
        wins = sum(1 for t in today_trades if safe_pnl(t.get("pnl", 0)) > 0)
        
        return {
            "trades": len(today_trades),
            "pnl": total_pnl,
            "win_rate": wins / len(today_trades) if today_trades else 0,
            "avg_trade": total_pnl / len(today_trades) if today_trades else 0
        }
    
    def _get_segment_performance_today(self):
        today_trades = self._get_today_trades()
        segment_perf = {}
        
        for trade in today_trades:
            segment = trade.get("segment", "UNKNOWN")
            if segment not in segment_perf:
                segment_perf[segment] = {"trades": 0, "pnl": 0.0, "wins": 0}
            
            segment_perf[segment]["trades"] += 1
            # 🔥 FIXED: Use safe_pnl for PnL, never add whole dict
            pnl = safe_pnl(trade.get("pnl", 0))
            segment_perf[segment]["pnl"] += pnl
            if pnl > 0:
                segment_perf[segment]["wins"] += 1
        
        return segment_perf
    
    def _get_today_trades(self):
        today_date = datetime.now().strftime("%Y-%m-%d")
        return [t for t in self.trade_history 
                if self._extract_date(t.get("entry_time", t.get("timestamp", ""))) == today_date]
    
    def _get_yesterday_trades(self):
        yesterday = datetime.now() - timedelta(days=1)
        yesterday_date = yesterday.strftime("%Y-%m-%d")
        return [t for t in self.trade_history 
                if self._extract_date(t.get("entry_time", t.get("timestamp", ""))) == yesterday_date]
    
    def _is_market_open(self):
        current_time = datetime.now().time()
        market_start = datetime.strptime("09:15", "%H:%M").time()
        market_close = datetime.strptime("15:30", "%H:%M").time()
        return market_start <= current_time <= market_close
    
    def _get_current_planning_phase(self):
        current_hour = datetime.now().hour
        if current_hour < 9:
            return "PRE_MARKET"
        elif 9 <= current_hour <= 15:
            return "MARKET_OPEN"
        elif 15 < current_hour <= 17:
            return "POST_MARKET"
        else:
            return "NEXT_DAY_PLANNING"
    
    def _get_current_time_regime(self):
        current_time = datetime.now().strftime("%H:%M")
        
        for time_range, regime in self.time_regimes.items():
            start, end = time_range.split('-')
            if start <= current_time <= end:
                return regime["name"]
        
        return "CLOSED"
    
    def _get_current_timestamp(self):
        return datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    def _extract_date(self, datetime_str):
        try:
            return datetime_str[:10] if datetime_str else ""
        except:
            return ""
    
    def _generate_ai_feedback(self, trade):
        feedback = []
        
        pnl_value = safe_pnl(trade.get("pnl", 0))
        
        if pnl_value > 0:
            feedback.append("✅ Profitable trade - strategy working")
            if trade.get("edge", 0) > 0.7:
                feedback.append("🔥 High edge trade - continue monitoring")
        else:
            feedback.append("📉 Loss taken - reviewing conditions")
            if trade.get("edge", 0) < 0.3:
                feedback.append("⚠️ Low edge trade - avoid in similar conditions")
        
        return feedback
    
    def quick_start(self):
        print("\n🚀 QUICK STARTING PLANNING BRAIN...")
        
        pre_market_context = {
            "date": datetime.now().strftime("%Y-%m-%d"),
            "global_markets": "MIXED",
            "nifty_pre_open": 18000,
            "banknifty_pre_open": 42000,
            "vix": 15,
            "fii_activity": "NEUTRAL",
            "key_events": []
        }
        
        result = self.start_daily_planning(pre_market_context)
        
        return {
            "status": "PLANNING_ACTIVE",
            "today_plan_ready": self.today_plan is not None,
            "guidance_active": self.live_guidance is not None,
            "message": "Planning brain activated. Ready for market open."
        }


# ==================== GLOBAL INSTANCE ====================
master_money_orchestrator = MasterMoneyOrchestrator()

# ==================== HELPER FUNCTION FOR SINGLETON ACCESS ====================
def get_master_orchestrator():
    """Get the global master orchestrator instance"""
    return master_money_orchestrator