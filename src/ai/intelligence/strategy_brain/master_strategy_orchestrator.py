# strategy_brain/master_strategy_orchestrator.py

from typing import Dict, Any, Optional, List
from datetime import datetime
import logging
import uuid
import importlib

from .segment_strategy_router import SegmentStrategyRouter
from .strategy_confidence_engine import StrategyConfidenceEngine
from .strike_selection_engine import StrikeSelectionEngine
from .entry_exit_planner import EntryExitPlanner
from .position_sizing_engine import PositionSizingEngine
from .strategy_explainability_engine import StrategyExplainabilityEngine

# Import base strategy
from .base_strategy import BaseStrategy

# Import all strategies - TRY CATCH to handle missing files gracefully
try:
    from .strategies.vwap_reversal import VWAPReversalStrategy
    from .strategies.wyckoff_spring import WyckoffSpringStrategy
    NEW_STRATEGIES_AVAILABLE = True
    print("✅ New strategies loaded (VWAP Reversal, Wyckoff Spring)")
except ImportError as e:
    NEW_STRATEGIES_AVAILABLE = False
    print(f"⚠️ New strategies not available: {e}")

# Existing strategy engines
from .index_strategy_engine import IndexStrategyEngine
from .equity_strategy_engine import EquityStrategyEngine
from .commodity_strategy_engine import CommodityStrategyEngine
from .currency_strategy_engine import CurrencyStrategyEngine

logger = logging.getLogger(__name__)


class MasterStrategyOrchestrator:
    """
    🧠 STEP-8 COMPLETE → MASTER STRATEGY ORCHESTRATOR (FINAL BRAIN)
    (Ye hi AI ka "COMMAND CENTER" hai — yahin se paisa banta ya bachta hai)
    
    🔥 FLOW VISUAL:
    SCAN LOOP → MONEY BRAIN → SEGMENT ROUTER → STRATEGY ENGINE → 
    STRIKE SELECTION → ENTRY/EXIT PLANNER → POSITION SIZING → 
    CONFIDENCE ENGINE → EXPLAINABILITY → EXECUTE/BLOCK
    
    🆕 NEW: Multiple strategy aggregation (VWAP, Wyckoff, etc.)
    """
    
    def __init__(self, money_brain=None, mode="PRODUCTION"):
        """
        Initialize orchestrator
        
        Parameters:
        - money_brain: Optional MoneyBrain for hard gate
        - mode: PRODUCTION, SIMPLE, TESTING
        """
        self.mode = mode
        self.money_brain = money_brain
        
        # 🧠 CORE ENGINES
        self.segment_router = SegmentStrategyRouter()
        self.confidence_engine = StrategyConfidenceEngine()
        self.strike_engine = StrikeSelectionEngine()
        self.entry_exit_engine = EntryExitPlanner()
        self.position_engine = PositionSizingEngine()
        self.explain_engine = StrategyExplainabilityEngine()
        
        # Existing strategy engines
        self.index_engine = IndexStrategyEngine()
        self.equity_engine = EquityStrategyEngine()
        self.commodity_engine = CommodityStrategyEngine()
        self.currency_engine = CurrencyStrategyEngine()
        
        # 🆕 NEW: Specialized strategies
        self.new_strategies = []
        if NEW_STRATEGIES_AVAILABLE:
            self.new_strategies = [
                VWAPReversalStrategy(),
                WyckoffSpringStrategy()
            ]
            print(f"✅ Loaded {len(self.new_strategies)} new strategies")
        
        # 📊 PERFORMANCE TRACKING
        self.decision_history = []
        self.performance_stats = {
            "total_decisions": 0,
            "trades_taken": 0,
            "no_trades": 0,
            "avg_confidence": 0.0
        }
        
        logger.info(f"🧠 MasterStrategyOrchestrator initialized in {mode} mode")
        if self.new_strategies:
            logger.info(f"   Active strategies: {[s.name for s in self.new_strategies]}")
    
    # ========== 🆕 NEW METHODS FOR STRATEGY AGGREGATION ==========
    
    def get_strategies_for_asset(self, asset_class: str, timeframe: str) -> List[BaseStrategy]:
        """
        Get all strategies applicable for given asset class
        Combines existing engines + new specialized strategies
        """
        strategies = []
        
        # Add existing engine as one strategy
        if asset_class == "INDEX":
            strategies.append(self.index_engine)
        elif asset_class == "EQUITY":
            strategies.append(self.equity_engine)
        elif asset_class == "COMMODITY":
            strategies.append(self.commodity_engine)
        elif asset_class == "CURRENCY":
            strategies.append(self.currency_engine)
        
        # Add new strategies if they match asset class
        for strategy in self.new_strategies:
            if hasattr(strategy, 'asset_class') and hasattr(strategy, 'timeframe'):
                if strategy.asset_class == asset_class and strategy.timeframe == timeframe:
                    strategies.append(strategy)
        
        return strategies
    
    def calculate_aggregate_edge(self, data: Dict[str, Any], 
                                  asset_class: str, 
                                  timeframe: str) -> Dict[str, Any]:
        """
        Calculate edge from all applicable strategies and aggregate
        Returns weighted average based on strategy confidence
        """
        strategies = self.get_strategies_for_asset(asset_class, timeframe)
        
        if not strategies:
            return {
                "edge": 0.0,
                "signals": [],
                "primary_strategy": None,
                "total_strategies": 0
            }
        
        edges = []
        signals = []
        
        for strategy in strategies:
            try:
                # Handle different strategy input formats
                if asset_class == "COMMODITY" and hasattr(strategy, 'name') and strategy.name == "WyckoffSpring":
                    # Wyckoff needs list of data (history)
                    history = data.get("history", [data])
                    edge = strategy.calculate_edge(history)
                    signal = strategy.generate_signals(history)
                elif hasattr(strategy, 'calculate_edge'):
                    # Others need single snapshot
                    edge = strategy.calculate_edge(data)
                    signal = strategy.generate_signals(data) if hasattr(strategy, 'generate_signals') else {}
                else:
                    # Fallback for engines without direct edge calculation
                    edge = self._get_edge_from_engine(strategy, data, asset_class)
                    signal = {"signal": "NO_TRADE"}
                
                edges.append(edge)
                signals.append({
                    "strategy": getattr(strategy, 'name', 'Unknown'),
                    "edge": edge,
                    "signal": signal.get("signal", "NO_TRADE") if isinstance(signal, dict) else "NO_TRADE",
                    "confidence": self._get_strategy_confidence(strategy, data)
                })
                
            except Exception as e:
                logger.warning(f"⚠️ Error in strategy {getattr(strategy, 'name', 'Unknown')}: {e}")
                edges.append(0.0)
                signals.append({
                    "strategy": getattr(strategy, 'name', 'Unknown'),
                    "edge": 0.0,
                    "signal": "ERROR",
                    "confidence": 0.0
                })
        
        # Weighted average based on confidence
        total_confidence = sum(s["confidence"] for s in signals)
        if total_confidence > 0:
            weighted_edge = sum(
                signals[i]["confidence"] * edges[i] 
                for i in range(len(edges))
            ) / total_confidence
        else:
            weighted_edge = sum(edges) / len(edges) if edges else 0.0
        
        # Find primary strategy (highest edge)
        if edges:
            primary_idx = edges.index(max(edges))
            primary_strategy = signals[primary_idx]["strategy"] if primary_idx >= 0 else None
        else:
            primary_strategy = None
        
        return {
            "edge": weighted_edge,
            "raw_edges": edges,
            "signals": signals,
            "primary_strategy": primary_strategy,
            "total_strategies": len(strategies)
        }
    
    def _get_edge_from_engine(self, engine, data, asset_class):
        """Extract edge from engine if possible"""
        try:
            if hasattr(engine, 'calculate_edge'):
                return engine.calculate_edge(data)
            elif hasattr(engine, 'get_confidence'):
                # Convert confidence to edge (-1 to 1 scale)
                conf = engine.get_confidence()
                return (conf * 2) - 1  # Convert 0-1 to -1-1
            else:
                return 0.5  # Neutral
        except:
            return 0.0
    
    def _get_strategy_confidence(self, strategy, data):
        """Get confidence for a strategy"""
        try:
            if hasattr(strategy, 'get_confidence'):
                return strategy.get_confidence()
            elif hasattr(strategy, 'confidence'):
                return strategy.confidence
            else:
                # Default confidence based on strategy type
                if hasattr(strategy, 'name'):
                    if 'Index' in strategy.name:
                        return 0.7
                    elif 'VWAP' in strategy.name:
                        return 0.75
                    elif 'Wyckoff' in strategy.name:
                        return 0.8
                return 0.6
        except:
            return 0.5
    
    def get_best_strategy(self, asset_class: str, timeframe: str) -> Dict[str, Any]:
        """Get the best performing strategy for given parameters"""
        strategies = self.get_strategies_for_asset(asset_class, timeframe)
        
        best_strategy = None
        best_confidence = 0
        
        for strategy in strategies:
            conf = self._get_strategy_confidence(strategy, {})
            if conf > best_confidence:
                best_confidence = conf
                best_strategy = strategy
        
        return {
            "strategy": best_strategy.name if best_strategy else None,
            "confidence": best_confidence,
            "available_strategies": [s.name for s in strategies if hasattr(s, 'name')]
        }
    
    # ========== 🎯 MAIN DECISION METHOD ==========
    
    def decide(self, market_context: dict) -> Dict[str, Any]:
        """
        🧠 MAIN DECISION PIPELINE (New code flow)
        
        Input: FULL context snapshot from ScanLoop
        Output: FINAL actionable decision OR BLOCK
        """
        decision_id = str(uuid.uuid4())[:8]
        start_time = datetime.now()
        
        try:
            # 🎯 1. MONEY BRAIN HARD GATE
            if self.money_brain and hasattr(self.money_brain, 'evaluate'):
                money_decision = self.money_brain.evaluate(market_context)
                if money_decision.get("action") == "NO_TRADE":
                    return self._create_blocked_decision(
                        reason="BLOCKED_BY_MONEY_BRAIN",
                        context=market_context,
                        decision_id=decision_id
                    )
            
            # 🎯 2. EXTRACT ASSET INFO
            asset_class = market_context.get("segment", "INDEX")
            timeframe = market_context.get("timeframe", "INTRADAY")
            
            # 🆕 3. CALCULATE AGGREGATE EDGE FROM ALL STRATEGIES
            edge_data = self.calculate_aggregate_edge(market_context, asset_class, timeframe)
            market_context["aggregate_edge"] = edge_data["edge"]
            market_context["strategy_signals"] = edge_data["signals"]
            market_context["primary_strategy"] = edge_data["primary_strategy"]
            
            # 🎯 4. SEGMENT + STRATEGY ROUTING (use primary strategy if available)
            if edge_data["primary_strategy"]:
                # Override with our aggregated best strategy
                strategy_result = {
                    "name": edge_data["primary_strategy"],
                    "confidence": edge_data["edge"],
                    "type": "AGGREGATED"
                }
            else:
                strategy_result = self.segment_router.route(market_context)
            
            # Handle different return formats
            if isinstance(strategy_result, dict):
                if strategy_result.get("decision") == "NO_TRADE":
                    return self._create_blocked_decision(
                        reason=strategy_result.get("reason", "NO_VALID_STRATEGY"),
                        context=market_context,
                        decision_id=decision_id
                    )
                strategy = strategy_result
            else:
                strategy = {"name": strategy_result}
            
            market_context["strategy"] = strategy
            
            # 🎯 5. STRIKE SELECTION
            strike = self.strike_engine.select(market_context, strategy.get("name", ""))
            
            # Handle strike engine return formats
            if isinstance(strike, dict) and strike.get("lots") == 0:
                return self._create_blocked_decision(
                    reason=strike.get("reason", "NO_VALID_STRIKE"),
                    context=market_context,
                    decision_id=decision_id
                )
            
            market_context["strike"] = strike
            
            # 🎯 6. ENTRY/EXIT PLANNING
            trade_plan = self._get_trade_plan(strategy, strike, market_context)
            if not trade_plan or trade_plan.get("decision") == "NO_TRADE":
                return self._create_blocked_decision(
                    reason=trade_plan.get("reason", "NO_VALID_PLAN"),
                    context=market_context,
                    decision_id=decision_id
                )
            
            market_context["trade_plan"] = trade_plan
            
            # 🎯 7. POSITION SIZING
            risk = self._get_position_size(trade_plan, market_context)
            if risk.get("lots", 0) <= 0:
                return self._create_blocked_decision(
                    reason=risk.get("reason", "POSITION_SIZE_ZERO"),
                    context=market_context,
                    decision_id=decision_id
                )
            
            market_context["risk"] = risk
            
            # 🎯 8. CONFIDENCE CALCULATION (include aggregate edge)
            confidence_data = self._get_confidence({**market_context, "edge": edge_data["edge"]})
            
            # Check confidence threshold
            min_confidence = 0.55 if self.mode == "PRODUCTION" else 0.50
            if confidence_data.get("confidence_score", 0) < min_confidence:
                return self._create_blocked_decision(
                    reason=f"LOW_CONFIDENCE ({confidence_data.get('confidence_score', 0):.2f} < {min_confidence})",
                    context=market_context,
                    decision_id=decision_id,
                    confidence_data=confidence_data
                )
            
            # 🎯 9. EXPLANATION (include strategy aggregation info)
            explanation = self._generate_explanation(market_context, edge_data, confidence_data)
            
            # 🎯 10. BUILD FINAL DECISION
            decision = self._build_final_decision(
                strategy=strategy,
                strike=strike,
                trade_plan=trade_plan,
                risk=risk,
                confidence_data=confidence_data,
                explanation=explanation,
                market_context=market_context,
                decision_id=decision_id,
                processing_time=(datetime.now() - start_time).total_seconds(),
                edge_data=edge_data
            )
            
            # 🎯 11. UPDATE STATISTICS
            self._update_statistics(decision)
            
            logger.info(f"✅ Decision {decision_id}: {confidence_data.get('grade', 'UNKNOWN')} "
                       f"Confidence: {confidence_data.get('confidence_score', 0):.2f} "
                       f"Strategies: {edge_data['total_strategies']}")
            
            return decision
            
        except Exception as e:
            logger.error(f"❌ Decision {decision_id} failed: {e}")
            return self._create_error_decision(
                error=str(e),
                decision_id=decision_id,
                context=market_context
            )
    
    def _generate_explanation(self, context, edge_data, confidence_data):
        """Generate enhanced explanation with strategy aggregation"""
        lines = []
        lines.append(f"🧠 AI ANALYSIS - {edge_data['total_strategies']} STRATEGIES")
        lines.append("")
        
        # Strategy signals
        lines.append("📊 STRATEGY SIGNALS:")
        for signal in edge_data["signals"]:
            edge_pct = signal["edge"] * 100
            lines.append(f"  • {signal['strategy']}: {edge_pct:.1f}% edge | {signal['signal']} | Confidence: {signal['confidence']:.2f}")
        
        lines.append("")
        lines.append(f"🎯 PRIMARY STRATEGY: {edge_data['primary_strategy']}")
        lines.append(f"⚖️ AGGREGATE EDGE: {edge_data['edge']*100:.1f}%")
        lines.append(f"💪 CONFIDENCE: {confidence_data.get('grade', 'C')} ({confidence_data.get('confidence_score', 0):.2f})")
        
        # Add base explanation if available
        base_explanation = self.explain_engine.explain(
            {**context, **confidence_data},
            context
        )
        if base_explanation:
            lines.append("")
            lines.append(base_explanation[:200])
        
        return "\n".join(lines)
    
    # ========== 🧠 HELPER METHODS ==========
    
    def _get_trade_plan(self, strategy, strike, context):
        """Get trade plan from entry/exit engine"""
        try:
            # Try new method first
            if hasattr(self.entry_exit_engine, 'build_plan'):
                return self.entry_exit_engine.build_plan(context, strike, strategy.get("name", ""))
            # Fallback to old method
            elif hasattr(self.entry_exit_engine, 'plan'):
                premium = context.get("option_price", 100)
                return self.entry_exit_engine.plan(premium, strategy.get("name", ""))
            else:
                return {"decision": "NO_TRADE", "reason": "No entry/exit planner available"}
        except Exception as e:
            return {"decision": "NO_TRADE", "reason": f"Plan error: {str(e)}"}
    
    def _get_position_size(self, trade_plan, context):
        """Get position size from sizing engine"""
        try:
            # Try advanced method first
            if hasattr(self.position_engine, 'calculate_advanced'):
                confidence = context.get("confidence", 0.7)
                return self.position_engine.calculate_advanced(context, trade_plan, confidence)
            # Fallback to simple method
            elif hasattr(self.position_engine, 'calculate'):
                capital = context.get("capital", 100000)
                max_risk_pct = context.get("max_risk_pct", 0.02)
                max_loss = trade_plan.get("max_loss", 1000)
                lots = self.position_engine.calculate(capital, max_risk_pct, max_loss)
                return {"lots": lots}
            else:
                return {"lots": 1, "reason": "Using default position size"}
        except Exception as e:
            return {"lots": 0, "reason": f"Size error: {str(e)}"}
    
    def _get_confidence(self, context):
        """Get confidence score"""
        try:
            # Try new method first
            if hasattr(self.confidence_engine, 'calculate'):
                signals = {
                    "edge": context.get("edge", 0.5),
                    "strategy_fit": context.get("strategy_fit", 0.5),
                    "strike_quality": context.get("strike_quality", 0.5),
                    "risk_control": context.get("risk_control", 0.5),
                    "lstm_prob": context.get("lstm_prob", 0.5),
                    "zen_clarity": context.get("zen_clarity", 0.5),
                    "quantum_alignment": context.get("quantum_alignment", 0.5),
                    "strategy_type": context.get("strategy", {}).get("type", "UNKNOWN")
                }
                return self.confidence_engine.calculate(signals)
            # Fallback to old method
            elif hasattr(self.confidence_engine, 'score'):
                score = self.confidence_engine.score(
                    edge=context.get("edge", 0),
                    regime_match=context.get("regime_match", True),
                    risk_ok=context.get("risk_ok", True),
                    volatility_ok=context.get("volatility_ok", True)
                )
                grade = "A" if score >= 0.75 else "B" if score >= 0.6 else "C" if score >= 0.5 else "D"
                action = "EXECUTE" if score >= 0.6 else "EXECUTE_WITH_CAUTION" if score >= 0.5 else "NO_TRADE"
                return {
                    "confidence_score": score,
                    "grade": grade,
                    "action": action
                }
            else:
                return {"confidence_score": 0.7, "grade": "B", "action": "EXECUTE_WITH_CAUTION"}
        except Exception as e:
            logger.warning(f"Confidence calculation error: {e}")
            return {"confidence_score": 0.5, "grade": "C", "action": "SMALL_SIZE_ONLY"}
    
    def _build_final_decision(self, **kwargs):
        """Build final decision dictionary"""
        edge_data = kwargs.pop("edge_data", {})
        
        return {
            "status": "TRADE",
            "action": kwargs["confidence_data"].get("action", "EXECUTE"),
            "grade": kwargs["confidence_data"].get("grade", "UNKNOWN"),
            "confidence": kwargs["confidence_data"].get("confidence_score", 0.0),
            "strategy": kwargs["strategy"],
            "strike": kwargs["strike"],
            "trade_plan": kwargs["trade_plan"],
            "risk": kwargs["risk"],
            "explanation": kwargs["explanation"],
            "timestamp": datetime.now().isoformat(),
            "decision_id": kwargs["decision_id"],
            "processing_time_seconds": kwargs["processing_time"],
            "mode": self.mode,
            "segment": kwargs["market_context"].get("segment", "UNKNOWN"),
            "aggregate_edge": edge_data.get("edge", 0.0),
            "strategies_used": edge_data.get("total_strategies", 0),
            "primary_strategy": edge_data.get("primary_strategy"),
            "metadata": {
                "engine_version": "MASTER_ORCHESTRATOR_V2_WITH_STRATEGY_AGGREGATION",
                "money_brain_used": self.money_brain is not None,
                "new_strategies_available": NEW_STRATEGIES_AVAILABLE,
                "all_engines_active": True
            }
        }
    
    def _create_blocked_decision(self, reason, context, decision_id, confidence_data=None):
        """Create blocked/no-trade decision"""
        decision = {
            "status": "NO_TRADE",
            "action": "NO_TRADE",
            "grade": "D",
            "confidence": confidence_data.get("confidence_score", 0.0) if confidence_data else 0.0,
            "reason": reason,
            "timestamp": datetime.now().isoformat(),
            "decision_id": decision_id,
            "explanation": f"🧠 AI FINAL WORD: {reason}. Capital protection active.",
            "mode": self.mode,
            "segment": context.get("segment", "UNKNOWN")
        }
        
        self._update_statistics(decision)
        logger.info(f"⛔ Decision {decision_id} blocked: {reason}")
        
        return decision
    
    def _create_error_decision(self, error, decision_id, context):
        """Create error decision"""
        return {
            "status": "ERROR",
            "action": "NO_TRADE",
            "error": error,
            "timestamp": datetime.now().isoformat(),
            "decision_id": decision_id,
            "explanation": f"❌ SYSTEM ERROR: {error}",
            "mode": self.mode,
            "segment": context.get("segment", "UNKNOWN")
        }
    
    def _update_statistics(self, decision):
        """Update performance statistics"""
        self.decision_history.append(decision)
        if len(self.decision_history) > 100:
            self.decision_history.pop(0)
        
        self.performance_stats["total_decisions"] += 1
        
        if decision.get("status") == "TRADE":
            self.performance_stats["trades_taken"] += 1
        elif decision.get("status") == "NO_TRADE":
            self.performance_stats["no_trades"] += 1
        
        # Update average confidence
        if decision.get("confidence"):
            current_avg = self.performance_stats["avg_confidence"]
            total = self.performance_stats["total_decisions"]
            self.performance_stats["avg_confidence"] = (
                (current_avg * (total - 1) + decision["confidence"]) / total
            )
    
    # ========== 📊 UTILITY METHODS ==========
    
    def get_stats(self) -> Dict[str, Any]:
        """Get performance statistics"""
        return {
            **self.performance_stats,
            "mode": self.mode,
            "recent_decisions": len(self.decision_history),
            "success_rate": (
                self.performance_stats["trades_taken"] / 
                max(self.performance_stats["total_decisions"], 1)
            ) if self.performance_stats["total_decisions"] > 0 else 0.0,
            "avg_processing_time": self._calculate_avg_processing_time(),
            "new_strategies_active": NEW_STRATEGIES_AVAILABLE,
            "active_strategies_count": len(self.new_strategies) if NEW_STRATEGIES_AVAILABLE else 0
        }
    
    def _calculate_avg_processing_time(self):
        """Calculate average processing time"""
        if not self.decision_history:
            return 0.0
        
        times = [d.get("processing_time_seconds", 0) for d in self.decision_history]
        return sum(times) / len(times)
    
    def get_recent_decisions(self, limit: int = 10) -> list:
        """Get recent decisions"""
        return self.decision_history[-limit:]
    
    def get_decision_by_id(self, decision_id: str) -> Optional[Dict[str, Any]]:
        """Get decision by ID"""
        for decision in self.decision_history:
            if decision.get("decision_id") == decision_id:
                return decision
        return None
    
    def change_mode(self, new_mode: str):
        """Change operation mode"""
        valid_modes = ["PRODUCTION", "SIMPLE", "TESTING"]
        if new_mode in valid_modes:
            self.mode = new_mode
            logger.info(f"Changed mode to {new_mode}")
        else:
            logger.warning(f"Invalid mode: {new_mode}")


# ========== 🧪 TEST FUNCTION ==========

def test_orchestrator():
    """Quick test function"""
    print("🧪 TESTING MASTER STRATEGY ORCHESTRATOR WITH NEW STRATEGIES")
    print("=" * 70)
    
    # Create orchestrator
    orchestrator = MasterStrategyOrchestrator(mode="TESTING")
    
    # Test context for different scenarios
    test_scenarios = [
        {
            "name": "INDEX - VWAP Scenario",
            "context": {
                "segment": "INDEX",
                "timeframe": "INTRADAY",
                "spot": 18200,
                "edge": 0.7,
                "capital": 100000,
                "option_price": 120,
                "regime_match": True,
                "risk_ok": True,
                "volatility_ok": True,
                "strategy_fit": 0.8,
                "strike_quality": 0.7,
                "risk_control": 0.9,
                "lstm_prob": 0.65,
                "zen_clarity": 0.8,
                "quantum_alignment": 0.7,
                "vwap": 18150,
                "high": 18250,
                "low": 18100,
                "close": 18200
            }
        },
        {
            "name": "COMMODITY - Wyckoff Scenario",
            "context": {
                "segment": "COMMODITY",
                "timeframe": "15MIN",
                "spot": 2150,
                "edge": 0.6,
                "capital": 100000,
                "history": [
                    {"high": 2160, "low": 2140, "close": 2150},
                    {"high": 2155, "low": 2135, "close": 2145},
                    {"high": 2150, "low": 2130, "close": 2140},
                ]
            }
        }
    ]
    
    for scenario in test_scenarios:
        print(f"\n🎯 {scenario['name']}")
        print("-" * 40)
        
        # Get applicable strategies
        strategies = orchestrator.get_strategies_for_asset(
            scenario['context']['segment'], 
            scenario['context'].get('timeframe', 'INTRADAY')
        )
        print(f"📊 Applicable strategies: {[s.name for s in strategies]}")
        
        # Calculate aggregate edge
        edge_data = orchestrator.calculate_aggregate_edge(
            scenario['context'],
            scenario['context']['segment'],
            scenario['context'].get('timeframe', 'INTRADAY')
        )
        print(f"⚖️ Aggregate edge: {edge_data['edge']*100:.1f}%")
        print(f"🎯 Primary strategy: {edge_data['primary_strategy']}")
        
        # Make full decision
        print("\n🎯 MAKING DECISION...")
        decision = orchestrator.decide(scenario['context'])
        
        # Print results
        print(f"✅ Status: {decision.get('status')}")
        print(f"   Action: {decision.get('action')}")
        print(f"   Grade: {decision.get('grade')}")
        print(f"   Confidence: {decision.get('confidence', 0):.2f}")
        print(f"   Strategies used: {decision.get('strategies_used', 0)}")
        
        # Show explanation snippet
        if decision.get("explanation"):
            print(f"\n📝 EXPLANATION:")
            print(decision["explanation"][:300] + "...")
    
    # Show stats
    print("\n" + "=" * 70)
    print("📊 PERFORMANCE STATS:")
    stats = orchestrator.get_stats()
    for key, value in stats.items():
        print(f"   {key}: {value}")
    
    print("\n" + "=" * 70)
    print("✅ ORCHESTRATOR TEST COMPLETE")
    
    return orchestrator


if __name__ == "__main__":
    test_orchestrator()