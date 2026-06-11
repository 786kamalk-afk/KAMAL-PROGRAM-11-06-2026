"""
SELF IMPROVEMENT CONTROLLER
🧠 FINAL LEARNING BOSS
ROLE: Combine all learning, give feedback to MasterMoneyOrchestrator
MONEY MEMORY INTEGRATION: Complete pre-trade advice with risk_multiplier
"""

from typing import Dict, Any, List
import json
from datetime import datetime

from .trade_memory_store import TradeMemoryStore, TradeMemory
from .trade_journal_engine import TradeJournalEngine
from .pattern_learning_brain import PatternLearningBrain
from .strategy_performance_tracker import StrategyPerformanceTracker
from .time_segment_memory import TimeSegmentMemory
from .confidence_calibration_engine import ConfidenceCalibrationEngine


def get_memory_engine():
    """Lazy factory for StructuredMemoryEngine - safe import"""
    try:
        from src.ai.memory.structured_memory_engine import StructuredMemoryEngine
        return StructuredMemoryEngine()
    except Exception as e:
        print(f"⚠️ Memory engine not available: {e}")
        return None


class SelfImprovementController:
    """Main brain that connects all learning modules"""
    
    def __init__(self, db_path="trade_memory.db"):
        print("\n" + "="*80)
        print("🧠 INITIALIZING SELF-IMPROVEMENT AI")
        print("="*80)
        
        # Initialize all modules
        self.memory_store = TradeMemoryStore(db_path)
        self.journal = TradeJournalEngine()
        self.pattern_brain = PatternLearningBrain(self.memory_store)
        self.strategy_tracker = StrategyPerformanceTracker(self.memory_store)
        self.time_memory = TimeSegmentMemory(self.memory_store)
        self.confidence_engine = ConfidenceCalibrationEngine(self.memory_store)
        
        # Lazy-loaded memory engine
        self._structured_memory = None
        
        # Load existing data
        self._initialize_learning()
        
        print("✅ SELF-IMPROVEMENT AI INITIALIZED")
        print("="*80)
    
    def _get_structured_memory(self):
        """Lazy getter for StructuredMemoryEngine"""
        if self._structured_memory is None:
            self._structured_memory = get_memory_engine()
        return self._structured_memory
    
    def _initialize_learning(self):
        """Initialize learning from existing data"""
        # Get memory stats
        stats = self.memory_store.get_stats()
        total_trades = stats.get("total_trades", 0)
        
        if total_trades > 0:
            print(f"📊 LOADING EXISTING MEMORY: {total_trades} trades found")
            
            # Analyze patterns
            self.pattern_brain.analyze_patterns()
            
            # Generate learning report
            self._generate_learning_report()
        else:
            print("📊 NO EXISTING MEMORY - READY TO LEARN")
    
    def record_trade(self, trade_data: Dict[str, Any]) -> Dict[str, Any]:
        """Record a completed trade"""
        try:
            # Create trade memory object
            trade = TradeMemory(
                trade_id=self._generate_trade_id(),
                timestamp=datetime.now().isoformat(),
                segment=trade_data.get("segment", "UNKNOWN"),
                market=trade_data.get("market", "UNKNOWN"),
                strategy=trade_data.get("strategy", "UNKNOWN"),
                direction=trade_data.get("direction", "NEUTRAL"),
                strike=trade_data.get("strike", "ATM"),
                entry_price=trade_data.get("entry_price", 0),
                exit_price=trade_data.get("exit_price", 0),
                stop_loss=trade_data.get("stop_loss", 0),
                target_1=trade_data.get("target_1", 0),
                target_2=trade_data.get("target_2", 0),
                pnl_amount=trade_data.get("pnl_amount", 0),
                pnl_percent=trade_data.get("pnl_percent", 0),
                result=trade_data.get("result", "UNKNOWN"),
                exit_reason=trade_data.get("exit_reason", ""),
                edge_score=trade_data.get("edge_score", 0.5),
                time_regime=trade_data.get("time_regime", ""),
                market_mood=trade_data.get("market_mood", "NEUTRAL"),
                volatility=trade_data.get("volatility", 0),
                context_snapshot=trade_data.get("context", {})
            )
            
            # Store in memory
            self.memory_store.store_trade(trade)
            
            # Update all learning modules
            self._update_all_modules(trade)
            
            # 🔥 Store decision in structured memory engine if available
            structured_mem = self._get_structured_memory()
            if structured_mem:
                try:
                    structured_mem.store({
                        "type": "trade",
                        "trade_id": trade.trade_id,
                        "data": trade_data,
                        "timestamp": datetime.now().isoformat()
                    })
                    print("   📦 Structured memory updated")
                except Exception as e:
                    print(f"   ⚠️ Structured memory store failed: {e}")
            
            # Generate journal entry
            journal_entry = self.journal.write_review(trade_data)
            
            # Print summary
            print(f"\n📝 TRADE RECORDED: {trade.market} {trade.strategy} | PnL: {trade.pnl_percent:.2f}%")
            print(f"📓 JOURNAL ENTRY SAVED")
            
            return {
                "status": "SUCCESS",
                "trade_id": trade.trade_id,
                "journal_entry": journal_entry,
                "learning_updated": True
            }
            
        except Exception as e:
            print(f"❌ ERROR recording trade: {e}")
            return {"status": "ERROR", "error": str(e)}
    
    def _generate_trade_id(self) -> str:
        """Generate unique trade ID"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        random_suffix = str(hash(datetime.now()))[-4:]
        return f"TRD_{timestamp}_{random_suffix}"
    
    def _update_all_modules(self, trade: TradeMemory):
        """Update all learning modules with new trade"""
        # Update strategy tracker
        self.strategy_tracker.update_strategy(trade)
        
        # Update confidence calibration
        self.confidence_engine.update_with_trade({
            "result": trade.result,
            "pnl_percent": trade.pnl_percent,
            "edge_score": trade.edge_score
        })
        
        # Re-analyze patterns (periodically)
        stats = self.memory_store.get_stats()
        total_trades = stats.get("total_trades", 0)
        
        if total_trades % 5 == 0:  # Every 5 trades
            self.pattern_brain.analyze_patterns()
    
    # ======================================================================
    # 🔥 MONEY MEMORY PUBLIC METHOD 1: Pre-trade advice
    # ======================================================================
    def get_pre_trade_advice(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Get AI advice before taking a trade
        Called from scan_engine.py for Injection #1 and #2
        Returns: should_trade, edge_multiplier, risk_multiplier, etc.
        """
        strategy = context.get("strategy", "")
        market = context.get("market", "")
        segment = context.get("segment", "")
        proposed_edge = context.get("edge_score", 0.5)
        time_regime = context.get("time_regime", "")
        
        # Collect advice from all modules
        pattern_advice = self.pattern_brain.get_recommendation(context)
        time_advice = self.time_memory.get_segment_recommendation(strategy, market)
        confidence_advice = self.confidence_engine.get_trade_recommendation(proposed_edge, strategy)
        strategy_advice = self.strategy_tracker.get_strategy_recommendation()
        
        # Combine all advice
        should_trade = all([
            pattern_advice.get("should_trade", True),
            time_advice.get("should_trade", True),
            confidence_advice.get("should_trade", True)
        ])
        
        # Calculate overall confidence
        confidence_factors = [
            pattern_advice.get("confidence_boost", 0),
            time_advice.get("confidence_adjustment", 0),
            (confidence_advice.get("confidence_level", 0.5) - 0.5) * 0.5
        ]
        
        base_confidence = 0.5
        overall_confidence = base_confidence + sum(confidence_factors)
        overall_confidence = max(0.3, min(0.9, overall_confidence))
        
        # Calculate edge multiplier (time boost + pattern boost)
        edge_multiplier = 1.0
        edge_multiplier *= time_advice.get("edge_multiplier", 1.0)
        edge_multiplier *= (1 + pattern_advice.get("confidence_boost", 0))
        
        # Get risk multiplier from confidence engine (for Injection #2)
        risk_multiplier = confidence_advice.get("risk_multiplier", 1.0)
        
        # Get strategy preferences (for Injection #3)
        preferred_strategies = strategy_advice.get("preferred_strategies", [])
        avoid_strategies = strategy_advice.get("avoid_strategies", [])
        
        # Generate warnings
        warnings = []
        if not pattern_advice.get("should_trade", True):
            warnings.append(f"Pattern: {pattern_advice.get('warning', 'Unknown pattern issue')}")
        if not time_advice.get("should_trade", True):
            warnings.append(f"Time: {time_advice.get('reason', 'Bad timing')}")
        if not confidence_advice.get("should_trade", True):
            warnings.append(f"Confidence: Edge too low")
        
        # Get strategy performance
        strategy_stats = self.strategy_tracker.strategy_stats.get(strategy, {})
        
        advice = {
            # Core decisions
            "should_trade": should_trade,
            "final_decision": "TRADE" if should_trade else "NO_TRADE",
            
            # For Injection #1 - Edge adjustment
            "edge_multiplier": round(edge_multiplier, 2),
            "overall_confidence": round(overall_confidence, 2),
            
            # For Injection #2 - Risk multiplier
            "risk_multiplier": round(risk_multiplier, 2),
            "confidence_level": confidence_advice.get("confidence_level", 0.5),
            
            # For Injection #3 - Strategy filter
            "preferred_strategies": preferred_strategies,
            "avoid_strategies": avoid_strategies,
            
            # Additional info
            "proposed_edge": proposed_edge,
            "minimum_required_edge": confidence_advice.get("required_edge", 0.55),
            "warnings": warnings,
            "recommendations": [],
            "module_analysis": {
                "pattern_brain": pattern_advice,
                "time_memory": time_advice,
                "confidence_engine": confidence_advice
            },
            "strategy_performance": {
                "win_rate": strategy_stats.get("win_rate", "N/A"),
                "total_trades": strategy_stats.get("total_trades", 0),
                "profit_factor": strategy_stats.get("profit_factor", "N/A")
            },
            "time_segment": self.time_memory.get_current_segment(market=market)
        }
        
        # Add specific recommendations
        if should_trade:
            if overall_confidence > 0.7:
                advice["recommendations"].append("High confidence - proceed with plan")
            else:
                advice["recommendations"].append("Moderate confidence - consider smaller size")
        else:
            advice["recommendations"].append("Multiple warnings - better to wait")
        
        return advice
    
    # ======================================================================
    # 🔥 MONEY MEMORY PUBLIC METHOD 2: Get learning report
    # ======================================================================
    def get_learning_report(self) -> Dict[str, Any]:
        """Get comprehensive learning report"""
        # Get data from all modules
        memory_stats = self.memory_store.get_stats()
        pattern_summary = self.pattern_brain.get_pattern_summary()
        time_insights = self.time_memory.get_time_insights()
        calibration_report = self.confidence_engine.get_calibration_report()
        best_strategies = self.strategy_tracker.get_best_strategies(3)
        worst_strategies = self.strategy_tracker.get_worst_strategies(2)
        
        # Generate overall assessment
        total_trades = memory_stats.get("total_trades", 0)
        win_rate = memory_stats.get("win_rate", 0)
        
        if total_trades < 10:
            learning_stage = "EARLY_LEARNING"
            assessment = "Need more data for meaningful learning"
        elif win_rate > 55:
            learning_stage = "PROFICIENT"
            assessment = "Performing well, continue current approach"
        else:
            learning_stage = "NEEDS_IMPROVEMENT"
            assessment = "Review strategies, focus on high-probability setups"
        
        report = {
            "learning_summary": {
                "total_trades": total_trades,
                "win_rate": win_rate,
                "learning_stage": learning_stage,
                "assessment": assessment,
                "memory_size": memory_stats.get("memory_size", "0KB")
            },
            "performance_analysis": {
                "best_strategies": best_strategies,
                "worst_strategies": worst_strategies,
                "pattern_insights": pattern_summary,
                "time_based_insights": time_insights
            },
            "risk_management": {
                "confidence_calibration": calibration_report,
                "current_risk_multiplier": self.confidence_engine.risk_multiplier,
                "recommended_position_sizes": self.confidence_engine._get_position_adjustment()
            },
            "key_learnings": self._extract_key_learnings(),
            "next_improvements": self._suggest_improvements()
        }
        
        return report
    
    def _extract_key_learnings(self) -> List[str]:
        """Extract key learning points from all modules"""
        learnings = []
        
        # From pattern brain
        patterns = self.pattern_brain.get_pattern_summary()
        if patterns.get("top_patterns"):
            for pattern in patterns["top_patterns"][:2]:
                learnings.append(f"Pattern: {pattern.get('strategy')} works in {pattern.get('time_regime', '')}")
        
        # From time memory
        time_insights = self.time_memory.get_time_insights()
        for edge in time_insights.get("high_edge_segments", [])[:2]:
            learnings.append(f"Time edge: {edge.get('segment')} ({edge.get('win_rate')}% win rate)")
        
        # From strategy tracker
        best = self.strategy_tracker.get_best_strategies(2)
        for strat in best:
            learnings.append(f"Best strategy: {strat['strategy']} ({strat['win_rate']}% win rate)")
        
        return learnings
    
    def _suggest_improvements(self) -> List[str]:
        """Suggest areas for improvement"""
        suggestions = []
        
        stats = self.memory_store.get_stats()
        total_trades = stats.get("total_trades", 0)
        
        if total_trades < 20:
            suggestions.append("Need more trade data (aim for 20+ trades)")
        
        worst_strategies = self.strategy_tracker.get_worst_strategies(2)
        for strat in worst_strategies:
            if strat["win_rate"] < 40:
                suggestions.append(f"Consider avoiding {strat['strategy']} (win rate: {strat['win_rate']}%)")
        
        calibration = self.confidence_engine.get_calibration_report()
        if calibration.get("calibration_state", {}).get("status") == "SAFETY_MODE":
            suggestions.append("Currently in safety mode - focus on risk management")
        
        return suggestions
    
    def _generate_learning_report(self):
        """Generate and print learning report"""
        report = self.get_learning_report()
        
        print("\n" + "="*80)
        print("📚 AI LEARNING REPORT")
        print("="*80)
        
        summary = report["learning_summary"]
        print(f"📊 Performance: {summary['win_rate']}% win rate ({summary['total_trades']} trades)")
        print(f"🧠 Learning Stage: {summary['learning_stage']}")
        print(f"📝 Assessment: {summary['assessment']}")
        
        # Print key learnings
        if report["key_learnings"]:
            print("\n🔑 KEY LEARNINGS:")
            for learning in report["key_learnings"][:3]:
                print(f"   • {learning}")
        
        # Print suggestions
        if report["next_improvements"]:
            print("\n🎯 SUGGESTED IMPROVEMENTS:")
            for suggestion in report["next_improvements"][:3]:
                print(f"   • {suggestion}")
        
        print("="*80)
    
    def update(self, trade_result: Dict[str, Any]) -> Dict[str, Any]:
        """Main update method (for integration with orchestrator)"""
        return self.record_trade(trade_result)
    
    def should_trade(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """Main decision method (for integration)"""
        return self.get_pre_trade_advice(context)