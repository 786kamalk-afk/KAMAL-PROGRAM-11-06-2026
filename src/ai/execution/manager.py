# src/ai/execution/manager.py - FINAL V3.0 LOCKED
# 🔥 ROLE: Trade execution orchestration
# 🔥 ALL execution now routed through ExecutionGovernanceHub
# 🔥 NO direct PaperBroker calls, NO position storage

import torch
import torch.nn as nn
import torch.optim as optim
import numpy as np
import pandas as pd
from datetime import datetime
import math
import random
import concurrent.futures
from typing import Dict, Any, Optional, List

# -*- coding: utf-8 -*-

# 🔥 NEW IMPORT – Single governance hub
from src.ai.execution.broker_execution_connector import ExecutionGovernanceHub
# 🔥 FIXED: TradeJournal → TradeJournalEngine
from src.ai.intelligence.money_memory.trade_journal_engine import TradeJournalEngine
from src.ai.intelligence.money_brain.master_money_orchestrator import MasterMoneyOrchestrator


class ExecutionManager:
    """
    EXECUTION MANAGER - FINAL V3.0
    🔥 Delegates ALL execution to ExecutionGovernanceHub
    🔥 NO direct PaperBroker calls
    🔥 NO position tracking (handled by PortfolioManager)
    """
    
    def __init__(self):
        self.factory = None  # DataFetcherFactory if needed
        
        # 🔥 SINGLE GOVERNANCE HUB – routes all executions
        self.governance_hub = ExecutionGovernanceHub()
        print("✅ ExecutionGovernanceHub initialized in ExecutionManager")
        
        # 🔥 JOURNAL CONNECTION (optional, for logging only)
        # 🔥 FIXED: Using TradeJournalEngine
        try:
            # Try to get from Master Orchestrator first (if it provides)
            self.journal = MasterMoneyOrchestrator.get_trade_journal() if hasattr(MasterMoneyOrchestrator, 'get_trade_journal') else None
            if not self.journal:
                self.journal = TradeJournalEngine()
                print("✅ TradeJournalEngine initialized directly")
            else:
                print("✅ TradeJournalEngine connected via Master Orchestrator")
        except Exception as e:
            try:
                self.journal = TradeJournalEngine()
                print(f"⚠️ Using direct TradeJournalEngine: {e}")
            except Exception as e2:
                self.journal = None
                print(f"❌ TradeJournalEngine not available: {e2}")
    
    def fetch_from_source(self, source: str, identifier: str = None) -> Dict:
        """Fetch data from specific source"""
        if self.factory:
            fetcher = self.factory.get_fetcher(source)
            if fetcher:
                return fetcher.fetch(identifier)
        return {}
    
    def fetch_from_all_sources(self, identifier: str = None) -> Dict[str, Dict]:
        """Fetch data from all sources concurrently"""
        if not self.factory:
            return {}
        
        results = {}
        fetchers = self.factory.get_all_fetchers()
        
        with concurrent.futures.ThreadPoolExecutor(max_workers=5) as executor:
            future_to_source = {
                executor.submit(fetcher.fetch, identifier): source_name
                for source_name, fetcher in fetchers.items()
            }
            
            for future in concurrent.futures.as_completed(future_to_source):
                source_name = future_to_source[future]
                try:
                    data = future.result(timeout=10)
                    results[source_name] = data
                except Exception as e:
                    results[source_name] = {'error': str(e)}
        
        return results
    
    # =============================================================
    # 🔥🔥🔥 MAIN EXECUTION FUNCTION – ROUTED TO GOVERNANCE HUB 🔥🔥🔥
    # =============================================================
    
    def execute_trade(self, plan: dict) -> dict:
        """
        EXECUTE TRADE – ROUTED VIA EXECUTION GOVERNANCE HUB
        🔥 No direct PaperBroker call – uses governance hub
        """
        print(f"\n{'='*60}")
        print(f"🚀 EXECUTION MANAGER – ROUTING TO GOVERNANCE HUB")
        print(f"{'='*60}")
        
        if not plan:
            print("❌ No trade plan provided")
            return {"status": "REJECTED", "reason": "No plan"}
        
        # Normalize plan fields (support multiple naming conventions)
        normalized_plan = {
            "symbol": plan.get("symbol") or plan.get("instrument"),
            "direction": plan.get("direction") or plan.get("option_type") or "CE",
            "quantity": plan.get("quantity") or plan.get("qty") or 1,
            "entry_price": plan.get("entry_price") or plan.get("entry") or plan.get("price") or 0,
            "stop_loss": plan.get("stop_loss") or plan.get("stop"),
            "target": plan.get("target") or plan.get("target_price"),
            "strategy": plan.get("strategy", "MONEY_BRAIN"),
            "edge": plan.get("edge", 0),
            "confidence": plan.get("confidence", 0),
            "order_type": plan.get("order_type", "MARKET"),
            "timestamp": datetime.now().isoformat()
        }
        
        # Ensure required fields exist
        if not normalized_plan["symbol"] or normalized_plan["entry_price"] <= 0:
            print("❌ Invalid plan: missing symbol or entry price")
            return {"status": "REJECTED", "reason": "Invalid plan: symbol or entry price missing"}
        
        print(f"   📊 PLAN DETAILS:")
        print(f"      Symbol: {normalized_plan['symbol']}")
        print(f"      Direction: {normalized_plan['direction']}")
        print(f"      Quantity: {normalized_plan['quantity']}")
        print(f"      Entry: {normalized_plan['entry_price']}")
        print(f"      Stop Loss: {normalized_plan.get('stop_loss')}")
        print(f"      Target: {normalized_plan.get('target')}")
        print(f"      Strategy: {normalized_plan['strategy']}")
        print(f"      Edge: {normalized_plan['edge']}")
        print(f"      Confidence: {normalized_plan['confidence']}")
        
        # =============================================================
        # 🔥🔥🔥 ROUTE TO GOVERNANCE HUB – NO DIRECT BROKER CALL 🔥🔥🔥
        # =============================================================
        print(f"\n   📤 ROUTING TO EXECUTION GOVERNANCE HUB...")
        result = self.governance_hub.route_execution(normalized_plan)
        
        # Log to journal if successful (using TradeJournalEngine.record_trade)
        if result.get("status") == "FILLED" and self.journal:
            try:
                trade_data = {
                    "timestamp": datetime.now().isoformat(),
                    "symbol": normalized_plan["symbol"],
                    "direction": normalized_plan["direction"],
                    "entry_price": normalized_plan["entry_price"],
                    "quantity": normalized_plan["quantity"],
                    "stop_loss": normalized_plan.get("stop_loss"),
                    "target": normalized_plan.get("target"),
                    "status": "EXECUTED",
                    "strategy": normalized_plan["strategy"],
                    "edge": normalized_plan["edge"],
                    "confidence": normalized_plan["confidence"],
                    "order_id": result.get("order_id")
                }
                # 🔥 FIXED: Use record_trade instead of log_trade
                if hasattr(self.journal, 'record_trade'):
                    self.journal.record_trade(trade_data)
                elif hasattr(self.journal, 'log_trade'):
                    self.journal.log_trade(trade_data)
                else:
                    # Fallback: if journal has write method
                    print(f"   ⚠️ No suitable journal method found")
                print(f"   📒 Trade logged to journal")
            except Exception as e:
                print(f"   ⚠️ Journal log failed: {e}")
        
        if result.get("status") == "FILLED":
            print(f"\n   ✅ TRADE EXECUTED SUCCESSFULLY")
            print(f"      Order ID: {result.get('order_id', 'N/A')}")
            print(f"      Price: {result.get('price', normalized_plan['entry_price'])}")
        else:
            print(f"\n   ❌ TRADE EXECUTION FAILED: {result.get('reason', 'Unknown')}")
        
        return result
    
    # =============================================================
    # 🔥 DEPRECATED / REMOVED METHODS – Now handled by PortfolioManager
    # =============================================================
    
    def close_position(self, symbol: str, price: float) -> dict:
        """🔥 DEPRECATED – Use PortfolioManager.close_position() instead."""
        print(f"⚠️ ExecutionManager.close_position() is deprecated. Use PortfolioManager.")
        return {"status": "DEPRECATED", "message": "Use PortfolioManager for position management"}
    
    def get_positions(self) -> list:
        """🔥 DEPRECATED – Use PortfolioManager.get_active_positions() instead."""
        print(f"⚠️ ExecutionManager.get_positions() is deprecated. Use PortfolioManager.")
        return []
    
    def update_positions(self, ltp_map: dict):
        """🔥 DEPRECATED – Use PortfolioManager.update_positions() instead."""
        print(f"⚠️ ExecutionManager.update_positions() is deprecated. Use PortfolioManager.")
    
    def get_snapshot(self) -> dict:
        """🔥 DEPRECATED – Use PortfolioManager.get_status() instead."""
        print(f"⚠️ ExecutionManager.get_snapshot() is deprecated. Use PortfolioManager.")
        return {"open_positions": 0, "closed_positions": 0, "total_pnl": 0}
    
    # =============================================================
    # LEGACY METHODS (kept for compatibility, no execution)
    # =============================================================
    
    def analyze(self, data):
        """Analyze market data and return AI-generated trading signal (non‑execution)"""
        closes = np.array(data.get("close", [0]))
        if len(closes) < 2:
            return {"signal": "HOLD", "confidence": 50}
        slope = np.polyfit(range(len(closes)), closes, 1)[0]
        signal = "BUY" if slope > 0 else "SELL" if slope < 0 else "HOLD"
        confidence = min(100, abs(slope) * 100)
        return {"signal": signal, "confidence": round(confidence, 2)}

    def predict(self, x):
        """Run prediction using LSTM model (placeholder)"""
        return {"prediction": 0}

    def calculate_risk(self, capital, exposure):
        """Adaptive risk calculation"""
        base_risk = 0.02 * capital
        return round(base_risk * (1 + np.tanh(exposure / 100)), 2)


# =============================================================
# GLOBAL INSTANCE
# =============================================================

execution_manager = ExecutionManager()