# scan_loop.py - FINAL V9.1 – FULL CAPITAL PROTECTION INTEGRATION + CLARITY PRINTS
"""
🔥 SCAN LOOP V9.1 – CENTRALBRAIN REMOVED + PRO PRINT LAYER + CAPITAL PROTECTION GUARDS
✅ REMOVED: CentralDecisionBrain import, _get_central_brain_instance, all references
✅ MoneyBrain is now the ONLY authority for trade decisions
✅ PRO UPGRADE: AI exit engine prints in specified formats
✅ CAPITAL PROTECTION: Daily loss limit, open risk budget – new trades blocked if breached
✅ ADDED: Clear diagnostic prints when trade is blocked by capital protection
✅ Cleaner startup, no advisory layer
"""

import sys
import os
import time
import re
import math
import logging
from datetime import datetime
from typing import Dict, Any, List, Optional, Tuple
from types import ModuleType
from collections import deque

# ============================================================================
# DEV_FALLBACK_MODE - Only inject dummies in development
# ============================================================================
DEV_FALLBACK_MODE = os.getenv("DEV_FALLBACK_MODE", "false").lower() == "true"
if DEV_FALLBACK_MODE:
    print("⚠️ DEV_FALLBACK_MODE ENABLED - dummy modules will be injected for missing imports")
else:
    print("✅ PRODUCTION MODE - missing imports will raise errors")

# ============================================================================
# DUMMY CLASSES FOR MISSING AGENTS (only if DEV_FALLBACK_MODE, all lightweight)
# ============================================================================
class DummyStructureDecisionEngine:
    def __init__(self, *args, **kwargs): pass
    def decide(self, context): return {"recommended_structure": "NO_TRADE", "confidence_score": 0, "expected_value": 0}
    def __call__(self, *args, **kwargs): return self

class DummyZenDecisionEngine:
    def __init__(self, *args, **kwargs): pass
    def validate(self, decision): return {"approved": True}
    def __call__(self, *args, **kwargs): return self

class DummyTechnicalLevels:
    def __init__(self, candles=None): self.candles = candles or []
    def snapshot(self): return {"trend": "NEUTRAL", "regime": "UNKNOWN", "vwap": 0.0, "pivot": 0.0, "breakout": {}, "levels": {}, "futures_allowed": False}

class DummyBaseAgent: pass

_DUMMY_MODULES = {
    'src.ai.intelligence.agents.structure_decision_engine': {
        'StructureDecisionEngine': DummyStructureDecisionEngine,
        'structure_decision_engine': DummyStructureDecisionEngine(),
    },
    'src.ai.intelligence.agents.zen_decision_engine': {
        'ZenDecisionEngine': DummyZenDecisionEngine,
        'zen_decision_engine': DummyZenDecisionEngine(),
    },
    'src.ai.intelligence.options.technical_levels': {
        'TechnicalLevels': DummyTechnicalLevels,
        'technical_levels': DummyTechnicalLevels(),
    },
    'src.ai.intelligence.agents.sentiment_agent': {'SentimentAgent': DummyBaseAgent},
    'src.ai.intelligence.agents.strategy_agent': {'StrategyAgent': DummyBaseAgent},
    'src.ai.intelligence.agents.technical_agent': {'TechnicalAgent': DummyBaseAgent},
    'src.ai.intelligence.agents.base_agent': {'BaseAgent': DummyBaseAgent},
}

if DEV_FALLBACK_MODE:
    for module_path, attrs in _DUMMY_MODULES.items():
        if module_path not in sys.modules:
            dummy = ModuleType(module_path)
            for name, value in attrs.items():
                setattr(dummy, name, value)
            sys.modules[module_path] = dummy
            print(f"⚠️ DEV: dummy module injected: {module_path}")
else:
    print("✅ Production mode: no dummy injection")

# Mute NASA logger
logging.getLogger('src.ai.intelligence.agents.structure_decision_engine').addHandler(logging.NullHandler())

# ============================================================================
# RUNTIME BRIDGE (optional, lightweight)
# ============================================================================
RUNTIME_BRIDGE_AVAILABLE = False
runtime_bridge = None
try:
    from src.ai.app.core.runtime_bridge import runtime_bridge
    RUNTIME_BRIDGE_AVAILABLE = True
    print("✅ Runtime bridge loaded")
except ImportError:
    print("⚠️ Runtime bridge not available")

# ============================================================================
# EVENT BUS (optional, lightweight)
# ============================================================================
EVENT_BUS_AVAILABLE = False
event_bus = None
POSITION_REDUCED = "POSITION_REDUCED"
try:
    from app.core.event_bus import event_bus
    from app.core.events import POSITION_REDUCED
    EVENT_BUS_AVAILABLE = True
    print("✅ Event bus loaded from app.core")
except ImportError:
    try:
        from src.ai.app.core.event_bus import event_bus
        from src.ai.app.core.events import POSITION_REDUCED
        EVENT_BUS_AVAILABLE = True
        print("✅ Event bus loaded from src.ai.app.core")
    except ImportError:
        class DummyEventBus:
            def emit(self, *args, **kwargs): pass
            def subscribe(self, *args, **kwargs): pass
        event_bus = DummyEventBus()
        EVENT_BUS_AVAILABLE = False
        print("⚠️ Event bus not available")

# ============================================================================
# CONSTANTS
# ============================================================================
MAX_API_CALLS_PER_MINUTE = 100
RATE_LIMIT_WARNING_THRESHOLD = 0.8
RATE_LIMIT_CRITICAL_THRESHOLD = 0.95

_scan_loop_instance = None
_rate_limit_tracker = None

# ============================================================================
# HELPER FUNCTIONS (lightweight, no heavy imports)
# ============================================================================
def parse_symbol(symbol: str) -> Tuple[Optional[int], Optional[str]]:
    if not symbol:
        return None, None
    symbol = symbol.upper()
    match = re.search(r'(\d+)(CE|PE)', symbol, re.IGNORECASE)
    if match:
        return int(match.group(1)), match.group(2).upper()
    if "STRADDLE" in symbol:
        strike_match = re.search(r'(\d+)', symbol)
        if strike_match:
            return int(strike_match.group(1)), "STRADDLE"
    return None, None

def get_option_price(symbol: str, chain_data: List) -> float:
    if not chain_data:
        return 0.0
    strike, opt_type = parse_symbol(symbol)
    if strike is None or opt_type is None:
        return 0.0
    if opt_type == "STRADDLE":
        ce_price = pe_price = 0.0
        for opt in chain_data:
            opt_strike = opt.get("strike") or opt.get("strikePrice") or 0
            o_type = str(opt.get("type") or opt.get("optionType") or "").upper()
            try:
                opt_strike = int(opt_strike)
            except (ValueError, TypeError):
                continue
            if opt_strike == strike:
                ltp = opt.get("ltp") or opt.get("last_price") or 0
                if ltp:
                    if o_type == "CE":
                        ce_price = float(ltp)
                    elif o_type == "PE":
                        pe_price = float(ltp)
        total = ce_price + pe_price
        return total if total > 0 else 0.0
    for opt in chain_data:
        opt_strike = opt.get("strike") or opt.get("strikePrice") or 0
        opt_type_val = str(opt.get("type") or opt.get("optionType") or "").upper()
        try:
            opt_strike = int(opt_strike)
        except (ValueError, TypeError):
            continue
        if opt_strike == strike and opt_type_val == opt_type:
            ltp = opt.get("ltp") or opt.get("last_price") or 0
            if ltp and float(ltp) > 0:
                return float(ltp)
    return 0.0

def norm_cdf(x: float) -> float:
    return (1.0 + math.erf(x / math.sqrt(2.0))) / 2.0

def estimate_delta(spot: float, strike: float, option_type: str, iv: float, dte: int = 1) -> float:
    if spot <= 0 or strike <= 0 or iv <= 0:
        return 0.5
    S = spot
    K = strike
    sigma = iv / 100.0
    r = 0.0
    T = dte / 365.0
    try:
        d1 = (math.log(S / K) + (r + sigma ** 2 / 2) * T) / (sigma * math.sqrt(T))
        if option_type == "CE":
            delta = norm_cdf(d1)
        else:
            delta = norm_cdf(d1) - 1.0
        return round(delta, 3)
    except (ValueError, ZeroDivisionError):
        return 0.5

# ============================================================================
# RATE LIMIT TRACKER
# ============================================================================
class RateLimitTracker:
    def __init__(self, max_calls_per_minute: int = 100):
        self.max_calls_per_minute = max_calls_per_minute
        self.api_calls = []
        self.warning_threshold = RATE_LIMIT_WARNING_THRESHOLD
        self.critical_threshold = RATE_LIMIT_CRITICAL_THRESHOLD
        self.blocked_calls = 0
        self.total_calls = 0
        self.last_reset_time = time.time()

    def _clean_old_calls(self):
        current_time = time.time()
        one_minute_ago = current_time - 60
        self.api_calls = [t for t in self.api_calls if t > one_minute_ago]
        if current_time - self.last_reset_time > 60:
            self.last_reset_time = current_time

    def record_call(self) -> bool:
        self._clean_old_calls()
        current_calls = len(self.api_calls)
        usage_ratio = current_calls / self.max_calls_per_minute if self.max_calls_per_minute > 0 else 0
        if usage_ratio >= self.critical_threshold:
            self.blocked_calls += 1
            print(f"🚫 RATE LIMIT CRITICAL: {current_calls}/{self.max_calls_per_minute} calls ({usage_ratio*100:.1f}%)")
            return False
        if usage_ratio >= self.warning_threshold:
            print(f"⚠️ RATE LIMIT WARNING: {current_calls}/{self.max_calls_per_minute} calls ({usage_ratio*100:.1f}%)")
        self.api_calls.append(time.time())
        self.total_calls += 1
        return True

    def get_status(self) -> Dict[str, Any]:
        self._clean_old_calls()
        current_calls = len(self.api_calls)
        usage_ratio = current_calls / self.max_calls_per_minute if self.max_calls_per_minute > 0 else 0
        return {
            "current_calls": current_calls,
            "max_calls": self.max_calls_per_minute,
            "usage_percent": round(usage_ratio * 100, 1),
            "status": "CRITICAL" if usage_ratio >= self.critical_threshold else
                     "WARNING" if usage_ratio >= self.warning_threshold else "NORMAL",
            "total_calls": self.total_calls,
            "blocked_calls": self.blocked_calls,
            "remaining_calls": max(0, self.max_calls_per_minute - current_calls)
        }

    def can_make_call(self) -> bool:
        self._clean_old_calls()
        current_calls = len(self.api_calls)
        return current_calls < (self.max_calls_per_minute * self.critical_threshold)

def get_rate_limit_tracker() -> RateLimitTracker:
    global _rate_limit_tracker
    if _rate_limit_tracker is None:
        _rate_limit_tracker = RateLimitTracker(max_calls_per_minute=MAX_API_CALLS_PER_MINUTE)
        print("✅ Global RateLimitTracker created")
    return _rate_limit_tracker

# ============================================================================
# SCAN LOOP CLASS – FULL CAPITAL PROTECTION + CLARITY PRINTS
# ============================================================================
class ScanLoop:
    def __init__(self, async_mode=False):
        self._async_mode = async_mode
        self.running = False
        
        print("\n" + "="*80)
        print("🚀 SCAN LOOP V9.1 – PRO PRINT LAYER + CAPITAL PROTECTION (ID: {})".format(id(self)))
        print("="*80)

        self._load_config()
        self._load_central_managers()
        self._load_class_references()
        
        self.rate_limiter = get_rate_limit_tracker()
        self.scan_interval = 20
        self.symbols = ["NIFTY", "BANKNIFTY"]
        self.symbol_index = 0
        self.scan_count = 0
        self.edge_threshold = getattr(self, 'INDEX_EDGE_THRESHOLD', 0.48)
        self.banknifty_threshold = getattr(self, 'BANKNIFTY_LIVE_THRESHOLD', 0.45)
        self.last_trade_time_per_symbol = {}
        self.COOLDOWN_SECONDS = getattr(self, 'COOLDOWN_MINUTES', 5) * 60
        self.MAX_CONCURRENT_TRADES = getattr(self, 'MAX_CONCURRENT_TRADES', 3)
        self.trade_history = []
        
        self._nse_fetcher = None
        self._context_builder = None
        self._money_brain = None
        self._entry_planner = None
        self._risk_sizing_engine = None
        self._trading_engine = None
        self._paper_broker = None
        self._portfolio_manager = None
        self._position_lifecycle_brain = None
        self._live_adapter = None
        self._scan_engine = None
        
        self.live_adapter_logged_in = False
        self.CENTRAL_MANAGERS_AVAILABLE = getattr(self, 'CENTRAL_MANAGERS_AVAILABLE', False)
        self.KOTAK_AVAILABLE = getattr(self, 'KOTAK_AVAILABLE', False)
        self.NSE_FETCHER_AVAILABLE = getattr(self, 'NSE_FETCHER_AVAILABLE', False)
        self.SCAN_ENGINE_AVAILABLE = getattr(self, 'SCAN_ENGINE_AVAILABLE', False)
        self.CONTEXT_BUILDER_AVAILABLE = getattr(self, 'CONTEXT_BUILDER_AVAILABLE', False)
        self.MONEY_BRAIN_AVAILABLE = getattr(self, 'MONEY_BRAIN_AVAILABLE', False)
        self.CENTRAL_BRAIN_AVAILABLE = False   # 🔥 HARDCODED FALSE – CentralBrain removed
        self.ENTRY_PLANNER_AVAILABLE = getattr(self, 'ENTRY_PLANNER_AVAILABLE', False)
        self.RISK_SIZING_AVAILABLE = getattr(self, 'RISK_SIZING_AVAILABLE', False)
        self.TRADING_ENGINE_AVAILABLE = getattr(self, 'TRADING_ENGINE_AVAILABLE', False)
        self.PAPER_BROKER_AVAILABLE = getattr(self, 'PAPER_BROKER_AVAILABLE', False)
        self.PORTFOLIO_AVAILABLE = getattr(self, 'PORTFOLIO_AVAILABLE', False)
        self.POSITION_BRAIN_AVAILABLE = getattr(self, 'POSITION_BRAIN_AVAILABLE', False)
        
        print("\n" + "="*80)
        print("📊 SCAN LOOP V9.1 CONFIGURATION:")
        print("="*80)
        print(f"   Scan interval: {self.scan_interval}s")
        print(f"   Symbols: {self.symbols}")
        print(f"   Edge threshold: {self.edge_threshold}")
        print(f"   Cooldown: {self.COOLDOWN_SECONDS//60} min")
        print(f"   Max concurrent trades: {self.MAX_CONCURRENT_TRADES}")
        print(f"   DEV_FALLBACK_MODE: {DEV_FALLBACK_MODE}")
        print(f"   CentralBrain: REMOVED (direct MoneyBrain authority)")
        print(f"   Capital Protection: Daily loss & open risk budget enforced")
        print("="*80 + "\n")
        print("⏳ All heavy modules will be lazy-loaded on first use.")
        print("✅ ScanLoop lightweight constructor complete.")

    # ---------- Lightweight config load ----------
    def _load_config(self):
        print("\n📋 Loading config...")
        try:
            from src.config.config import (
                MODE, PAPER_STARTING_CAPITAL, COOLDOWN_MINUTES, MAX_CONCURRENT_TRADES,
                INDEX_EDGE_THRESHOLD, BANKNIFTY_LIVE_THRESHOLD,
                COMMODITY_EDGE_THRESHOLD, OPTIONS_EDGE_THRESHOLD
            )
            self.MODE = MODE
            self.PAPER_STARTING_CAPITAL = PAPER_STARTING_CAPITAL
            self.COOLDOWN_MINUTES = COOLDOWN_MINUTES
            self.MAX_CONCURRENT_TRADES = MAX_CONCURRENT_TRADES
            self.INDEX_EDGE_THRESHOLD = INDEX_EDGE_THRESHOLD
            self.BANKNIFTY_LIVE_THRESHOLD = BANKNIFTY_LIVE_THRESHOLD
            self.COMMODITY_EDGE_THRESHOLD = COMMODITY_EDGE_THRESHOLD
            self.OPTIONS_EDGE_THRESHOLD = OPTIONS_EDGE_THRESHOLD
            print(f"   ✅ Config loaded - Mode: {MODE}")
        except ImportError as e:
            print(f"   ⚠️ Config import failed: {e}")
            self.MODE = "paper"
            self.PAPER_STARTING_CAPITAL = 500000
            self.COOLDOWN_MINUTES = 5
            self.MAX_CONCURRENT_TRADES = 3
            self.INDEX_EDGE_THRESHOLD = 0.48
            self.BANKNIFTY_LIVE_THRESHOLD = 0.45
            self.COMMODITY_EDGE_THRESHOLD = 0.30
            self.OPTIONS_EDGE_THRESHOLD = 0.35

    def _load_central_managers(self):
        print("\n📋 Loading Central Managers (lightweight)...")
        try:
            from src.ai.execution.market_session_manager import market_session
            from src.ai.execution.holiday_event_distortion import distortion_engine
            self.market_session = market_session
            self.distortion_engine = distortion_engine
            self.CENTRAL_MANAGERS_AVAILABLE = True
            print("   ✅ MarketSessionManager loaded")
            print("   ✅ HolidayEventDistortionEngine loaded")
        except ImportError as e:
            print(f"   ⚠️ Central managers not available: {e}")

    def _load_class_references(self):
        """Store class references, NOT instances. No heavy objects created."""
        print("\n📋 Storing class references (no instantiation)...")
        
        try:
            from src.ai.execution.kotak_neo_adapter import KotakNeoTerminal
            self.KotakNeoTerminal = KotakNeoTerminal
            self.KOTAK_AVAILABLE = True
            print("   ✅ KotakNeoTerminal class referenced")
        except ImportError as e:
            self.KOTAK_AVAILABLE = False
            print(f"   ⚠️ Kotak adapter not available: {e}")
        
        try:
            from src.data_sources.nse_fetcher import NSEFetcher
            self.NSEFetcher = NSEFetcher
            self.NSE_FETCHER_AVAILABLE = True
            print("   ✅ NSEFetcher class referenced")
        except ImportError as e:
            self.NSE_FETCHER_AVAILABLE = False
            print(f"   ⚠️ NSE Fetcher not available: {e}")
        
        try:
            from src.ai.intelligence.runtime.scan_engine import ScanEngine
            self.ScanEngine = ScanEngine
            self.SCAN_ENGINE_AVAILABLE = True
            print("   ✅ ScanEngine class referenced")
        except ImportError as e:
            self.SCAN_ENGINE_AVAILABLE = False
            print(f"   ⚠️ ScanEngine not available: {e}")
        
        try:
            from src.ai.intelligence.context.context_builder import ContextBuilder
            self.ContextBuilder = ContextBuilder
            self.CONTEXT_BUILDER_AVAILABLE = True
            print("   ✅ ContextBuilder class referenced")
        except ImportError as e:
            self.CONTEXT_BUILDER_AVAILABLE = False
            print(f"   ⚠️ ContextBuilder not available: {e}")
        
        try:
            from src.ai.intelligence.options.options_money_brain import options_money_brain
            self.options_money_brain = options_money_brain
            self.MONEY_BRAIN_AVAILABLE = True
            print("   ✅ OptionsMoneyBrain referenced")
        except ImportError as e:
            self.MONEY_BRAIN_AVAILABLE = False
            print(f"   ⚠️ MoneyBrain not available: {e}")
        
        try:
            from src.ai.intelligence.strategy_brain.entry_exit_planner import EntryExitPlanner
            self.EntryExitPlanner = EntryExitPlanner
            self.ENTRY_PLANNER_AVAILABLE = True
            print("   ✅ EntryExitPlanner referenced")
        except ImportError as e:
            self.ENTRY_PLANNER_AVAILABLE = False
            print(f"   ⚠️ EntryExitPlanner not available: {e}")
        
        try:
            from src.ai.intelligence.risk.risk_sizing_engine import RiskSizingEngine
            self.RiskSizingEngine = RiskSizingEngine
            self.RISK_SIZING_AVAILABLE = True
            print("   ✅ RiskSizingEngine referenced")
        except ImportError as e:
            self.RISK_SIZING_AVAILABLE = False
            print(f"   ⚠️ RiskSizingEngine not available: {e}")
        
        try:
            from src.ai.fusion_engine.trading_engine import TradingEngine
            self.TradingEngine = TradingEngine
            self.TRADING_ENGINE_AVAILABLE = True
            print("   ✅ TradingEngine referenced")
        except ImportError as e:
            self.TRADING_ENGINE_AVAILABLE = False
            print(f"   ⚠️ TradingEngine not available: {e}")
        
        try:
            from src.ai.execution.paper_broker import PaperBroker
            self.PaperBroker = PaperBroker
            self.PAPER_BROKER_AVAILABLE = True
            print("   ✅ PaperBroker referenced")
        except ImportError as e:
            self.PAPER_BROKER_AVAILABLE = False
            print(f"   ⚠️ PaperBroker not available: {e}")
        
        try:
            from src.ai.intelligence.risk.portfolio_manager import PortfolioManager
            self.PortfolioManager = PortfolioManager
            self.PORTFOLIO_AVAILABLE = True
            print("   ✅ PortfolioManager referenced")
        except ImportError as e:
            self.PORTFOLIO_AVAILABLE = False
            print(f"   ⚠️ PortfolioManager not available: {e}")
        
        try:
            from src.ai.intelligence.risk.position_lifecycle_brain import PositionLifecycleBrain
            self.PositionLifecycleBrain = PositionLifecycleBrain
            self.POSITION_BRAIN_AVAILABLE = True
            print("   ✅ PositionLifecycleBrain referenced")
        except ImportError as e:
            self.POSITION_BRAIN_AVAILABLE = False
            print(f"   ⚠️ PositionLifecycleBrain not available: {e}")

    # ========================================================================
    # LAZY GETTERS
    # ========================================================================
    def _get_nse_fetcher(self):
        if self._nse_fetcher is None and self.NSE_FETCHER_AVAILABLE:
            try:
                self._nse_fetcher = self.NSEFetcher()
                print("   ✅ NSE Fetcher lazy-initialized")
            except Exception as e:
                print(f"   ⚠️ NSE Fetcher init failed: {e}")
        return self._nse_fetcher

    def _get_context_builder(self):
        if self._context_builder is None and self.CONTEXT_BUILDER_AVAILABLE:
            try:
                self._context_builder = self.ContextBuilder()
                print("   ✅ Context Builder lazy-initialized")
            except Exception as e:
                print(f"   ⚠️ Context Builder init failed: {e}")
        return self._context_builder

    def _get_money_brain(self):
        if self._money_brain is None and self.MONEY_BRAIN_AVAILABLE:
            self._money_brain = self.options_money_brain
            print("   ✅ Money Brain lazy-initialized")
        return self._money_brain

    def _get_entry_planner(self):
        if self._entry_planner is None and self.ENTRY_PLANNER_AVAILABLE:
            try:
                self._entry_planner = self.EntryExitPlanner()
                print("   ✅ Entry Exit Planner lazy-initialized")
            except Exception as e:
                print(f"   ⚠️ Entry Exit Planner init failed: {e}")
        return self._entry_planner

    def _get_risk_sizing_engine(self):
        if self._risk_sizing_engine is None and self.RISK_SIZING_AVAILABLE:
            try:
                self._risk_sizing_engine = self.RiskSizingEngine()
                print("   ✅ Risk Sizing Engine lazy-initialized")
            except Exception as e:
                print(f"   ⚠️ Risk Sizing Engine init failed: {e}")
        return self._risk_sizing_engine

    def _get_trading_engine(self):
        if self._trading_engine is None and self.TRADING_ENGINE_AVAILABLE:
            try:
                self._trading_engine = self.TradingEngine(mode="INTELLIGENT")
                print("   ✅ Trading Engine lazy-initialized")
            except Exception as e:
                print(f"   ⚠️ Trading Engine init failed: {e}")
        return self._trading_engine

    def _get_paper_broker(self):
        if self._paper_broker is None and self.PAPER_BROKER_AVAILABLE:
            try:
                self._paper_broker = self.PaperBroker()
                print("   ✅ Paper Broker lazy-initialized")
            except Exception as e:
                print(f"   ⚠️ Paper Broker init failed: {e}")
        return self._paper_broker

    def _get_portfolio_manager(self):
        if self._portfolio_manager is None and self.PORTFOLIO_AVAILABLE:
            try:
                self._portfolio_manager = self.PortfolioManager()
                print("   ✅ Portfolio Manager lazy-initialized (capital from CapitalEngine)")
                # Wire position brain for trade journal
                brain = self._get_position_lifecycle_brain()
                if brain and hasattr(self._portfolio_manager, 'set_position_brain'):
                    self._portfolio_manager.set_position_brain(brain)
            except Exception as e:
                print(f"   ⚠️ Portfolio Manager init failed: {e}")
        return self._portfolio_manager

    def _get_position_lifecycle_brain(self):
        if self._position_lifecycle_brain is None and self.POSITION_BRAIN_AVAILABLE:
            try:
                self._position_lifecycle_brain = self.PositionLifecycleBrain()
                print("   ✅ Position Lifecycle Brain lazy-initialized")
            except Exception as e:
                print(f"   ⚠️ Position Lifecycle Brain init failed: {e}")
        return self._position_lifecycle_brain

    def _get_live_adapter(self):
        if self._live_adapter is None and self.KOTAK_AVAILABLE:
            try:
                self._live_adapter = self.KotakNeoTerminal()
                print("   ✅ Kotak Neo adapter lazy-initialized")
                if self.CENTRAL_MANAGERS_AVAILABLE and hasattr(self, 'market_session'):
                    self.market_session.set_adapter(self._live_adapter)
                    if self.market_session.require_login():
                        print("\n" + "="*60)
                        print("🔐 KOTAK NEO LOGIN REQUIRED")
                        print("="*60)
                        totp = input("🔑 Enter TOTP: ").strip()
                        if totp and self.market_session.login(totp):
                            self.live_adapter_logged_in = True
                            print("✅ Kotak Neo login successful")
                        else:
                            print("❌ Kotak Neo login failed")
                            self._live_adapter = None
                    else:
                        self.live_adapter_logged_in = self.market_session.is_logged_in()
                else:
                    totp = input("🔑 Enter TOTP: ").strip()
                    if totp:
                        self._live_adapter.login(totp)
                        self.live_adapter_logged_in = getattr(self._live_adapter, 'logged_in', False)
                        if self.live_adapter_logged_in:
                            print("✅ Kotak Neo login successful")
                        else:
                            self._live_adapter = None
            except Exception as e:
                print(f"   ⚠️ Kotak adapter init failed: {e}")
        return self._live_adapter

    def _get_scan_engine(self):
        if self._scan_engine is None and self.SCAN_ENGINE_AVAILABLE:
            try:
                self._scan_engine = self.ScanEngine(
                    context_builder=self._get_context_builder(),
                    money_brain=self._get_money_brain(),
                    central_brain=None,
                    entry_exit_planner=self._get_entry_planner(),
                    risk_sizing_engine=self._get_risk_sizing_engine(),
                    trading_engine=self._get_trading_engine(),
                    portfolio_manager=self._get_portfolio_manager(),
                    config={
                        "symbol": "NIFTY",
                        "regime": "TRENDING_BULL",
                        "live_data": True,
                        "timestamp": datetime.now().isoformat(),
                        "capital": self.PAPER_STARTING_CAPITAL
                    }
                )
                broker = self._get_paper_broker()
                if broker and hasattr(self._scan_engine, 'set_broker'):
                    self._scan_engine.set_broker(broker)
                print("   ✅ Scan Engine lazy-initialized (CentralBrain removed)")
            except Exception as e:
                print(f"   ⚠️ Scan Engine init failed: {e}")
        return self._scan_engine

    # ---------- Public API ----------
    def set_live_adapter(self, adapter):
        self._live_adapter = adapter
        if adapter is not None:
            self.live_adapter_logged_in = getattr(adapter, 'logged_in', False)
            print("   ✅ Live adapter set (logged_in: {})".format(self.live_adapter_logged_in))

    # ---------- Helpers ----------
    def _get_time_of_day(self) -> str:
        now = datetime.now()
        current_time = now.strftime("%H:%M")
        if "09:15" <= current_time <= "10:00":
            return "OPEN"
        elif "10:00" < current_time <= "11:30":
            return "MORNING"
        elif "11:30" < current_time <= "13:30":
            return "MID"
        elif "13:30" < current_time <= "14:45":
            return "AFTERNOON"
        elif "14:45" < current_time <= "15:30":
            return "CLOSE"
        else:
            return "OTHER"

    def _check_cooldown(self, symbol: str) -> Tuple[bool, int]:
        last_time = self.last_trade_time_per_symbol.get(symbol, 0)
        elapsed = time.time() - last_time
        if elapsed < self.COOLDOWN_SECONDS:
            remaining = int(self.COOLDOWN_SECONDS - elapsed)
            return True, remaining
        return False, 0

    def _get_next_symbol(self) -> Optional[str]:
        symbol = self.symbols[self.symbol_index % len(self.symbols)]
        self.symbol_index += 1
        return symbol

    def _fetch_live_data(self, symbol: str, adapter) -> Optional[Dict[str, Any]]:
        if not self.rate_limiter.record_call():
            print(f"   🚫 RATE LIMIT: Cannot fetch live data for {symbol}")
            return None
        if adapter is None:
            print(f"   ⚠️ No live adapter available")
            return None
        try:
            if hasattr(adapter, 'get_market_snapshot'):
                snapshot = adapter.get_market_snapshot(symbol)
                if not snapshot:
                    return None
                spot = snapshot.get('ltp', 0) or snapshot.get('spot', 0)
                if spot <= 0:
                    return None
                chain_data = []
                if hasattr(adapter, 'get_option_chain_sliding'):
                    try:
                        chain_result = adapter.get_option_chain_sliding(symbol)
                        if chain_result:
                            chain_data = chain_result.get('chain', [])
                    except Exception:
                        pass
                return {
                    'symbol': symbol,
                    'ltp': spot,
                    'spot': spot,
                    'open': snapshot.get('open', 0),
                    'high': snapshot.get('high', 0),
                    'low': snapshot.get('low', 0),
                    'close': snapshot.get('close', spot),
                    'change': snapshot.get('change', 0),
                    'change_pct': snapshot.get('change_pct', 0),
                    'volume': snapshot.get('volume', 1000000),
                    'chain': chain_data,
                    'timestamp': datetime.now().isoformat()
                }
            return None
        except Exception as e:
            print(f"⚠️ Live data error for {symbol}: {e}")
            return None

    def _fetch_news(self, symbol: str) -> Dict[str, Any]:
        fetcher = self._get_nse_fetcher()
        if fetcher is None:
            return {}
        try:
            if hasattr(fetcher, 'get_latest_news'):
                return fetcher.get_latest_news(symbol)
            return {}
        except Exception:
            return {}

    def _extract_atm_iv(self, chain: List[Dict], spot: float) -> float:
        if not chain:
            return 12.0
        try:
            step = 100 if "BANKNIFTY" in self.symbols else 50
            atm_strike = round(spot / step) * step
            ce_iv = pe_iv = 0.0
            for opt in chain:
                strike = opt.get("strike") or opt.get("strikePrice") or 0
                try:
                    strike = int(strike)
                except:
                    continue
                if strike == atm_strike:
                    otype = opt.get("type", "").upper()
                    if otype == "CE":
                        ce_iv = opt.get("iv", 0) or opt.get("implied_volatility", 0)
                    elif otype == "PE":
                        pe_iv = opt.get("iv", 0) or opt.get("implied_volatility", 0)
            if ce_iv > 0 and pe_iv > 0:
                return (ce_iv + pe_iv) / 2
            elif ce_iv > 0:
                return ce_iv
            elif pe_iv > 0:
                return pe_iv
        except:
            pass
        return 12.0

    # ---------- PRO AI Exit Engine with formatted prints ----------
    def _run_ai_exit_engine(self, chain: List[Dict]):
        pm = self._get_portfolio_manager()
        if pm is None:
            print("   ⚠️ Portfolio not available for AI exit")
            return
        
        active_positions = pm.get_active_positions()
        if not active_positions:
            print("   ℹ️ No active positions for AI exit check")
            return
        
        position_brain = self._get_position_lifecycle_brain()
        if position_brain is None:
            print("   ⚠️ PositionLifecycleBrain not available")
            return
        
        time_of_day = self._get_time_of_day()
        
        for pos in active_positions:
            try:
                entry_price = pos.get("entry_price", 1)
                current_price = pos.get("current_price", entry_price)
                if current_price == entry_price and chain:
                    pos_symbol = pos.get("symbol")
                    ltp = get_option_price(pos_symbol, chain)
                    if ltp > 0:
                        current_price = ltp
                        pos["current_price"] = ltp
                
                pnl_pct = ((current_price - entry_price) / entry_price) * 100 if entry_price > 0 else 0
                # Get absolute PnL using lot size and quantity
                qty = pos.get("quantity", 0)
                ls = pos.get("lot_size", 1)
                unrealized_pnl_abs = (current_price - entry_price) * qty * ls
                # For SELL positions, PnL sign is reversed
                if pos.get("transaction_type") == "SELL":
                    unrealized_pnl_abs = -unrealized_pnl_abs
                
                print(f"\n   📊 Evaluating {pos.get('symbol', 'UNKNOWN')}:")
                print(f"      Entry: ₹{entry_price:.2f} | Current: ₹{current_price:.2f} | PnL: {pnl_pct:+.2f}%")
                
                decision = position_brain.evaluate(
                    position=pos,
                    market_intent="HOLD",
                    intent_confidence=0.6,
                    days_to_expiry=pos.get("days_to_expiry", 2),
                    unrealized_pnl_pct=pnl_pct,
                    theta_state="NORMAL",
                    iv_state="NORMAL",
                    time_of_day=time_of_day,
                    unrealized_pnl_abs=unrealized_pnl_abs
                )
                
                action = str(decision.get("recommended_action", "HOLD")).strip().upper()
                reasons = decision.get("reasons", [])
                reason_str = reasons[0] if reasons else "No specific reason"
                
                # =============================================================
                # 🔥 PRO UPGRADE: POSITION REVIEW PRINT (every evaluation)
                # =============================================================
                # Get peak and drawdown from brain
                trade_id = pos.get("trade_id")
                peak = 0.0
                drawdown = 0.0
                if trade_id and position_brain:
                    metrics = position_brain.get_trade_metrics(trade_id)
                    if metrics:
                        peak = metrics.get("peak_pnl_pct", 0.0) * entry_price * qty * ls / 100.0
                        drawdown = abs(metrics.get("max_drawdown_pct", 0.0)) * entry_price * qty * ls / 100.0
                else:
                    # fallback using current pnl
                    peak = max(unrealized_pnl_abs, 0)
                    drawdown = abs(min(unrealized_pnl_abs, 0))
                
                print("="*50)
                print("🧠 POSITION REVIEW")
                print("="*50)
                print(f"Symbol: {pos.get('symbol', 'UNKNOWN')}")
                print(f"PnL: ₹{unrealized_pnl_abs:.2f}")
                print(f"Peak: ₹{peak:.2f}")
                print(f"Drawdown: ₹{drawdown:.2f}")
                print(f"AI Decision: {action}")
                print(f"Reason:")
                for r in reasons:
                    print(f"  {r}")
                print("="*50 + "\n")
                
                if action == "REDUCE":
                    print(f"      ⚡ AI REDUCE TRIGGERED!")
                    if hasattr(pm, 'auto_reduce_position'):
                        reduce_result = pm.auto_reduce_position(
                            symbol=pos.get("symbol"),
                            reason=f"AI_REDUCE"
                        )
                        if reduce_result:
                            print(f"      ✅ AUTO REDUCE EXECUTED")
                        else:
                            print(f"      ❌ AUTO REDUCE FAILED")
                    else:
                        close_result = pm.close_position(
                            pos.get("position_id"),
                            exit_price=current_price,
                            exit_reason=f"AI_REDUCE_FALLBACK"
                        )
                    continue
                
                elif action == "EXIT":
                    print(f"      🔥 AI EXIT TRIGGERED!")
                    # 🔥 PRO UPGRADE: Print AI EXIT format
                    entry_time = pos.get("entry_time", "N/A")
                    exit_time = datetime.now().strftime("%H:%M:%S")
                    hold_seconds = (datetime.now() - datetime.fromisoformat(entry_time)).total_seconds() if entry_time != "N/A" else 0
                    hold_str = self._format_duration(hold_seconds)
                    
                    # Close position
                    close_result = pm.close_position(
                        pos.get("position_id"),
                        exit_price=current_price,
                        exit_reason=f"AI_EXIT: {reason_str}"
                    )
                    if close_result and close_result.get("success"):
                        final_pnl = close_result.get('final_pnl', 0)
                        print(f"      ✅ AI EXIT EXECUTED: {pos.get('symbol')} | PnL: ₹{final_pnl:.2f}")
                        
                        print("="*50)
                        print("🚨 AI EXIT")
                        print("="*50)
                        print(f"Symbol: {pos.get('symbol', 'UNKNOWN')}")
                        print(f"Entry:\n{entry_time}")
                        print(f"Exit:\n{exit_time}")
                        print(f"Hold:\n{hold_str}")
                        print(f"Peak PnL:\n₹{peak:.2f}")
                        print(f"Final:\n₹{final_pnl:.2f}")
                        print(f"Reason:\n{reason_str}")
                        print("="*50)
                        
                        # Runtime bridge
                        if RUNTIME_BRIDGE_AVAILABLE and runtime_bridge:
                            try:
                                runtime_bridge.emit_position_closed(
                                    position=pos,
                                    final_pnl=final_pnl,
                                    exit_reason=f"AI_EXIT",
                                    exit_price=current_price
                                )
                                print(f"      📡 Runtime bridge: position closed emitted for {pos.get('symbol')}")
                            except Exception as e:
                                print(f"      ⚠️ Runtime bridge emit error: {e}")
                    else:
                        print(f"      ❌ AI EXIT FAILED: {pos.get('symbol')}")
                    continue
                
                elif action == "ROLL":
                    print(f"      🔁 ROLL signal for {pos.get('symbol')} (not yet implemented)")
                    continue
                else:
                    print(f"      ℹ️ AI says {action} - continuing monitoring")
                    
            except Exception as e:
                print(f"      ⚠️ AI exit evaluation error: {e}")
                import traceback
                traceback.print_exc()

    def _format_duration(self, seconds: float) -> str:
        if seconds < 0:
            seconds = 0
        m, s = divmod(int(seconds), 60)
        h, m = divmod(m, 60)
        if h > 0:
            return f"{h}h {m}m {s}s"
        else:
            return f"{m}m {s}s"

    # ---------- Price update engine ----------
    def _run_price_update_engine(self, chain: List[Dict]):
        pm = self._get_portfolio_manager()
        if pm is None:
            print("   ⚠️ Portfolio not available for price update")
            return
        
        active_positions = pm.get_active_positions()
        if not active_positions:
            print("   ℹ️ No active positions to update")
            return
        
        price_updates = {}
        for pos in active_positions:
            pos_symbol = pos.get("symbol")
            ltp = get_option_price(pos_symbol, chain)
            if ltp > 0:
                price_updates[pos_symbol] = ltp
                pos["current_price"] = ltp
                if RUNTIME_BRIDGE_AVAILABLE and runtime_bridge:
                    try:
                        runtime_bridge.emit_position_updated(pos)
                        print(f"   📡 Runtime bridge: position updated for {pos_symbol}")
                    except Exception as e:
                        print(f"   ⚠️ Runtime bridge emit error: {e}")
        
        if price_updates:
            pm.update_prices(price_updates)
            print(f"   📊 Price updated: {len(price_updates)} positions")
            
            closed_positions = [p for p in pm.positions.values() if p.get('status') == 'CLOSED']
            for pos in closed_positions:
                if pos.get('auto_closed'):
                    print(f"   🛑 AUTO EXIT (SL/Target): {pos['symbol']} | Reason: {pos.get('close_reason', 'SL/Target')} | PnL: ₹{pos.get('pnl', 0):.2f}")
                    if RUNTIME_BRIDGE_AVAILABLE and runtime_bridge:
                        try:
                            runtime_bridge.emit_position_closed(
                                position=pos,
                                final_pnl=pos.get('pnl', 0),
                                exit_reason=pos.get('close_reason', 'SL/Target'),
                                exit_price=pos.get('exit_price', pos.get('current_price', 0))
                            )
                            print(f"   📡 Runtime bridge: auto closed position {pos['symbol']}")
                        except Exception as e:
                            print(f"   ⚠️ Runtime bridge emit error: {e}")
        else:
            print(f"   ⚠️ No price updates for {len(active_positions)} active positions")

    # ---------- Main scan cycle (WITH CAPITAL PROTECTION GUARDS) ----------
    def run_scan_cycle(self):
        print("\n🔍 STEP TRACE STARTED")
        print("🔥 run_scan_cycle() STARTED")
        rate_status = self.rate_limiter.get_status()
        print(f"STEP 2: Rate status = {rate_status['current_calls']}/{rate_status['max_calls']}")
        
        try:
            symbol = self._get_next_symbol()
            if not symbol:
                print("❌ No symbol available")
                return
            print(f"STEP 5: Symbol = {symbol}")

            if hasattr(self, 'market_session') and self.market_session:
                try:
                    can_trade, reason = self.market_session.can_trade_symbol(symbol)
                    if not can_trade:
                        print(f"⏰ {symbol}: {reason}")
                        if "Login required" in str(reason) or "NOT LOGGED IN" in str(reason).upper():
                            print("🔐 Attempting Kotak login...")
                            adapter = self._get_live_adapter()
                            if adapter and self.live_adapter_logged_in:
                                print("✅ Login successful, continuing scan")
                                can_trade_retry, reason_retry = self.market_session.can_trade_symbol(symbol)
                                if not can_trade_retry:
                                    print(f"❌ Still cannot trade after login: {reason_retry}")
                                    return
                            else:
                                print("❌ Login failed or adapter not ready")
                                return
                        else:
                            return
                except Exception as e:
                    print(f"⚠️ Market check error: {e}")
                    return

            if not self.rate_limiter.can_make_call():
                print("⚠️ RATE LIMIT PROTECTION ACTIVE - cannot call")
                return

            adapter = self._get_live_adapter()
            if not adapter:
                print(f"⚠️ No live adapter for {symbol}")
                return
            print("➡️ STEP 1: Fetching market data")
            snapshot = self._fetch_live_data(symbol, adapter)
            if not snapshot:
                print(f"❌ No live data for {symbol}")
                return
            spot = snapshot.get('ltp', 0)
            if spot <= 0:
                print(f"❌ Invalid spot {spot}")
                return
            chain = snapshot.get('chain', [])
            print(f"STEP 8: Spot = {spot}, chain strikes = {len(chain)}")

            # STEP 1: Price Update Engine
            print("\n📊 STEP 1: PRICE UPDATE ENGINE...")
            self._run_price_update_engine(chain)

            # STEP 2: AI Exit Engine
            print("\n🤖 STEP 2: AI EXIT ENGINE...")
            self._run_ai_exit_engine(chain)

            # STEP 3: Cooldown & Concurrent checks + CAPITAL PROTECTION
            cooldown_active, cooldown_remaining = self._check_cooldown(symbol)
            if cooldown_active:
                print(f"⏳ Cooldown active for {symbol} ({cooldown_remaining}s remaining)")

            pm = self._get_portfolio_manager()
            if pm:
                active_count = len(pm.get_active_positions())
                if active_count >= self.MAX_CONCURRENT_TRADES:
                    print(f"🚫 Max concurrent trades reached ({active_count}/{self.MAX_CONCURRENT_TRADES})")
                    return
                for pos in pm.get_active_positions():
                    pos_symbol = pos.get("symbol", "")
                    pos_base = pos.get("base_symbol", "")
                    if pos_base == symbol or pos_symbol.startswith(symbol):
                        print(f"   ⚠️ Already have active position for {symbol}")
                        return

                # 🔥 CAPITAL PROTECTION: Daily loss & open risk budget check
                print("\n🛡️ STEP 2.5: CAPITAL PROTECTION CHECK...")
                approval = pm.can_open_new_position()
                if not approval["allowed"]:
                    reason = approval["reason"]
                    print(f"   🚫 CAPITAL PROTECTION: Trade blocked!")
                    if reason == "DAILY_LOSS_LIMIT":
                        print(f"      Reason: Daily loss limit reached")
                        print(f"      Daily PnL: ₹{approval.get('daily_pnl', 0):.2f}")
                        print(f"      Limit: -₹{approval.get('limit', 0):.2f}")
                        print(f"      Action: No new trades for the day")
                    elif reason == "OPEN_RISK_BUDGET_EXCEEDED":
                        print(f"      Reason: Open risk budget > 70%")
                        print(f"      Current risk: ₹{approval.get('current_risk', 0):.2f}")
                        print(f"      Threshold: ₹{approval.get('threshold', 0):.2f}")
                        print(f"      Action: Reduce existing risk before new trades")
                    elif reason == "PORTFOLIO_RISK_LIMIT_EXCEEDED":
                        print(f"      Reason: Portfolio risk limit exceeded")
                        print(f"      Risk percent: {approval.get('risk_percent', 0):.1f}%")
                    elif reason == "MAX_POSITIONS_REACHED":
                        print(f"      Reason: Max positions reached")
                    print("   " + "-"*45)
                    return
                else:
                    print(f"   ✅ Capital protection OK – new trades allowed")
                    print(f"      Daily PnL: ₹{pm.daily_pnl:.2f}")
                    print(f"      Open risk: ₹{pm.total_risk_exposure:.2f} / allowed ₹{pm.max_portfolio_risk * pm.portfolio_value:.2f}")

            print("➡️ STEP 3: Building Context")
            news = self._fetch_news(symbol)
            atm_iv = self._extract_atm_iv(chain, spot)
            momentum = snapshot.get("change_pct", 0) / 100.0
            step = 50 if symbol != "BANKNIFTY" else 100
            atm_strike = round(spot / step) * step
            delta_estimate = estimate_delta(spot, atm_strike, "CE", atm_iv, dte=1)

            context = {
                "symbol": symbol,
                "spot": spot,
                "ohlc": {
                    "open": snapshot.get("open", 0),
                    "high": snapshot.get("high", 0),
                    "low": snapshot.get("low", 0),
                    "close": spot,
                    "change": snapshot.get("change", 0),
                    "change_percent": snapshot.get("change_pct", 0)
                },
                "chain": chain,
                "snapshot": snapshot,
                "news": news,
                "context_meta": {"live": True, "source": "kotak"},
                "timestamp": datetime.now().isoformat(),
                "delta": delta_estimate,
                "iv": atm_iv,
                "momentum": momentum,
            }
            print("STEP 12: Context built")

            if not self.rate_limiter.can_make_call():
                print("⚠️ RATE LIMIT – cannot call scan engine")
                return

            print("➡️ STEP 4: AI Decision (MoneyBrain) - NO CentralBrain advisory")
            print("STEP 13: 🔥 BEFORE scan_engine.process()")
            engine = self._get_scan_engine()
            if not engine:
                print("❌ Scan engine not available")
                return
            print("➡️ STEP 2: Running ScanEngine")
            result = engine.process(context)
            print("STEP 14: 🔥 AFTER scan_engine.process()")

            if result and RUNTIME_BRIDGE_AVAILABLE and runtime_bridge:
                try:
                    runtime_bridge.emit_ai_analysis(
                        category="SCAN",
                        message=f"Scan completed for {symbol}",
                        metadata={
                            "symbol": symbol,
                            "status": result.get("status"),
                            "edge": result.get("edge", 0),
                            "recommendation": result.get("recommendation"),
                            "timestamp": datetime.now().isoformat()
                        }
                    )
                    print("   📡 Runtime bridge: AI analysis emitted")
                except Exception as e:
                    print(f"   ⚠️ Runtime bridge emit error: {e}")

            if not result:
                print("❌ No result from scan engine")
                return
            print(f"STEP 15: Result status = {result.get('status')}")

            if cooldown_active and result.get("status") in ["TRADE_EXECUTED", "TRADE_SIMULATED"]:
                print(f"🚫 Trade blocked due to cooldown")
                return

            print("➡️ STEP 5: Execution Phase")
            if result.get("status") in ["TRADE_EXECUTED", "TRADE_SIMULATED"]:
                print(f"✅ TRADE EXECUTED: {result.get('symbol')} @ {result.get('entry_price', 0)}")
                print("➡️ STEP 6: Memory Update")
                self.last_trade_time_per_symbol[symbol] = time.time()
                self.trade_history.append({
                    "timestamp": datetime.now().isoformat(),
                    "symbol": result.get('symbol'),
                    "entry_price": result.get('entry_price'),
                    "stop_loss": result.get('stop_loss'),
                    "target": result.get('target'),
                    "edge": result.get('edge'),
                    "status": "EXECUTED"
                })
            elif result.get("status") == "NO_TRADE":
                print(f"❌ No trade: {result.get('reason', 'Unknown')}")

        except Exception as e:
            print(f"❌ run_scan_cycle error: {e}")
            import traceback
            traceback.print_exc()
        print("🔥 run_scan_cycle() FINISHED")

    def scan(self) -> Optional[Dict]:
        self.run_scan_cycle()
        return None

    def run(self):
        return self.scan()

    def run_once(self):
        return self.scan()

    def single_scan(self):
        return self.scan()

    def start(self):
        print("🔥 START() ENTERED")
        self.running = True
        print("💓 HEARTBEAT ACTIVE")

        print("\n🔥 ScanLoop V9.1 heartbeat started - continuous scanning active")
        print(f"   Scan interval: {self.scan_interval} seconds")
        print("   Press Ctrl+C to stop\n")

        print("🔥 ENTERING MAIN LOOP")
        try:
            while self.running:
                print("💓 LOOP ALIVE")
                cycle_start = time.time()
                print("\n" + "="*80)
                print("🔥 NEW SCAN CYCLE STARTED")
                print("="*80)

                try:
                    print("📤 BEFORE run_scan_cycle()")
                    self.run_scan_cycle()
                    print("✅ AFTER run_scan_cycle()")
                except Exception as e:
                    print(f"❌ Runtime cycle failed: {e}")
                    import traceback
                    traceback.print_exc()

                cycle_time = round(time.time() - cycle_start, 2)
                print(f"✅ Scan cycle completed in {cycle_time}s")
                time.sleep(self.scan_interval)
        except KeyboardInterrupt:
            print("\n🛑 ScanLoop stopped by user")
            self.running = False
        except Exception as outer_e:
            print(f"❌ FATAL loop error: {outer_e}")
            import traceback
            traceback.print_exc()
            self.running = False

    def get_rate_limit_status(self) -> Dict[str, Any]:
        return self.rate_limiter.get_status()

    def get_portfolio_status(self) -> Dict:
        pm = self._get_portfolio_manager()
        if pm:
            return pm.get_status()
        return {"portfolio_available": False, "mode": self.MODE, "capital": self.PAPER_STARTING_CAPITAL}

    def get_active_positions(self) -> List[Dict]:
        pm = self._get_portfolio_manager()
        if pm:
            return pm.get_active_positions()
        return []

    def get_portfolio_pnl(self) -> float:
        pm = self._get_portfolio_manager()
        if pm:
            return pm.total_pnl
        return 0.0


# ======================================================================
# SINGLETON GETTER
# ======================================================================
def get_scan_loop() -> ScanLoop:
    global _scan_loop_instance
    if _scan_loop_instance is None:
        _scan_loop_instance = ScanLoop()
        print("✅ GLOBAL ScanLoop SINGLETON created")
    return _scan_loop_instance

def create_scan_loop():
    return get_scan_loop()