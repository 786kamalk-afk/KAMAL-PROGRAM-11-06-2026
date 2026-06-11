from __future__ import annotations
import os
import sys
import math
import random
import numpy as np
import torch
import pandas as pd
import traceback
from typing import Dict, List, Optional, Any, Tuple
import datetime
from datetime import datetime as dt

DEVICE = "cuda" if torch.cuda.is_available() and os.getenv("USE_GPU") == "1" else "cpu"

# ============================================================================
# INTELLIGENT IMPORT HANDLING WITH FALLBACKS (KEPT FOR COMPATIBILITY)
# ============================================================================

class FallbackModule:
    """Intelligent fallback for missing modules - preserves system flow"""
    def __init__(self, module_name):
        self.module_name = module_name
        print(f"⚠️  Using fallback for: {module_name}")
    
    def __getattr__(self, name):
        return lambda *args, **kwargs: {"status": "fallback", "module": self.module_name}

# Fusion Engine Core Imports (MATH ONLY – kept for potential reuse but NOT used for authority)
try:
    from src.ai.fusion_engine.confidence_calculator import ConfidenceCalculator
    print("✅ ConfidenceCalculator loaded")
except ImportError:
    print("⚠️  ConfidenceCalculator not found, using fallback")
    class ConfidenceCalculator:
        def calculate_coherence(self, signals):
            return 0.8 if signals else 0.5

try:
    from src.ai.fusion_engine.weight_optimizer import WeightOptimizer
    print("✅ WeightOptimizer loaded")
except ImportError:
    print("⚠️  WeightOptimizer not found, using fallback")
    class WeightOptimizer(FallbackModule):
        def optimize(self, signals):
            return [0.5 for _ in signals]

try:
    from src.ai.fusion_engine.voting_system import VotingSystem
    print("✅ VotingSystem loaded")
except ImportError:
    print("⚠️  VotingSystem not found, using fallback")
    class VotingSystem(FallbackModule):
        def vote(self, signals):
            return {"signal": "HOLD", "confidence": 0.5}

try:
    from src.ai.fusion_engine.risk_manager import RiskManager
    print("✅ RiskManager loaded")
except ImportError:
    print("⚠️  RiskManager not found, using fallback")
    class RiskManager(FallbackModule):
        def validate_trade(self, trade_payload):
            return {"approved": True, "risk_score": 0.3, "flags": []}

try:
    from src.ai.fusion_engine.fusion_context_manager import FusionContextManager
    print("✅ FusionContextManager loaded")
except ImportError:
    print("⚠️  FusionContextManager not found, using fallback")
    class FusionContextManager:
        def build(self, market_data):
            return {"market_data": market_data, "timestamp": dt.now().isoformat()}

try:
    from src.ai.fusion_engine.fusion_logger import FusionLogger
    print("✅ FusionLogger loaded")
except ImportError:
    print("⚠️  FusionLogger not found, using fallback")
    class FusionLogger:
        def log(self, module, message):
            print(f"[FUSION-LOG] {module}: {message}")

# ============================================================================
# 🔥 NEW: PURE EXECUTION QUALITY VALIDATOR (NO DECISION POWER)
# ============================================================================

class FusionExecutionValidator:
    """
    🔥 Pure execution quality validation:
    - Liquidity check
    - Spread validation
    - Slippage estimation
    - NO decision power, NO final authority
    """

    def __init__(self):
        print("✅ FusionExecutionValidator loaded – execution quality only")

    def validate(self, trade_plan: Dict[str, Any], market_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Return validation result with checks.
        Does NOT approve/block trades – only provides metrics.
        """
        result = {
            "valid": True,
            "liquidity_ok": True,
            "spread_ok": True,
            "estimated_slippage": 0.0,
            "warnings": []
        }

        try:
            # 1. Liquidity check
            volume = market_data.get("volume", [])
            if isinstance(volume, list) and len(volume) > 0:
                avg_volume = np.mean(volume[-20:]) if len(volume) >= 20 else np.mean(volume)
                if avg_volume < 1000:  # threshold (adjustable)
                    result["liquidity_ok"] = False
                    result["warnings"].append("Low liquidity")
            else:
                result["warnings"].append("Volume data missing – assuming adequate")

            # 2. Spread check
            bid = market_data.get("bid", 0)
            ask = market_data.get("ask", 0)
            if bid > 0 and ask > 0:
                spread_pct = (ask - bid) / bid * 100
                if spread_pct > 0.5:  # >0.5% spread
                    result["spread_ok"] = False
                    result["warnings"].append(f"Wide spread: {spread_pct:.2f}%")
                result["estimated_slippage"] = (ask - bid) * 0.5  # half spread
            else:
                result["warnings"].append("Bid/ask missing – using default slippage 0.1%")
                result["estimated_slippage"] = trade_plan.get("entry_price", 0) * 0.001

            result["valid"] = result["liquidity_ok"] and result["spread_ok"]

        except Exception as e:
            result["valid"] = False
            result["warnings"].append(f"Validation error: {str(e)}")

        return result


# ============================================================================
# 🔥 UPDATED TRADING ENGINE – FUSION ONLY, NO EXECUTION
# ============================================================================

class TradingEngine:
    """
    INTELLIGENCE‑CENTRIC TRADING ENGINE – FUSION ONLY VALIDATES
    🔥 NO decision authority – uses external MasterAI & MultiCouncil.
    🔥 Does NOT execute trades, does NOT call broker.
    🔥 Does NOT store positions or trade history (delegated to PortfolioManager).
    """

    def __init__(self, mode: str = "INTELLIGENT", **kwargs):
        self.mode = mode
        self.validator = FusionExecutionValidator()
        self.version = "TRADING_ENGINE_V6.1_FUSION_ONLY"

        # Keep loggers for compatibility (but no execution logic)
        self.logger = FusionLogger()
        self.context_manager = FusionContextManager()

        print(f"🧠 TradingEngine v{self.version} – Fusion validates execution quality only")
        print(f"   🔥 Final authority removed – now only liquidity/spread/slippage")
        self.logger.log("EngineInit", f"Initialized in {mode} mode – NO execution authority")

    # ------------------------------------------------------------------------
    # 🔥 NEW MAIN METHOD: receives trade_plan from governance layers
    # ------------------------------------------------------------------------

    def validate_execution_quality(self, trade_plan: Dict[str, Any], market_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Public method to validate execution quality.
        Called by MasterAI / MultiCouncil before governance approval.
        """
        validation = self.validator.validate(trade_plan, market_data)
        return {
            "status": "VALIDATED" if validation["valid"] else "WARNING",
            "fusion_checks": validation,
            "recommended_action": "PROCEED" if validation["valid"] else "CAUTION",
            "note": "Final approval must come from MasterAI + MultiCouncil + GovernanceHub",
            "timestamp": dt.now().isoformat()
        }

    # ------------------------------------------------------------------------
    # 🔥 LEGACY run() – kept for backward compatibility but does NOT execute
    # ------------------------------------------------------------------------

    def run(self, market_data: Dict[str, Any], trade_plan: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Legacy method for compatibility.
        Now only validates execution quality, does NOT execute trades.
        """
        if trade_plan is None:
            trade_plan = {
                "symbol": market_data.get("symbol", "UNKNOWN"),
                "entry_price": market_data.get("ltp", 0),
                "quantity": 1,
                "direction": "CE"
            }
        return self.validate_execution_quality(trade_plan, market_data)

    # ------------------------------------------------------------------------
    # 🔥 REMOVED METHODS (no longer allowed)
    # ------------------------------------------------------------------------
    # _execute_trade() – removed (execution delegated to ExecutionGovernanceHub)
    # _validate_with_fusion() – replaced by validate_execution_quality
    # active_positions, trade_history – removed (use PortfolioManager)
    # intelligence (TradeIntelligenceOrchestrator) – removed (authority moved to MasterAI)

    # ------------------------------------------------------------------------
    # 🔥 KEPT FOR COMPATIBILITY (non‑execution)
    # ------------------------------------------------------------------------

    def get_status(self) -> Dict[str, Any]:
        """Get current engine status (no positions anymore)."""
        return {
            "version": self.version,
            "mode": self.mode,
            "note": "No active positions stored here – use PortfolioManager",
            "timestamp": dt.now().isoformat()
        }

    def clear_positions(self):
        """No‑op – positions are managed by PortfolioManager."""
        self.logger.log("EngineReset", "clear_positions called – no effect (use PortfolioManager)")


# ============================================================================
# ENHANCED TRADING ENGINE (BACKWARD COMPATIBLE – STILL NO EXECUTION)
# ============================================================================

class EnhancedTradingEngine(TradingEngine):
    """
    Enhanced version with additional features.
    🔥 Still NO execution – only quality validation.
    """

    def __init__(self, mode: str = "INTELLIGENT", **kwargs):
        super().__init__(mode=mode, **kwargs)
        self.performance_tracker = {}
        self.risk_budget = kwargs.get("risk_budget", 100000)
        self.max_positions = kwargs.get("max_positions", 10)
        print(f"🚀 EnhancedTradingEngine (compatibility) | Risk Budget: ₹{self.risk_budget:,.2f}")

    def run_with_analysis(self, market_data: Dict[str, Any], trade_plan: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Run validation with detailed analysis.
        """
        result = self.validate_execution_quality(trade_plan or {}, market_data)
        result["analysis"] = {
            "risk_budget": self.risk_budget,
            "max_positions": self.max_positions,
            "note": "Fusion only – no execution, no position storage"
        }
        return result

    def summarize_performance(self) -> Dict[str, Any]:
        """
        Performance summary – now just a stub (real data in PortfolioManager).
        """
        return {
            "status": "NO_TRADES_IN_FUSION",
            "message": "Performance tracking moved to PortfolioManager",
            "timestamp": dt.now().isoformat()
        }


# ============================================================================
# EXECUTION PAYLOAD VALIDATOR (kept for structure validation)
# ============================================================================

class ExecutionPayloadValidator:
    """
    Ensures trade plan follows standard structure.
    Does NOT approve trades – only format validation.
    """
    REQUIRED_FIELDS = ["symbol", "entry_price", "quantity", "direction"]
    OPTIONAL_FIELDS = ["stop_loss", "target", "strategy", "edge", "confidence"]

    @staticmethod
    def validate(payload: Dict[str, Any]) -> Tuple[bool, List[str]]:
        errors = []
        for field in ExecutionPayloadValidator.REQUIRED_FIELDS:
            if field not in payload:
                errors.append(f"Missing required field: {field}")
        return len(errors) == 0, errors

    @staticmethod
    def format_payload(payload: Dict[str, Any]) -> Dict[str, Any]:
        formatted = payload.copy()
        if "timestamp" not in formatted:
            formatted["timestamp"] = dt.now().isoformat()
        if "strategy" not in formatted:
            formatted["strategy"] = "MONEY_BRAIN"
        return formatted


# ============================================================================
# MAIN EXECUTION (DEMO – NO REAL TRADES)
# ============================================================================

if __name__ == "__main__":
    try:
        print("\n" + "="*80)
        print("🧠 SHARPE DEEPSEEK QUANTUM AI - FUSION ONLY ENGINE")
        print("="*80)
        print("Architecture: Fusion validates execution quality only")
        print("Final trade authority: MasterAI → MultiCouncil → GovernanceHub")
        print("="*80)
        
        # Create engine
        engine = EnhancedTradingEngine(
            mode="INTELLIGENT",
            risk_budget=100000,
            max_positions=5
        )
        
        # Mock market data
        mock_market_data = {
            "symbol": "NIFTY",
            "bid": 18000,
            "ask": 18005,
            "volume": [5000000] * 50,
            "closes": np.random.uniform(18000, 18500, 100).tolist(),
            "timestamp": dt.now().isoformat()
        }
        
        # Mock trade plan (from MoneyBrain / MasterAI)
        mock_trade_plan = {
            "symbol": "NIFTY24500CE",
            "entry_price": 125.50,
            "quantity": 25,
            "direction": "CE",
            "stop_loss": 115.00,
            "target": 145.00,
            "strategy": "MONEY_BRAIN"
        }
        
        # Run validation
        result = engine.run_with_analysis(mock_market_data, mock_trade_plan)
        
        print(f"\n📊 FUSION VALIDATION RESULT:")
        print(f"   Status: {result.get('status')}")
        print(f"   Liquidity OK: {result.get('fusion_checks', {}).get('liquidity_ok')}")
        print(f"   Spread OK: {result.get('fusion_checks', {}).get('spread_ok')}")
        print(f"   Estimated Slippage: ₹{result.get('fusion_checks', {}).get('estimated_slippage', 0):.2f}")
        print(f"   Warnings: {result.get('fusion_checks', {}).get('warnings', [])}")
        
        print("\n" + "="*80)
        print("✅ FUSION VALIDATION COMPLETED – NO TRADE EXECUTED")
        print("="*80)
        
    except Exception as e:
        print(f"\n❌ CRITICAL ERROR: {e}")
        traceback.print_exc()