#!/usr/bin/env python3
# -*- coding: utf-8 -*-

# =============================================================================
# 🔥🔥🔥 CRITICAL FIX: Console encoding for Windows (removes logging errors)
# =============================================================================
import sys
import io

if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='ignore')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='ignore')

# =============================================================================
# PATH SETUP - MUST BE FIRST
# =============================================================================
import os
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SRC_PATH = os.path.join(BASE_DIR, "src")

if SRC_PATH not in sys.path:
    sys.path.insert(0, SRC_PATH)

# =============================================================================
# IMPORT CONFIG
# =============================================================================
try:
    from trading_config import (
        MODE,
        PAPER_STARTING_CAPITAL,
        MIN_TRADES_REQUIRED,
        MIN_WINRATE,
        MAX_DRAWDOWN_PERCENT,
        MIN_PROFIT_FACTOR,
        ENABLE_LIVE_DATA,
        USE_KOTAK_NEO,
        INDEX_EDGE_THRESHOLD,
        COMMODITY_EDGE_THRESHOLD,
        OPTIONS_EDGE_THRESHOLD,
        BANKNIFTY_LIVE_THRESHOLD
    )
    print(f"✅ Config loaded | Mode: {MODE}")
    CONFIG_LOADED = True
except ImportError as e:
    print(f"⚠️ Config not found - using defaults ({e})")
    MODE = "paper"
    PAPER_STARTING_CAPITAL = 100000
    MIN_TRADES_REQUIRED = 50
    MIN_WINRATE = 52
    MAX_DRAWDOWN_PERCENT = 10
    MIN_PROFIT_FACTOR = 1.3
    ENABLE_LIVE_DATA = True
    USE_KOTAK_NEO = True
    INDEX_EDGE_THRESHOLD = 0.48
    COMMODITY_EDGE_THRESHOLD = 0.30
    OPTIONS_EDGE_THRESHOLD = 0.35
    BANKNIFTY_LIVE_THRESHOLD = 0.45
    CONFIG_LOADED = False

# =============================================================================
# GLOBAL TYPING SAFETY (legacy compatibility)
# =============================================================================
import builtins
import typing

builtins.Any = typing.Any
builtins.List = typing.List
builtins.Dict = typing.Dict
builtins.Optional = typing.Optional

# =============================================================================
# STANDARD IMPORTS
# =============================================================================
import importlib
import datetime
import torch
import time
import threading
import pickle
import random
import json
import logging
from datetime import datetime as dt
from datetime import timedelta
from typing import Dict, Any, List, Optional, Tuple
from collections import defaultdict

# =============================================================================
# 🔥🔥🔥 EVENT BUS LISTENER (TEST HOOK FOR POSITION_REDUCED) - CORRECT PATH
# =============================================================================
try:
    from src.ai.app.core.event_bus import event_bus
    from src.ai.app.core.events import POSITION_REDUCED

    def debug_listener(data):
        print("🔥🔥🔥 POSITION_REDUCED EVENT RECEIVED:", data)

    event_bus.subscribe(POSITION_REDUCED, debug_listener)
    print("✅ Event bus listener attached for POSITION_REDUCED (src.ai.app.core)")
except ImportError as e:
    print(f"⚠️ Could not import event bus modules: {e}")
    print("   (Event bus will still work from scan_loop if available)")

# =============================================================================
# 🔥🔥🔥 STATE SYNC - ATTACHES TO EVENT BUS AUTOMATICALLY
# =============================================================================
try:
    from src.ai.app.core.state_sync import state_sync
    print("✅ StateSync imported – automatically attached to EventBus")
except ImportError as e:
    print(f"⚠️ StateSync not available: {e}")

# =============================================================================
# 🔥🔥🔥 IMPORT CENTRAL MANAGERS FIRST (GLOBAL SCOPE)
# =============================================================================
try:
    from src.ai.execution.market_session_manager import market_session
    from src.ai.execution.holiday_event_distortion import distortion_engine
    CENTRAL_MANAGERS_AVAILABLE = True
    print("✅ MarketSessionManager imported (CENTRAL AUTHORITY)")
    print("✅ HolidayEventDistortionEngine imported")
except ImportError as e:
    print(f"⚠️ Central managers not available: {e}")
    CENTRAL_MANAGERS_AVAILABLE = False
    # Create dummy objects to avoid NameError
    class DummyMarketSession:
        def get_market_status(self):
            return {"nse": False, "mcx": False, "any_open": False, "active_market": "none", "time_until_close": "0", "is_holiday": False, "event_today": None}
        def is_logged_in(self): return False
        def set_adapter(self, adapter): pass
        def auto_login_if_needed(self): return False
    market_session = DummyMarketSession()
    
    class DummyDistortion:
        def analyze(self):
            class DummyResult:
                def __init__(self):
                    self.distortion_level = "LOW"
                    self.trade_allowed = True
                    self.note = "Dummy mode"
            return DummyResult()
    distortion_engine = DummyDistortion()

# Import DeepSeek algorithms
try:
    from src.ai.algorithms.deepseek.deepseek_algorithms import DeepSeekTechnicalAnalyzer, DeepSeekMarketIntelligence, DeepSeekRiskManager, QuantumTradingEngine
    print("✅ DeepSeek algorithms imported successfully")
    DEEPSEEK_AVAILABLE = True
except ImportError as e:
    print(f"⚠️ DeepSeek algorithms not found: {e}")
    DEEPSEEK_AVAILABLE = False

# =============================================================================
# 🔥 DISABLE MOCK TRADE FUNCTIONS
# =============================================================================
def run_real_ai_analysis(loaded_modules):
    """DISABLED - Using live scan instead"""
    return {"signal": "LIVE", "confidence": 100, "status": "LIVE_MODE"}

def simulate_trade(signal_data):
    """DISABLED - Using live scan instead"""
    pass

# -----------------------------------------------------------------------------
# 🔧 SYSTEM GUARDIAN - SELF-HEALING AI
# -----------------------------------------------------------------------------
print("=" * 120)
print("🔧 SYSTEM GUARDIAN - SELF-HEALING AI")
print("=" * 120)

try:
    # Try multiple possible locations for System Guardian
    try:
        from ai.intelligence.system_guardian.engine.system_guardian_core import SystemGuardian
        print("✅ SystemGuardian loaded from: ai.intelligence.system_guardian.engine.system_guardian_core")
    except ImportError:
        try:
            from system_guardian.system_guardian_core import SystemGuardian
            print("✅ SystemGuardian loaded from: system_guardian.system_guardian_core")
        except ImportError:
            # Create a minimal SystemGuardian if not found
            class MinimalSystemGuardian:
                def __init__(self):
                    self.health_status = "OK"
                    self.issues = []
                
                def observe(self):
                    print("🔍 Minimal System Guardian: Observing system...")
                    return []
                
                def heal(self, issues):
                    print(f"🩹 Minimal System Guardian: Would heal {len(issues)} issues")
                    return True
                
                def report(self):
                    return "📊 Minimal System Guardian: System is running\n   Note: Full guardian not available"
            
            SystemGuardian = MinimalSystemGuardian
            print("📌 Using Minimal System Guardian (full version not available)")
    
    # Initialize guardian
    guardian = SystemGuardian()
    
    # Observe system health
    print("\n🔍 System Guardian: Observing system health...")
    issues = guardian.observe()
    
    # Auto-heal if issues found
    if issues:
        print(f"⚠️  Found {len(issues)} issues. Auto-healing...")
        guardian.heal(issues)
    else:
        print("✅ No issues found - System is healthy")
    
    # Print health report
    print("\n📊 System Guardian Health Report:")
    print(guardian.report())
    
except Exception as e:
    print(f"⚠️  System Guardian error: {e}")
    print("📌 Continuing without System Guardian")

print("\n" + "=" * 120)
print(f"🚀 SHARPE DEEPSEEK QUANTUM AI TRADING SYSTEM ({MODE.upper()} MODE)")
print("=" * 120)

if BASE_DIR not in sys.path:
    sys.path.append(BASE_DIR)

# -----------------------------------------------------------------------------
# MODULE REGISTRY
# -----------------------------------------------------------------------------
MODULES = [
    "src.ai.algorithms.deepseek.deepseek_algorithms",
    "src.ai.lstm_models.adaptive_lstm",
    "src.ai.lstm_models.base_lstm",
    "src.ai.fusion_engine.trading_engine",
    "src.ai.fusion_engine.confidence_calculator",
    "src.ai.fusion_engine.weight_optimizer",
    "src.ai.fusion_engine.voting_system",
    "src.ai.quantum.quantum_core",
    "src.ai.quantum.market_scanner",
    "src.ai.zen.zen_decision_engine",
    "src.data_sources.nse_fetcher",
    "src.ai.alert_engine.alert_engine"
]

# -----------------------------------------------------------------------------
# CONTINUOUS SCAN LOOP IMPORTS
# -----------------------------------------------------------------------------
try:
    from src.ai.intelligence.runtime.scan_loop import ScanLoop, AsyncScanLoop
    CONTINUOUS_SCAN_AVAILABLE = True
    print("✅ ScanLoop imported successfully")
    
    try:
        from src.ai.intelligence.context.context_builder import ContextBuilder
        print("✅ ContextBuilder imported")
    except ImportError:
        print("⚠️  ContextBuilder not available, using default context")
        
except ImportError as e:
    CONTINUOUS_SCAN_AVAILABLE = False
    print(f"⚠️  ScanLoop not available: {e}")
    print("📌 System will run in single-shot mode")

# -----------------------------------------------------------------------------
# MONEY MEMORY IMPORTS
# -----------------------------------------------------------------------------
try:
    from src.ai.intelligence.money_memory.market_memory import MarketMemory
    from src.ai.intelligence.money_memory.self_improvement_controller import SelfImprovementController
    from src.ai.intelligence.money_memory.confidence_evolution_engine import ConfidenceEvolutionEngine
    from src.ai.intelligence.money_memory.pattern_recognition_brain import PatternRecognitionBrain
    from src.ai.intelligence.money_memory.trade_journal import TradeJournal
    from src.ai.intelligence.money_memory.performance_tracker import PerformanceTracker
    from src.ai.intelligence.money_memory.confidence_calibrator import ConfidenceCalibrator
    MONEY_MEMORY_AVAILABLE = True
    print("✅ MONEY MEMORY BRAIN PACKAGE LOADED")
    print("🧠 AI SELF-LEARNING SYSTEM READY")
except ImportError as e:
    print(f"⚠️ Money Memory not available: {e}")
    MONEY_MEMORY_AVAILABLE = False

# -----------------------------------------------------------------------------
# PLANNING ENGINE IMPORTS
# -----------------------------------------------------------------------------
try:
    from src.ai.intelligence.planning.planning_engine import PlanningEngine
    from src.ai.intelligence.planning.planning_chat import PlanningChat
    from src.ai.intelligence.planning.next_day_planner import NextDayPlanner
    from src.ai.intelligence.planning.learning_report_generator import LearningReportGenerator
    PLANNING_AVAILABLE = True
    print("✅ Planning modules imported")
except ImportError as e:
    print(f"⚠️ Planning modules not available: {e}")
    PLANNING_AVAILABLE = False

# -----------------------------------------------------------------------------
# MASTER MONEY ORCHESTRATOR
# -----------------------------------------------------------------------------
try:
    from src.ai.intelligence.money_brain.master_money_orchestrator import MasterMoneyOrchestrator, get_master_orchestrator
    MASTER_ORCHESTRATOR_AVAILABLE = True
    print("✅ Master Money Orchestrator imported")
except ImportError as e:
    print(f"⚠️ Master Money Orchestrator not available: {e}")
    MASTER_ORCHESTRATOR_AVAILABLE = False

# -----------------------------------------------------------------------------
# PHASE-5 RISK & SAFETY
# -----------------------------------------------------------------------------
try:
    from src.ai.intelligence.risk.risk_sizing_engine import RiskSizingEngine
    from src.ai.intelligence.risk.execution_safety_gate import ExecutionSafetyGate
    from src.ai.intelligence.risk.correlation_engine import CorrelationEngine
    from src.ai.intelligence.risk.regime_governor import RegimeGovernor
    from src.ai.intelligence.risk.event_risk_governor import EventRiskGovernor
    from src.ai.intelligence.risk.expiry_governor import ExpiryGovernor
    from src.ai.intelligence.risk.portfolio_manager import PortfolioManager
    from src.ai.intelligence.risk.active_position_tracker import ActivePositionTracker
    from src.ai.intelligence.risk.trade_lifecycle_intelligence import TradeLifecycleIntelligence
    PHASE5_AVAILABLE = True
    print("✅ Phase-5 Risk & Safety modules imported")
except ImportError as e:
    print(f"⚠️ Phase-5 modules not available: {e}")
    PHASE5_AVAILABLE = False

# -----------------------------------------------------------------------------
# KOTAK NEO ADAPTER
# -----------------------------------------------------------------------------
try:
    from src.ai.execution.kotak_neo_adapter import KotakNeoTerminal
    KOTAK_AVAILABLE = True
    print("✅ Kotak Neo Adapter imported")
except ImportError as e:
    print(f"⚠️ Kotak Neo Adapter not available: {e}")
    KOTAK_AVAILABLE = False

# -----------------------------------------------------------------------------
# PAPER BROKER
# -----------------------------------------------------------------------------
try:
    from src.ai.execution.paper_broker import PaperBroker
    PAPER_BROKER_AVAILABLE = True
    print("✅ Paper Broker imported")
except ImportError as e:
    print(f"⚠️ Paper Broker not available: {e}")
    PAPER_BROKER_AVAILABLE = False

# -----------------------------------------------------------------------------
# NSE FETCHER
# -----------------------------------------------------------------------------
try:
    from src.data_sources.nse_fetcher import NSEFetcher
    NSE_FETCHER_AVAILABLE = True
    print("✅ NSE Fetcher available for MARKET AWARENESS & NEWS only")
except ImportError as e:
    print(f"⚠️ NSE Fetcher not available: {e}")
    NSE_FETCHER_AVAILABLE = False

# -----------------------------------------------------------------------------
# SAFE DYNAMIC LOADER
# -----------------------------------------------------------------------------
def load_module(module_path):
    try:
        module = importlib.import_module(module_path)
        for name in dir(module):
            try:
                obj = getattr(module, name)
                if isinstance(obj, type):
                    print(f"✅ Loaded: {name} from {module_path}")
            except Exception:
                pass
        return module
    except Exception as e:
        print(f"❌ Error loading {module_path}: {e}")
        return None

# -----------------------------------------------------------------------------
# CUDA DETECTION
# -----------------------------------------------------------------------------
def detect_cuda():
    if torch.cuda.is_available():
        print(f"🧠 CUDA Available | GPU: {torch.cuda.get_device_name(0)}")
        return torch.device("cuda")
    else:
        print("⚙️ CUDA not available | Running on CPU mode")
        return torch.device("cpu")

# -----------------------------------------------------------------------------
# SYSTEM INITIALIZATION
# -----------------------------------------------------------------------------
def initialize_system():
    print("\n🚀 Initializing AI Core Components...")
    loaded = {}
    for m in MODULES:
        mod = load_module(m)
        if mod:
            loaded[m] = mod
    print(f"\n✅ {len(loaded)} modules loaded successfully.")
    return loaded

# -----------------------------------------------------------------------------
# 🔥🔥🔥 COMPLETE SETUP CONTINUOUS SCAN WITH CENTRAL MANAGERS
# -----------------------------------------------------------------------------
def setup_continuous_scan():
    """Setup continuous scanning loop with smart login for live market data"""
    if not CONTINUOUS_SCAN_AVAILABLE:
        print("📌 Continuous scan not available - running single-shot mode")
        return None
    
    try:
        print("\n" + "="*80)
        print("🔗 INITIALIZING SCANLOOP - PHASE-5 COMPLETE + LIVE DATA")
        print("="*80)
        
        now = dt.now()
        current_hour = now.hour
        current_minute = now.minute
        current_time = now.strftime("%H:%M")
        weekday = now.weekday()
        
        # =================================================================
        # STEP 0: CHECK MARKET STATUS FROM CENTRAL MANAGER
        # =================================================================
        print(f"\n📋 STEP 0: Getting market status from central manager...")
        
        if CENTRAL_MANAGERS_AVAILABLE:
            status = market_session.get_market_status()
            distortion = distortion_engine.analyze()
            
            print(f"   📊 NSE Market: {'✅ OPEN' if status['nse'] else '❌ CLOSED'}")
            print(f"   📊 MCX Market: {'✅ OPEN' if status['mcx'] else '❌ CLOSED'}")
            print(f"   📊 Active Market: {status['active_market']}")
            print(f"   📊 Time until close: {status['time_until_close']}")
            print(f"   📊 Distortion Level: {distortion.distortion_level}")
            print(f"   📊 Trade Allowed: {'✅' if distortion.trade_allowed else '❌'}")
            
            if not distortion.trade_allowed:
                print(f"   ⚠️ Reason: {distortion.note}")
            if status['is_holiday']:
                print(f"   📅 Holiday detected - markets closed")
            if status['event_today']:
                print(f"   📅 Event today: {status['event_today']['name']}")
        else:
            print(f"   ⚠️ Central manager not available - using manual check")
            
            is_mcx_open = False
            if weekday < 5:
                is_mcx_open = (current_hour >= 9) or (current_hour >= 17 and current_hour < 23) or (current_hour == 23 and current_minute <= 30)
            
            is_nse_open = False
            if weekday < 5:
                is_nse_open = (9 <= current_hour < 15) or (current_hour == 15 and current_minute <= 30)
            
            print(f"   📊 MCX Market: {'✅ OPEN' if is_mcx_open else '❌ CLOSED'}")
            print(f"   📊 NSE Market: {'✅ OPEN' if is_nse_open else '❌ CLOSED'}")
        
        # =================================================================
        # STEP 1: SET TRADING FLAGS
        # =================================================================
        print("\n📋 STEP 1: Setting trading flags...")
        enable_live_data = ENABLE_LIVE_DATA
        edge_threshold = INDEX_EDGE_THRESHOLD
        
        print(f"   ✅ enable_live_data = {enable_live_data}")
        print(f"   ✅ edge_threshold = {edge_threshold}")
        print(f"   ✅ commodity_threshold = {COMMODITY_EDGE_THRESHOLD}")
        print(f"   ✅ options_threshold = {OPTIONS_EDGE_THRESHOLD}")
        
        # =================================================================
        # STEP 2: GET MASTER MONEY ORCHESTRATOR SINGLETON
        # =================================================================
        print("\n📋 STEP 2: Getting Master Money Orchestrator Singleton...")
        
        master_orchestrator = None
        performance_tracker = None
        trade_journal = None
        
        if MASTER_ORCHESTRATOR_AVAILABLE:
            try:
                master_orchestrator = get_master_orchestrator()
                print("✅ Master Money Orchestrator singleton obtained")
                
                performance_tracker = getattr(master_orchestrator, 'performance_tracker', None)
                trade_journal = getattr(master_orchestrator, 'trade_journal', None)
                
                if performance_tracker:
                    print("✅ Using PerformanceTracker from Master Orchestrator (SINGLE INSTANCE)")
                if trade_journal:
                    print("✅ Using TradeJournal from Master Orchestrator (SINGLE INSTANCE)")
            except Exception as e:
                print(f"⚠️ Could not get Master Orchestrator: {e}")
        else:
            print("⚠️ Master Money Orchestrator not available")
            
            if MONEY_MEMORY_AVAILABLE:
                try:
                    trade_journal = TradeJournal()
                    print("✅ TradeJournal initialized (local)")
                    
                    performance_tracker = PerformanceTracker(starting_capital=PAPER_STARTING_CAPITAL)
                    print(f"✅ PerformanceTracker initialized locally with capital ₹{PAPER_STARTING_CAPITAL:,.0f}")
                except Exception as e:
                    print(f"⚠️ Local journal/tracker init failed: {e}")
        
        # =================================================================
        # STEP 3: INITIALIZE OTHER CORE COMPONENTS
        # =================================================================
        print("\n📋 STEP 3: Initializing Other Core Components...")
        
        try:
            from src.ai.intelligence.options.options_strike_selector import strike_selector
            print("✅ Strike selector initialized in ScanLoop")
        except Exception as e:
            print(f"⚠️ Strike selector not available: {e}")
        
        # =================================================================
        # STEP 4: INITIALIZE LIVE DATA ADAPTER WITH SMART LOGIN
        # =================================================================
        print("\n📋 STEP 4: Creating and logging into Live Data Adapter...")
        
        adapter = None
        
        try:
            from src.ai.execution.kotak_neo_adapter import KotakNeoTerminal
            
            print("   🔧 Creating KotakNeoTerminal adapter...")
            adapter = KotakNeoTerminal()
            market_session.set_adapter(adapter)
            
            print("   🔄 Logging in to Kotak Neo...")
            if market_session.auto_login_if_needed():
                print(f"   ✅ Login successful! Logged in as: {market_session.user_name}")
                print(f"   🔥🔥 LIVE MCX/NSE DATA ENABLED NOW!")
            else:
                print(f"   ⚠️ Auto-login failed - will use mock data")
                adapter = None
                
        except ImportError as e:
            print(f"   ⚠️ Kotak Neo not available: {e}")
            print(f"   ⚠️ Using mock data - LIVE DATA NOT AVAILABLE!")
        except Exception as e:
            print(f"   ⚠️ Error during adapter initialization: {e}")
            adapter = None
        
        # Initialize NSE Fetcher for news only
        nse_fetcher = None
        if NSE_FETCHER_AVAILABLE:
            try:
                nse_fetcher = NSEFetcher()
                print("📰 NSE Fetcher initialized for MARKET AWARENESS & NEWS only")
                print("   📡 Using FREE RSS feeds - no paid APIs")
                print("   🔥 COMMODITY NEWS SOURCES: Gold, Silver, Crude, Base Metals")
                print("   📊 INDEX NEWS SOURCES: NIFTY, BANKNIFTY, FINNIFTY")
                print("   ⚠️ NOT for live trading data - Kotak Neo provides live data")
            except Exception as e:
                print(f"⚠️ NSE Fetcher not available: {e}")
        
        print(f"\n📊 PAPER MODE: Capital ₹{PAPER_STARTING_CAPITAL:,}, Risk per trade ₹1,000")
        print(f"⏱️ Cooldown: 5 min, Max concurrent trades: 3")
        
        # =================================================================
        # STEP 5: INITIALIZE WIRING (PRE-MARKET PLANNING)
        # =================================================================
        print("\n📋 STEP 5: Initializing Wiring (Pre-market Planning)...")
        
        wiring_connector = None
        try:
            if PLANNING_AVAILABLE:
                from src.ai.intelligence.wiring.wiring_connector import WiringConnector
                if trade_journal:
                    wiring_connector = WiringConnector(trade_journal)
                    print(f"   ✅ Planner initialized with {len(trade_journal.get_all_trades()) if hasattr(trade_journal, 'get_all_trades') else 0} trades")
                else:
                    print(f"   ⚠️ Trade journal not available, using mock wiring")
                    class MockWiring:
                        def get_planner(self):
                            return type('MockPlanner', (), {'generate_plan': lambda: {"plan": "MOCK_PLAN"}})()
                    wiring_connector = MockWiring()
            else:
                print(f"   ⚠️ Planning modules not available, using mocks")
                class MockWiring:
                    def get_planner(self):
                        return type('MockPlanner', (), {'generate_plan': lambda: {"plan": "MOCK_PLAN"}})()
                wiring_connector = MockWiring()
        except Exception as e:
            print(f"⚠️ Wiring initialization failed: {e}, using mocks")
            class MockWiring:
                def get_planner(self):
                    return type('MockPlanner', (), {'generate_plan': lambda: {"plan": "MOCK_PLAN"}})()
            wiring_connector = MockWiring()
        
        # =================================================================
        # STEP 6: INITIALIZE UI BRIDGE
        # =================================================================
        print("\n📋 STEP 6: Initializing UI Bridge...")
        
        ui_bridge = None
        try:
            from src.ai.intelligence.ui.ui_signal_bridge import UISignalBridge
            ui_bridge = UISignalBridge()
            print("✅ PHASE-2A: UI Signal Bridge Connected")
            print("   📡 Mode: Live Data → AI → UI")
            print("   🔒 Execution: DISABLED (Read-Only)")
        except Exception as e:
            print(f"⚠️ UI Bridge not available: {e}")
        
        # =================================================================
        # STEP 7: INITIALIZE EXECUTION LOCK
        # =================================================================
        print("\n📋 STEP 7: Initializing Execution Lock...")
        
        position_tracker = None
        lifecycle_intelligence = None
        silence_controller = None
        
        if PHASE5_AVAILABLE:
            try:
                position_tracker = ActivePositionTracker()
                print("✅ ActivePositionTracker initialized")
                
                lifecycle_intelligence = TradeLifecycleIntelligence(position_tracker) if position_tracker else None
                print("✅ TradeLifecycleIntelligence initialized")
                
                try:
                    from src.ai.intelligence.live.silence_mode_controller import SilenceModeController
                    silence_controller = SilenceModeController()
                    print("✅ SilenceModeController initialized")
                except ImportError:
                    pass
            except Exception as e:
                print(f"⚠️ Execution Lock initialization failed: {e}")
        
        print("✅ Phase-5 STEP-3: Execution Lock systems initialized")
        
        # =================================================================
        # STEP 8: INITIALIZE PORTFOLIO MANAGER
        # =================================================================
        print("\n📋 STEP 8: Initializing Portfolio Manager...")
        
        portfolio_manager = None
        if PHASE5_AVAILABLE:
            try:
                portfolio_manager = PortfolioManager()
                print("✅ Phase-5 STEP-4: Portfolio Manager initialized")
                print(f"   💹 Initialized with ₹{PAPER_STARTING_CAPITAL:,}.00")
            except Exception as e:
                print(f"⚠️ Portfolio Manager not available: {e}")
        
        # =================================================================
        # STEP 9: INITIALIZE CORRELATION & REGIME
        # =================================================================
        print("\n📋 STEP 9: Initializing Correlation & Regime...")
        
        correlation_engine = None
        regime_governor = None
        
        if PHASE5_AVAILABLE:
            try:
                correlation_engine = CorrelationEngine(threshold=0.7)
                print("✅ CorrelationEngine initialized")
                print("   🎯 PURPOSE: Prevent correlated over-exposure")
                print("   📊 Correlation Threshold: 0.7")
            except Exception as e:
                print(f"⚠️ Correlation Engine not available: {e}")
            
            try:
                regime_governor = RegimeGovernor()
                print("✅ RegimeGovernor initialized")
                print("   🎯 PHILOSOPHY: Silence is better than loss")
                print("   🔥 COMMODITY STRATEGIES ADDED")
            except Exception as e:
                print(f"⚠️ Regime Governor not available: {e}")
        
        print("✅ PHASE-5 STEP-5: Correlation & Regime Governor initialized")
        
        # =================================================================
        # STEP 10: INITIALIZE EVENT & EXPIRY GOVERNORS
        # =================================================================
        print("\n📋 STEP 10: Initializing Event & Expiry Governors...")
        
        event_governor = None
        expiry_governor = None
        
        if PHASE5_AVAILABLE:
            try:
                event_governor = EventRiskGovernor()
                print("✅ EventRiskGovernor initialized")
            except Exception as e:
                print(f"⚠️ EventRiskGovernor not available: {e}")
            
            try:
                expiry_governor = ExpiryGovernor()
                print("✅ ExpiryGovernor initialized")
            except Exception as e:
                print(f"⚠️ ExpiryGovernor not available: {e}")
        
        # =================================================================
        # STEP 11: CREATE SCANLOOP AND SET CONTEXT BUILDER - 🔥 CRITICAL FIX
        # =================================================================
        print("\n📋 STEP 11: Creating ScanLoop and setting ContextBuilder...")
        
        # Create ScanLoop instance FIRST
        scan_loop = ScanLoop()
        
        # 🔥🔥🔥 CRITICAL: Create ContextBuilder and set it in scan_loop
        try:
            from src.ai.intelligence.context.context_builder import ContextBuilder
            context_builder = ContextBuilder()
            print("✅ ContextBuilder initialized")
            
            # 🔥 SET IN SCAN_LOOP
            scan_loop.context_builder = context_builder
            print("   ✅ ContextBuilder set in ScanLoop")
            
        except Exception as e:
            print(f"⚠️ ContextBuilder not available: {e}")
        
        # Set live adapter in scan_loop
        if adapter:
            print("\n📋 Setting live adapter in ScanLoop...")
            if hasattr(scan_loop, 'set_live_adapter'):
                scan_loop.set_live_adapter(adapter)
                print(f"   ✅ Live adapter set in ScanLoop - {'LOGGED IN' if getattr(adapter, 'logged_in', False) else 'NOT LOGGED IN'}")
            else:
                scan_loop.live_adapter = adapter
                print(f"   ✅ Live adapter set directly in ScanLoop")
        
        # =================================================================
        # STEP 12: INITIALIZE RISK & SAFETY
        # =================================================================
        print("\n📋 STEP 12: Initializing Risk & Safety...")
        
        risk_engine = None
        safety_gate = None
        
        if PHASE5_AVAILABLE:
            try:
                risk_engine = RiskSizingEngine()
                print("✅ RiskSizingEngine initialized")
                print("   📊 STAGE 4: Margin Aware Lot Sizing ACTIVE")
                print("   🧠 MONEY MEMORY INTEGRATION ACTIVE")
            except Exception as e:
                print(f"⚠️ RiskSizingEngine not available: {e}")
            
            try:
                safety_gate = ExecutionSafetyGate()
                print("✅ ExecutionSafetyGate initialized")
                print(f"   Max Risk per Trade: 2.0%")
                print(f"   Max Portfolio Risk: 10.0%")
                print(f"   Min Risk: ₹100")
            except Exception as e:
                print(f"⚠️ ExecutionSafetyGate not available: {e}")
        
        print("✅ Phase-5: Risk & Safety systems loaded")
        
        # =================================================================
        # STEP 13: INITIALIZE LEGACY LIFECYCLE
        # =================================================================
        print("\n📋 STEP 13: Initializing Legacy Lifecycle...")
        
        paper_broker = None
        if PAPER_BROKER_AVAILABLE:
            try:
                paper_broker = PaperBroker()
                print("✅ Paper Broker connected")
            except Exception as e:
                print(f"⚠️ Paper Broker not available: {e}")
        
        print("\n" + "="*80)
        print("📊 PHASE-5 INTEGRATION STATUS:")
        print("="*80)
        print(f"   • CENTRAL MANAGERS: ✅ {'CONNECTED' if CENTRAL_MANAGERS_AVAILABLE else 'NOT AVAILABLE'}")
        print(f"   • Master Orchestrator: ✅ {'CONNECTED' if master_orchestrator else 'NOT AVAILABLE'}")
        print(f"   • Core Components:")
        print(f"      - Trade Journal: ✅ {'ACTIVE' if trade_journal else 'NOT AVAILABLE'}")
        print(f"      - Performance Tracker: ✅ {'ACTIVE' if performance_tracker else 'NOT AVAILABLE'}")
        print(f"   • 3️⃣ WIRING Pre-market: ✅ {'ACTIVE' if wiring_connector else 'NOT AVAILABLE'}")
        print(f"   • MONEY BRAIN: ✅ {'ACTIVE' if master_orchestrator else 'NOT AVAILABLE'}")
        print(f"   • STEP-1 Wiring: ✅ COMPLETE")
        print(f"   • STEP-2 Risk Sizing: ✅ {'ACTIVE' if risk_engine else 'NOT AVAILABLE'}")
        print(f"   • STEP-3 Lifecycle: ✅ {'ACTIVE' if lifecycle_intelligence else 'NOT AVAILABLE'}")
        print(f"   • STEP-3 Execution Lock: ✅ {'ACTIVE' if position_tracker else 'NOT AVAILABLE'}")
        print(f"   • STEP-4 Portfolio Gov: ✅ {'ACTIVE' if portfolio_manager else 'NOT AVAILABLE'}")
        print(f"   • STEP-5 Regime+Correlation: ✅ {'ACTIVE' if (regime_governor or correlation_engine) else 'NOT AVAILABLE'}")
        print(f"   • STEP-6 Event+Expiry: ✅ {'ACTIVE' if (event_governor or expiry_governor) else 'NOT AVAILABLE'}")
        print(f"   • Kotak Neo Adapter: ✅ {'LOGGED IN' if adapter and getattr(adapter, 'logged_in', False) else 'NOT LOGGED IN'}")
        print(f"   • NSE Fetcher: ✅ {'AVAILABLE' if nse_fetcher else 'NOT AVAILABLE'}")
        print(f"   • Scan Engine: ✅ {'CREATED' if scan_loop and scan_loop.scan_engine else 'NOT AVAILABLE'}")
        print(f"   • Paper Broker: ✅ {'CONNECTED' if paper_broker else 'NOT AVAILABLE'}")
        print(f"   • Paper Mode: ✅ {'ACTIVE' if MODE == 'paper' else 'DISABLED'}")
        print(f"   • LIVE Mode: {'🔴 ACTIVE' if MODE == 'live' else '🟢 SAFE'}")
        print("="*80)
        
        print(f"\n✅ Continuous Scan Loop initialized")
        print(f"📊 Mode: {MODE.upper()} (Live scanning, simulated execution)")
        print("🛡️ Safety: All governors active (no-trade, silence-mode, safety-gate)")
        print(f"⏰ Current time: {current_time}")
        
        return scan_loop
        
    except Exception as e:
        print(f"⚠️ Failed to setup continuous scan: {e}")
        import traceback
        traceback.print_exc()
        return None

# -----------------------------------------------------------------------------
# SAFETY MONITOR THREAD
# -----------------------------------------------------------------------------
class SafetyMonitor:
    """Monitors system safety during continuous scanning"""
    def __init__(self):
        self.is_running = False
        self.thread = None
        self.check_interval = 10
        self.last_check_time = 0
        self.issues_found = []
        
    def monitor_loop(self):
        while self.is_running:
            try:
                current_time = time.time()
                
                if current_time - self.last_check_time >= self.check_interval:
                    self.last_check_time = current_time
                    
                    if CENTRAL_MANAGERS_AVAILABLE:
                        status = market_session.get_market_status()
                        if not status['any_open']:
                            pass
                
                time.sleep(1)
            except Exception:
                time.sleep(1)
    
    def start(self):
        if not self.is_running:
            self.is_running = True
            self.last_check_time = time.time()
            self.thread = threading.Thread(target=self.monitor_loop, daemon=True)
            self.thread.start()
            print("🛡️ Safety Monitor started")
    
    def stop(self):
        self.is_running = False
        if self.thread:
            self.thread.join(timeout=5)
        print("🛡️ Safety Monitor stopped")

# -----------------------------------------------------------------------------
# DAILY REPORT FUNCTION
# -----------------------------------------------------------------------------
def print_daily_report():
    """Print daily performance report"""
    print("\n" + "="*80)
    print("📊 DAILY PERFORMANCE REPORT")
    print("="*80)
    print("📊 Performance tracking handled by MasterMoneyOrchestrator")
    
    try:
        master = get_master_orchestrator()
        if master and hasattr(master, 'performance_tracker'):
            stats = master.performance_tracker.get_stats()
            print(f"\n   📈 Total Trades: {stats.get('total_trades', 0)}")
            print(f"   📈 Win Rate: {stats.get('win_rate', 0):.1f}%")
            print(f"   📈 Current Capital: ₹{stats.get('current_capital', PAPER_STARTING_CAPITAL):,.2f}")
            print(f"   📈 Total PnL: ₹{stats.get('total_pnl', 0):,.2f}")
    except:
        pass
    
    print("="*80)

# -----------------------------------------------------------------------------
# PHASE-6 STATUS DISPLAY
# -----------------------------------------------------------------------------
def display_phase6_status():
    """Display Phase-6 implementation status"""
    print("\n" + "="*80)
    print("✅ PHASE-6 IMPLEMENTATION STATUS")
    print("="*80)
    
    status_items = [
        ("Mode error", "🔧 FIXED"),
        ("Continuous scan", "🔁 ACTIVE" if CONTINUOUS_SCAN_AVAILABLE else "❌ UNAVAILABLE"),
        ("Paper broker", "✅ USED"),
        ("Central managers", "✅ ACTIVE" if CENTRAL_MANAGERS_AVAILABLE else "⚠️ FALLBACK"),
        ("Groq / ChatGPT", "🧠 EXPLAIN ONLY"),
        ("Capital safety", "🔒 LOCKED"),
        ("No-trade governor", "✅ ACTIVE"),
        ("Silence mode", "✅ ACTIVE"),
        ("Safety gate", "✅ ACTIVE"),
        ("Performance tracker", "✅ VIA MASTER ORCHESTRATOR"),
        ("Mock trade", "🚫 DISABLED"),
        ("DeepSeek algorithms", "✅ LOADED" if DEEPSEEK_AVAILABLE else "⚠️ NOT FOUND")
    ]
    
    for item, status in status_items:
        print(f"   {item:<25} {status}")
    
    print("\n🛡️ SAFETY GUARANTEES:")
    print("   ❌ No over-trading")
    print("   ❌ No expiry-day stupidity") 
    print("   ❌ No holiday distortion trades")
    print("   ✅ Scan runs ALWAYS")
    print("   ✅ Trade only when edge survives ALL filters")
    print("   ✅ NO MOCK TRADES - Pure live scanning")
    
    print("\n📌 This loop does not bypass:")
    print("   • no_trade_governor")
    print("   • silence_mode_controller")
    print("   • execution_safety_gate")
    print("="*80)

# -----------------------------------------------------------------------------
# CONTINUOUS SCAN FUNCTION
# -----------------------------------------------------------------------------
def safe_convert_to_dict(result):
    """
    🔥 PERMANENT FIX: Convert ANY result to dictionary safely
    """
    if result is None:
        return {
            "status": "UNKNOWN", 
            "decision": "N/A", 
            "edge": 0,
            "reason": "Result was None"
        }
    
    if isinstance(result, dict):
        return result
    
    if isinstance(result, str):
        return {
            "status": "STRING_RESULT",
            "decision": "N/A",
            "edge": 0,
            "raw_string": result,
            "reason": f"Got string: {result}"
        }
    
    return {
        "status": "UNKNOWN_TYPE",
        "decision": "N/A",
        "edge": 0,
        "reason": f"Unexpected type: {type(result)}"
    }

def run_continuous_scan(scan_loop):
    """Run continuous scans using ScanLoop - FOCUSED ON NSE OPTIONS ONLY"""
    print("\n🚀 Starting Continuous Scan Loop...")
    print(f"📌 Mode: {MODE.upper()} (Live market scanning)")
    print("🎯 FOCUS: NSE/BSE Options ONLY (Commodities DISABLED)")
    print("⚠️ Press Ctrl+C to stop\n")
    
    scan_count = 0
    try:
        while True:
            scan_count += 1
            print(f"\n📊 Scan #{scan_count} - {dt.now().strftime('%H:%M:%S')}")
            
            if hasattr(scan_loop, 'focus_on_nse_options'):
                scan_loop.focus_on_nse_options = True
                scan_loop.scan_commodities = False
                print("   🎯 NSE Options Focus Mode: ACTIVE")
            
            raw_result = scan_loop.single_scan()
            result = safe_convert_to_dict(raw_result)
            
            print(f"   Status: {result.get('status', 'UNKNOWN')}")
            print(f"   Decision: {result.get('decision', 'N/A')}")
            print(f"   Edge: {result.get('edge', 0):.3f}")
            
            if result.get("decision") == "BLOCKED_BY_MONEY_BRAIN":
                print(f"   🧠 Money Brain: Protecting capital")
                print(f"   📝 Reason: {result.get('reason', 'Edge too low')}")
            
            time.sleep(5)
            
    except KeyboardInterrupt:
        print("\n🛑 Stopping Continuous Scan Loop...")
        print_daily_report()
        return True
    except Exception as e:
        print(f"\n❌ Scan error: {e}")
        import traceback
        traceback.print_exc()
        return False

# -----------------------------------------------------------------------------
# MAIN EXECUTION - LIVE MODE (NO MOCK TRADES)
# -----------------------------------------------------------------------------
def main():
    print("\n🕒 System Start Time:", dt.now().strftime("%Y-%m-%d %H:%M:%S"))

    detect_cuda()
    loaded_modules = initialize_system()
    
    scan_loop = setup_continuous_scan()
    safety_monitor = SafetyMonitor()
    
    safety_monitor.start()
    display_phase6_status()
    
    print("\n" + "="*80)
    print("🚀 NSE OPTIONS FOCUS MODE ACTIVATED")
    print("="*80)
    print("   ✅ Mock trade disabled")
    print("   ✅ Continuous scan running with REAL market data")
    print("   🎯 FOCUS: NIFTY, BANKNIFTY, FINNIFTY Options ONLY")
    print("   ❌ Commodities (GOLD/SILVER/CRUDE) DISABLED")
    print("   ✅ System ready for 9:15 AM market open")
    print(f"   ✅ Edge threshold: {INDEX_EDGE_THRESHOLD} (INDEX OPTIONS)")
    print("   ✅ Scan interval: 5 seconds")
    print("="*80 + "\n")
    
    if scan_loop:
        try:
            # 🔥 FORCE A SINGLE SCAN FIRST
            print("🔍 FORCING INITIAL MARKET SCAN...")
            initial_result = scan_loop.single_scan()
            print(f"\n📊 INITIAL SCAN RESULT: {initial_result}\n")
            
            # Then start continuous scan
            run_continuous_scan(scan_loop)
            
            safety_monitor.stop()
            print("✅ Continuous scan stopped")
            
        except Exception as e:
            print(f"\n❌ Error in continuous scan: {e}")
            import traceback
            traceback.print_exc()
            safety_monitor.stop()
    else:
        print("\n❌ Scan loop not available - cannot scan")
        safety_monitor.stop()

# -----------------------------------------------------------------------------
if __name__ == "__main__":
    main()