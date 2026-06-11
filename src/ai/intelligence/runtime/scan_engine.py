# src/ai/intelligence/runtime/scan_engine.py - INSTITUTIONAL FINAL V6.15 (CONDITIONAL LOGGING)
# 🔥 PURE ORCHESTRATOR - PortfolioManager = MAIN ENGINE (SINGLETON)
# 🔥 V6.14: Added MoneyBrain decision dump, Final Trade Gate, structured rejection reasons
# 🔥 V6.15: Conditional logging – only print detailed MoneyBrain when confidence ≥0.75 or decision is TRADE

from datetime import datetime
from typing import Dict, Any, Optional
import logging

logger = logging.getLogger(__name__)

# 🔥 LIGHTWEIGHT IMPORTS ONLY (no heavy singleton systems)
from src.ai.intelligence.risk.portfolio_manager import get_portfolio_manager
from src.ai.intelligence.risk.execution_safety_gate import ExecutionSafetyGate

# =========================================================
# 🔥 GLOBAL DEBUG FLAG – SET TO True ONLY FOR DEVELOPMENT
# =========================================================
AI_DECISION_DEBUG = False   # If True, prints all MoneyBrain decisions. If False, prints only TRADE or high confidence.

# =========================================================
# Helper: should_print_ai_decision
# =========================================================
def should_print_ai_decision(decision: str, confidence: float) -> bool:
    """Return True if we should print the full MoneyBrain decision."""
    if AI_DECISION_DEBUG:
        return True
    if decision not in ["NO_TRADE", None]:
        return True
    if confidence >= 0.75:
        return True
    return False


# =========================================================
# resolve_decision - TRUST MONEY BRAIN
# =========================================================
def resolve_decision(ai_decision: str, money_decision: str) -> str:
    """MoneyBrain has ABSOLUTE FINAL AUTHORITY on trade decisions."""
    if money_decision == "TRADE":
        return "TRADE"
    return "NO_TRADE"


class ScanEngine:
    """
    SCAN ENGINE - FINAL AUTHORITY V6.15 LOCKED (PURE ORCHESTRATOR)
    
    🔥 ONLY HARD BLOCK: context.ai_ready
    🔥 MoneyBrain = FINAL AUTHORITY for trade decisions
    🔥 CentralBrain = Advisory only
    🔥 PortfolioManager = SINGLETON MAIN ENGINE for trade tracking
    🔥 GOVERNANCE PIPELINE: Optional (graceful fallback)
    🔥 NO DIRECT BROKER EXECUTION - always via BrokerExecutionConnector
    🔥 ULTRA-LIGHT CONSTRUCTOR – only stores references, NO heavy deps
    🔥 Runtime heavy deps loaded lazily in initialize_runtime()
    🔥 NEW: Portfolio pre-check (validate_trade) before broker execution
    🔥 V6.15: Conditional logging – only print detailed MoneyBrain when confidence ≥0.75 or TRADE
    """

    # ==================================================================
    # ULTRA-LIGHTWEIGHT CONSTRUCTOR (NO HEAVY DEPS, ONLY ONE PRINT)
    # ==================================================================
    def __init__(self, 
                 context_builder=None, 
                 money_brain=None, 
                 central_brain=None, 
                 entry_exit_planner=None,
                 risk_sizing_engine=None,
                 trading_engine=None,
                 portfolio_manager=None,
                 config: Dict[str, Any] = None):
        
        # Only store references – NO heavy instantiations, NO prints of objects
        self.config = config or {}
        self.context_builder = context_builder
        self.money_brain = money_brain
        self.central_brain = central_brain
        self.entry_planner = entry_exit_planner
        self.risk_sizing_engine = risk_sizing_engine
        self.trading_engine = trading_engine
        
        # Portfolio manager – singleton get (lightweight)
        self.portfolio = portfolio_manager if portfolio_manager else get_portfolio_manager()
        
        # Money memory (lazy)
        self._self_improvement_ai = None
        
        # Safety gate – lightweight instantiation (no heavy deps)
        self.safety_gate = ExecutionSafetyGate(portfolio_manager=self.portfolio)
        
        # 🔥 RUNTIME HEAVY COMPONENTS – initialized on first use
        self.execution_connector = None
        self.lifecycle = None
        self.runtime_initialized = False
        
        # One single confirmation line (no giant banners)
        print("✅ ScanEngine lightweight init complete")

    # ==================================================================
    # LAZY RUNTIME INITIALIZATION – loads broker, lifecycle, etc.
    # ==================================================================
    def initialize_runtime(self):
        """🔥 Load broker, lifecycle, and other heavy components once on first use."""
        if self.runtime_initialized:
            return
        
        try:
            print("🔥 Initializing runtime dependencies...")
            
            # Load BrokerExecutionConnector
            print("🔥 Creating BrokerExecutionConnector...")
            from src.ai.execution.broker_execution_connector import BrokerExecutionConnector
            self.execution_connector = BrokerExecutionConnector()
            print("✅ BrokerExecutionConnector ready")
            
            # Load PositionLifecycleBrain
            print("🔥 Creating PositionLifecycleBrain...")
            from src.ai.intelligence.risk.position_lifecycle_brain import get_position_lifecycle_brain
            self.lifecycle = get_position_lifecycle_brain(broker_connector=self.execution_connector)
            print("✅ PositionLifecycleBrain ready")
            
            self.runtime_initialized = True
            print("🔥 Runtime initialization complete – ready for trade execution.\n")
            
        except Exception as e:
            print(f"❌ Runtime initialization failed: {e}")
            import traceback
            traceback.print_exc()
            # Do NOT set self.runtime_initialized = True here

    # ==================================================================
    # run() – MAIN ENTRY POINT (called by ScanLoop)
    # ==================================================================
    def run(self, symbol: str, context: Dict = None):
        """
        Main entry point for ScanLoop.
        Ensures runtime heavy components are loaded before processing.
        """
        # 🔥 LAZY LOAD – initialize heavy deps only when first run() is called
        if not self.runtime_initialized:
            self.initialize_runtime()
        
        try:
            if context is None:
                context = {"symbol": symbol}
            return self.process(context)
        except Exception as e:
            print(f"❌ ScanEngine run failed: {e}")
            import traceback
            traceback.print_exc()
            return None

    # ------------------------------------------------------------------
    # Core processing logic (unchanged from previous version)
    # ------------------------------------------------------------------
    def _get_extra_fields(self, decision: Dict = None, context: Dict = None) -> Dict:
        fields = {"delta": 0.5, "iv": 12.0, "momentum": 0.0}
        if decision:
            fields["delta"] = decision.get("delta", fields["delta"])
            fields["iv"] = decision.get("iv", fields["iv"])
            fields["momentum"] = decision.get("momentum", fields["momentum"])
        if context:
            if fields["delta"] == 0.5:
                fields["delta"] = context.get("delta", 0.5)
            if fields["iv"] == 12.0:
                fields["iv"] = context.get("iv", context.get("atm_iv", 12.0))
            if fields["momentum"] == 0.0:
                fields["momentum"] = context.get("momentum", 0.0)
        return fields

    def _no_trade_response(self, reason: str, symbol: str, spot: float,
                           details: Dict = None, extra: Dict = None) -> Dict:
        resp = {
            "status": "NO_TRADE",
            "reason": reason,
            "symbol": symbol,
            "spot": spot,
            "details": details or {},
            "timestamp": datetime.now().isoformat()
        }
        if extra:
            resp.update(extra)
        
        # 🔥 STRUCTURED REJECTION PRINT
        print("\n" + "❌" * 40)
        print("❌ TRADE REJECTED")
        print("❌" * 40)
        print(f"   Symbol: {symbol}")
        print(f"   Spot: ₹{spot:,.2f}")
        print(f"   Reason: {reason}")
        if details:
            for k, v in details.items():
                print(f"   {k}: {v}")
        print("❌" * 40 + "\n")
        
        try:
            from src.ai.app.core.runtime_bridge import runtime_bridge
            runtime_bridge.emit_ai_analysis(
                source="SCAN_ENGINE",
                category="NO_TRADE",
                message=reason
            )
        except Exception:
            pass
        
        return resp

    def process(self, raw_context: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        try:
            print(f"\n{'='*80}")
            print(f"🔥 SCAN ENGINE - FINAL AUTHORITY V6.15")
            print(f"{'='*80}")
            print(f"   Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
            
            extra_default = self._get_extra_fields(context=raw_context)
            
            # Input validation
            if not raw_context:
                print("❌ No input received")
                return None
            
            symbol = raw_context.get("symbol", "UNKNOWN")
            spot = raw_context.get("spot", 0)
            print(f"\n📦 INPUT: {symbol} @ ₹{spot:,.2f}")
            
            if spot <= 0:
                return self._no_trade_response("INVALID_SPOT", symbol, spot, extra=extra_default)
            
            # Build context
            print(f"\n📦 STEP 1: Building context with ContextBuilder...")
            if not self.context_builder:
                return self._no_trade_response("NO_CONTEXT_BUILDER", symbol, spot, extra=extra_default)
            
            try:
                if hasattr(self.context_builder, 'build_full_context'):
                    context = self.context_builder.build_full_context(
                        raw_data=raw_context,
                        news_data=raw_context.get("news", {})
                    )
                elif hasattr(self.context_builder, 'build_context'):
                    context = self.context_builder.build_context(raw_context)
                else:
                    context = raw_context.copy()
                print(f"   ✅ CONTEXT BUILT")
                print(f"   Data Completeness: {context.get('data_completeness', 0)}%")
                print(f"   AI Ready: {'✅' if context.get('ai_ready', False) else '❌'}")
            except Exception as e:
                print(f"   ❌ ContextBuilder error: {e}")
                return self._no_trade_response(f"CONTEXT_BUILDER_ERROR", symbol, spot, extra=extra_default)
            
            # Hard block: AI_READY
            print(f"\n{'='*50}")
            print(f"🚨 FINAL AUTHORITY - HARD BLOCK CHECK")
            print(f"{'='*50}")
            print(f"🔥 context.ai_ready = {context.get('ai_ready', 'MISSING')}")
            
            if not context.get("ai_ready", True):
                reason = "AI_NOT_READY - FINAL AUTHORITY BLOCK"
                print(f"   🚫 BLOCKED: {reason}")
                extra = self._get_extra_fields(context=context)
                return self._no_trade_response(reason, symbol, spot, extra=extra)
            
            print(f"   ✅ AI_READY: True - PASSED HARD BLOCK")
            print(f"{'='*50}\n")
            
            # Money Brain decision
            print(f"💰 STEP 2: Money Brain decision (FINAL AUTHORITY on edge)...")
            if not self.money_brain:
                return self._no_trade_response("NO_MONEY_BRAIN", symbol, spot, extra=self._get_extra_fields(context=context))
            
            try:
                if hasattr(self.money_brain, 'process'):
                    money_decision = self.money_brain.process(context)
                elif hasattr(self.money_brain, 'analyze'):
                    money_decision = self.money_brain.analyze(symbol=symbol, spot=spot, context=context)
                else:
                    money_decision = {"decision": "NO_TRADE", "reason": "No analyze/process method"}
                
                # =========================================================
                # 🔥 CONDITIONAL MONEY BRAIN DECISION DUMP
                # =========================================================
                decision = money_decision.get("decision")
                confidence = money_decision.get("confidence", money_decision.get("edge_strength", money_decision.get("edge", 0)))
                if should_print_ai_decision(decision, confidence):
                    print("\n" + "="*80)
                    print("💰 MONEY BRAIN DECISION")
                    print("="*80)
                    print(f"Decision   : {decision}")
                    print(f"Direction  : {money_decision.get('direction')}")
                    print(f"Confidence : {confidence:.3f}")
                    print(f"Edge       : {money_decision.get('edge_strength', money_decision.get('edge', 0)):.3f}")
                    reasons = money_decision.get("reasons", [])
                    if reasons:
                        print("\nReasons:")
                        for r in reasons[:15]:  # limit to 15
                            print(f"   + {r}")
                    print("="*80 + "\n")
                
                # Optional scan event
                try:
                    from src.ai.app.core.runtime_bridge import runtime_bridge
                    signal_strength = money_decision.get('edge_strength', money_decision.get('edge', 0))
                    if signal_strength > 0.8:
                        runtime_bridge.emit_scan_event(
                            f"Strong momentum detected in {symbol} (edge: {signal_strength:.2%})"
                        )
                        print(f"   📡 SCAN EVENT EMITTED: Strong signal ({signal_strength:.2%})")
                except Exception as e:
                    logger.warning(f"Failed to emit scan event: {e}")
                    
            except Exception as e:
                print(f"   ❌ MoneyBrain error: {e}")
                return self._no_trade_response(f"MONEY_BRAIN_ERROR", symbol, spot, extra=extra_default)
            
            # Central Brain advisory
            print(f"\n🧠 STEP 3: Central Brain ADVISORY (NOT final authority)...")
            ai_decision = money_decision.get("decision", "NO_TRADE")
            
            if self.central_brain:
                try:
                    if hasattr(self.central_brain, 'validate_decision'):
                        validation_result = self.central_brain.validate_decision(money_decision, context)
                        ai_decision = validation_result.get("decision", money_decision.get("decision", "NO_TRADE"))
                        print(f"   CentralBrain.validate_decision() → advisory: {ai_decision}")
                        print(f"   ✅ CentralBrain advisory note: {validation_result.get('reason', 'No override')}")
                    elif hasattr(self.central_brain, 'refine'):
                        refined = self.central_brain.refine(money_decision, context)
                        ai_decision = refined.get("decision", money_decision.get("decision", "NO_TRADE"))
                        print(f"   ✅ CentralBrain.refine() → advisory: {ai_decision}")
                    else:
                        ai_decision = money_decision.get("decision", "NO_TRADE")
                except Exception as e:
                    print(f"   ⚠️ CentralBrain error (advisory only): {e}")
                    ai_decision = money_decision.get("decision", "NO_TRADE")
                print(f"   🔥 CentralBrain is ADVISORY ONLY - Cannot block trade")
            else:
                print(f"   ⚠️ CentralBrain not available - using MoneyBrain decision only")
                ai_decision = money_decision.get("decision", "NO_TRADE")
            
            # Final decision alignment
            final_decision_status = resolve_decision(
                ai_decision,
                money_decision.get("decision", "NO_TRADE")
            )
            
            print(f"\n{'─'*50}")
            print(f"🔀 FINAL DECISION ALIGNMENT (V5.0 - Trust MoneyBrain):")
            print(f"{'─'*50}")
            print(f"   🤖 AI (CentralBrain - Advisory): {ai_decision}")
            print(f"   💰 MoneyBrain (FINAL AUTHORITY): {money_decision.get('decision', 'NO_TRADE')}")
            print(f"   🎯 FINAL: {final_decision_status}")
            print(f"{'─'*50}")
            
            if final_decision_status != "TRADE":
                reason = "MONEY_BRAIN_BLOCKED"
                if money_decision.get("decision") != "TRADE":
                    reason = f"MONEY_BRAIN_BLOCKED: {money_decision.get('reason', 'UNKNOWN')}"
                extra = self._get_extra_fields(decision=money_decision, context=context)
                return self._no_trade_response(reason, symbol, spot, extra=extra)
            
            # Entry planning
            print(f"\n📋 STEP 5: Entry planning...")
            if not self.entry_planner:
                extra = self._get_extra_fields(decision=money_decision, context=context)
                return self._no_trade_response("NO_ENTRY_PLANNER", symbol, spot, extra=extra)
            
            try:
                if hasattr(self.entry_planner, 'plan'):
                    plan = self.entry_planner.plan(decision=money_decision, context=context)
                else:
                    plan = {"entry_price": 0, "stop_loss": 0, "target_price": 0, "status": "NOT_READY"}
                
                print(f"   Entry: ₹{plan.get('entry_price', 0):.2f}")
                print(f"   Stop Loss: ₹{plan.get('stop_loss', 0):.2f}")
                print(f"   Target: ₹{plan.get('target_price', 0):.2f}")
                print(f"   Status: {plan.get('status', 'UNKNOWN')}")
                
                if plan.get("status") != "READY":
                    extra = self._get_extra_fields(decision=money_decision, context=context)
                    return self._no_trade_response(f"PLAN_NOT_READY: {plan.get('status')}", symbol, spot, extra=extra)
                
                # Risk sizing (simplified)
                print(f"\n📊 STEP 6: Risk sizing...")
                risk = {"lot_size": 1, "max_loss": 100}
                if self.risk_sizing_engine:
                    try:
                        if hasattr(self.risk_sizing_engine, 'calculate'):
                            risk = self.risk_sizing_engine.calculate(
                                symbol=symbol, 
                                entry_price=plan["entry_price"],
                                stop_loss=plan["stop_loss"], 
                                context=context
                            )
                            print(f"   Lot Size: {risk.get('lot_size', 1)}")
                            print(f"   Max Loss: ₹{risk.get('max_loss', 0):.2f}")
                    except Exception as e:
                        print(f"   ⚠️ Risk sizing error: {e}")
                
                # Portfolio check (existing)
                print(f"\n📊 STEP 7: Portfolio check...")
                check = self.portfolio.can_open_new_position(proposed_risk=risk.get("max_loss", 0))
                if not check.get("allowed", False):
                    extra = self._get_extra_fields(decision=money_decision, context=context)
                    return self._no_trade_response(f"PORTFOLIO_BLOCKED: {check.get('reason')}", symbol, spot, extra=extra)
                print(f"   ✅ Portfolio check passed")
                
                # Build trade plan
                print(f"\n📊 STEP 8: Building trade plan...")
                direction = money_decision.get('direction', money_decision.get('recommended_type', 'CE'))
                strike = money_decision.get('strike', money_decision.get('recommended_strike', 0))
                option_symbol = f"{symbol}{strike}{direction}" if strike else symbol
                base_lot = risk.get("lot_size", 1)
                trade_mode = money_decision.get("trade_mode", "FULL")
                final_lot = max(1, int(base_lot * 0.5)) if trade_mode == "SMALL" else base_lot
                edge = money_decision.get("edge_strength", money_decision.get("edge", 0))
                
                trade_plan = {
                    "symbol": option_symbol,
                    "base_symbol": symbol,
                    "entry_price": plan["entry_price"],
                    "stop_loss": plan["stop_loss"],
                    "target": plan["target_price"],
                    "lot_size": final_lot,
                    "quantity": final_lot * 25,
                    "direction": direction,
                    "strike": strike,
                    "option_type": direction,
                    "instrument": option_symbol,
                    "risk_sizing": risk,
                    "edge": edge,
                    "confidence": money_decision.get("confidence", 0.5),
                    "strategy": money_decision.get("strategy", "UNKNOWN"),
                    "trade_mode": trade_mode,
                    "context": context,
                    "governance_approved": False
                }
                
                # Map direction to BUY/SELL
                if direction in ["CE", "CALL"]:
                    exec_direction = "BUY"
                elif direction in ["PE", "PUT"]:
                    exec_direction = "SELL"
                else:
                    exec_direction = direction
                trade_plan["direction_exec"] = exec_direction
                trade_plan["original_direction"] = trade_plan["direction"]
                trade_plan["direction"] = exec_direction
                
                trade_plan["risk_amount"] = risk.get("max_loss", 100)
                if trade_plan["risk_amount"] <= 0:
                    trade_plan["risk_amount"] = 100
                trade_plan["max_loss"] = trade_plan["risk_amount"]
                
                print(f"   Option Symbol: {option_symbol}")
                print(f"   Direction: {exec_direction} (original: {direction})")
                print(f"   Strike: {strike}")
                print(f"   Lot Size: {final_lot}")
                print(f"   Edge: {edge:.3f}")
                print(f"   Risk Amount: ₹{trade_plan['risk_amount']:.2f}")
                
                # Governance pipeline (simplified – safety gate only)
                print(f"\n{'='*60}")
                print(f"🔒 GOVERNANCE PIPELINE - TRADE EXECUTION REVIEW")
                print(f"{'='*60}")
                
                allowed, safety_reason = self.safety_gate.allow(
                    risk_payload=trade_plan,
                    context=context
                )
                if not allowed:
                    reason = f"SAFETY_GATE_BLOCKED: {safety_reason}"
                    print(f"   ❌ {reason}")
                    try:
                        from src.ai.app.core.runtime_bridge import runtime_bridge
                        runtime_bridge.emit_ai_analysis(
                            source="SAFETY_GATE",
                            category="BLOCKED",
                            message=reason
                        )
                    except Exception:
                        pass
                    extra = self._get_extra_fields(decision=money_decision, context=context)
                    return self._no_trade_response(reason, symbol, spot, extra=extra)
                print(f"   ✅ Safety gate passed")
                trade_plan["governance_approved"] = True
                
                # Portfolio Pre-Check (validate_trade)
                print(f"\n📊 STEP 10A: Portfolio Pre-Check...")
                portfolio_check = self.portfolio.validate_trade(trade_plan)
                if not portfolio_check.get("allowed", False):
                    reason = f"PORTFOLIO_PRECHECK_FAILED: {portfolio_check.get('reason')}"
                    print(f"❌ {reason}")
                    return {
                        "decision": "NO_TRADE",
                        "reason": portfolio_check.get("reason"),
                        "stage": "PORTFOLIO_PRECHECK"
                    }
                print("✅ Portfolio Pre-Check Passed")
                
                # =========================================================
                # 🔥 FINAL TRADE GATE (before execution)
                # =========================================================
                print("\n" + "="*80)
                print("🚀 FINAL TRADE GATE")
                print("="*80)
                print(f"Symbol     : {option_symbol}")
                print(f"Decision   : TRADE")
                print(f"Direction  : {direction}")
                print(f"Confidence : {trade_plan['confidence']:.3f}")
                print(f"Edge       : {edge:.3f}")
                print(f"Entry      : ₹{plan['entry_price']:.2f}")
                print(f"Stop Loss  : ₹{plan['stop_loss']:.2f}")
                print(f"Target     : ₹{plan['target_price']:.2f}")
                print("="*80 + "\n")
                
                # Final execution
                print(f"\n💹 STEP 10B: Final execution via BrokerExecutionConnector...")
                execution = None
                try:
                    print("🔥 BEFORE BrokerExecutionConnector")
                    # Ensure runtime initialized (though already called in run())
                    if not self.runtime_initialized:
                        self.initialize_runtime()
                    from src.ai.execution.broker_execution_connector import broker_execution_connector
                    print("🔥 AFTER BrokerExecutionConnector import")
                    execution = broker_execution_connector.execute_trade(trade_plan)
                    print("🔥 AFTER execute_trade call")
                    if execution.get("status") not in ["SUCCESS", "EXECUTED", "FILLED"]:
                        extra = self._get_extra_fields(decision=money_decision, context=context)
                        return self._no_trade_response(f"EXECUTION_FAILED: {execution.get('message', 'Unknown error')}", symbol, spot, extra=extra)
                except Exception as e:
                    print(f"   ❌ Execution error: {e}")
                    extra = self._get_extra_fields(decision=money_decision, context=context)
                    return self._no_trade_response(f"EXECUTION_ERROR: {str(e)[:100]}", symbol, spot, extra=extra)
                
                # Add to portfolio
                print(f"\n📊 STEP 11: Adding to Portfolio...")
                add_result = self.portfolio.add_position(trade_plan, execution)
                if add_result.get("error"):
                    print(f"   ❌ Portfolio add failed: {add_result.get('error')}")
                    return self._no_trade_response(f"PORTFOLIO_ADD_FAILED: {add_result.get('error')}", symbol, spot)
                print(f"   ✅ Position added to PortfolioManager")
                
                active_positions = self.portfolio.get_active_positions()
                print(f"   📊 Active positions: {len(active_positions)}")
                for pos in active_positions:
                    print(f"      - {pos.get('symbol')} | Status: {pos.get('status')}")
                
                # Money memory
                print(f"\n🧠 STEP 12: Recording trade in Money Memory...")
                try:
                    from src.ai.intelligence.money_memory.self_improvement_controller import SelfImprovementController
                    if self._self_improvement_ai is None:
                        self._self_improvement_ai = SelfImprovementController()
                        print(f"   ✅ SelfImprovementController initialized")
                    
                    memory_trade_data = {
                        "segment": "INDEX",
                        "market": symbol,
                        "strategy": trade_plan.get("strategy", "UNKNOWN"),
                        "direction": trade_plan.get("original_direction", direction),
                        "option_type": trade_plan.get("original_direction", direction),
                        "strike": str(strike) if strike else "ATM",
                        "instrument": option_symbol,
                        "entry_price": trade_plan["entry_price"],
                        "exit_price": 0.0,
                        "stop_loss": trade_plan["stop_loss"],
                        "target_1": trade_plan["target"],
                        "target_2": trade_plan["target"] * 1.5,
                        "pnl_amount": 0.0,
                        "pnl_percent": 0.0,
                        "result": "PENDING",
                        "exit_reason": "",
                        "edge_score": edge,
                        "time_regime": context.get("time_regime", "INTRADAY"),
                        "market_mood": context.get("market_mood", "NEUTRAL"),
                        "volatility": context.get("volatility", context.get("iv", 12.0)),
                        "lot_size": final_lot,
                        "quantity": final_lot * 25,
                        "trade_mode": trade_mode,
                        "context": {
                            "iv": context.get("iv", context.get("atm_iv", 12.0)),
                            "delta": context.get("delta", 0.5),
                            "momentum": context.get("momentum", 0),
                            "regime": context.get("regime", "NORMAL"),
                            "ai_ready": context.get("ai_ready", True)
                        }
                    }
                    result_mem = self._self_improvement_ai.record_trade(memory_trade_data)
                    if result_mem and result_mem.get("status") == "SUCCESS":
                        print(f"   ✅ Trade recorded: {symbol} {direction} @ ₹{trade_plan['entry_price']:.2f}")
                        print(f"   🆔 Trade ID: {result_mem.get('trade_id', 'N/A')}")
                    else:
                        print(f"   ⚠️ Memory result: {result_mem}")
                except Exception as e:
                    print(f"   ❌ Money Memory error: {e}")
                
                # Success response
                extra_success = self._get_extra_fields(decision=money_decision, context=context)
                result = {
                    "status": "TRADE_EXECUTED",
                    "symbol": option_symbol,
                    "base_symbol": symbol,
                    "direction": trade_plan.get("original_direction", direction),
                    "strike": strike,
                    "entry_price": trade_plan["entry_price"],
                    "stop_loss": trade_plan["stop_loss"],
                    "target": trade_plan["target"],
                    "lot_size": trade_plan["lot_size"],
                    "edge": trade_plan["edge"],
                    "trade_mode": trade_plan["trade_mode"],
                    "execution": execution,
                    "governance": {
                        "safety_gate": {"approved": allowed, "reason": safety_reason}
                    },
                    "timestamp": datetime.now().isoformat(),
                    **extra_success
                }
                
                print(f"\n{'='*50}")
                print(f"✅ TRADE EXECUTED SUCCESSFULLY (Full Governance Pipeline + Safety Gate + Portfolio Pre-Check)")
                print(f"{'='*50}")
                print(f"   Symbol: {option_symbol}")
                print(f"   Direction: {trade_plan.get('original_direction', direction)}")
                print(f"   Strike: {strike}")
                print(f"   Entry: ₹{trade_plan['entry_price']:.2f}")
                print(f"   SL: ₹{trade_plan['stop_loss']:.2f}")
                print(f"   Target: ₹{trade_plan['target']:.2f}")
                print(f"   Delta: {extra_success.get('delta')}")
                print(f"   IV: {extra_success.get('iv')}")
                print(f"   Momentum: {extra_success.get('momentum')}")
                print(f"{'='*50}\n")
                
                try:
                    from src.ai.app.core.runtime_bridge import runtime_bridge
                    runtime_bridge.emit_ai_analysis(
                        source="SCAN_ENGINE",
                        category="TRADE_EXECUTED",
                        message=f"{option_symbol} {direction} @ ₹{trade_plan['entry_price']:.2f}"
                    )
                except Exception:
                    pass
                
                return result
                
            except Exception as e:
                print(f"   ❌ EntryPlanner error: {e}")
                import traceback
                traceback.print_exc()
                extra = self._get_extra_fields(decision=money_decision, context=context)
                return self._no_trade_response(f"PLANNER_ERROR: {str(e)[:100]}", symbol, spot, extra=extra)
            
        except Exception as e:
            logger.error(f"❌ Scan engine error: {e}")
            import traceback
            traceback.print_exc()
            symbol = raw_context.get("symbol", "UNKNOWN") if raw_context else "UNKNOWN"
            spot = raw_context.get("spot", 0) if raw_context else 0
            return self._no_trade_response(f"ERROR: {str(e)[:100]}", symbol, spot, extra={"delta":0.5, "iv":12.0, "momentum":0.0})

    # ------------------------------------------------------------------
    # Compatibility methods
    # ------------------------------------------------------------------
    def scan(self, snapshot: Dict = None) -> Optional[Dict]:
        if snapshot:
            return self.process(snapshot)
        return None

    def analyze(self, symbol: str, news_data: Dict = None) -> Optional[Dict]:
        context = {"symbol": symbol, "news": news_data or {}}
        return self.process(context)


def create_scan_engine(context: Dict[str, Any] = None) -> 'ScanEngine':
    """Factory function to create ScanEngine with proper dependencies."""
    context = context or {}
    money_brain = context.get("money_brain")
    central_brain = context.get("central_brain")
    portfolio_manager = context.get("portfolio_manager")
    
    if central_brain and money_brain:
        if hasattr(central_brain, 'set_money_brain'):
            central_brain.set_money_brain(money_brain)
        elif hasattr(central_brain, 'money_brain'):
            central_brain.money_brain = money_brain
        print(f"   ✅ MoneyBrain linked to CentralBrain (advisory mode)")
    
    return ScanEngine(
        context_builder=context.get("context_builder"),
        money_brain=money_brain,
        central_brain=central_brain,
        entry_exit_planner=context.get("entry_exit_planner"),
        risk_sizing_engine=context.get("risk_sizing_engine"),
        trading_engine=context.get("trading_engine"),
        portfolio_manager=portfolio_manager,
        config=context
    )