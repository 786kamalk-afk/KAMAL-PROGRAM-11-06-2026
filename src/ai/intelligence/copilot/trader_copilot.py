from typing import List, Dict, Any, Optional, Tuple
from datetime import datetime
import logging

logger = logging.getLogger(__name__)


class TraderCopilot:
    """
    PHASE-6.1: TRADER COPILOT MASTER
    Human + AI operating as one trader
    
    🔑 RESPONSIBILITY:
    - ONLY explains & discusses
    - NEVER trades
    - NEVER modifies decisions
    - BRIDGE between AI decisions and human understanding
    """
    
    def __init__(self, program_ai, silence_controller=None, groq_live_reasoner=None, chatgpt_planner=None):
        """
        Initialize Trader Copilot with Phase-6 components
        """
        self.program_ai = program_ai
        self.silence_controller = silence_controller
        self.groq_live_reasoner = groq_live_reasoner
        self.chatgpt_planner = chatgpt_planner
        
        # Import with fallback
        try:
            from ai.intelligence.copilot.intent_router import IntentRouter
            self.router = IntentRouter()
        except ImportError:
            self.router = None
            logger.warning("IntentRouter not available")
        
        # Copilot state
        self.mode = "EXPLAIN"  # EXPLAIN, DISCUSS, SILENT, REVIEW
        self.explanation_history = []
        self.max_history = 50
        
        logger.info("🔗 PHASE-6.1: TraderCopilot initialized")
    
    def ask(self, text, context):
        """
        Legacy method for backward compatibility
        """
        if self.router:
            intent = self.router.route(text)
            
            if intent == "LIVE_MARKET":
                return self.groq_live_reasoner.analyze(text, context) if self.groq_live_reasoner else {"error": "Groq not available"}
            
            if intent == "PRE_MARKET":
                return self.chatgpt_planner.pre_market(context) if self.chatgpt_planner else {"error": "ChatGPT not available"}
            
            if intent == "POST_MARKET":
                return self.chatgpt_planner.post_market(context.get("trade_log", [])) if self.chatgpt_planner else {"error": "ChatGPT not available"}
        
        return {"error": "No router available"}
    
    # 🔹 PHASE-6.1: NEW CORE METHODS
    
    def explain_decision(self, decision_payload: Dict[str, Any]) -> Dict[str, Any]:
        """
        PHASE-6.1 CORE: Explain AI decision to trader
        decision_payload contains: structure_decision, risk_sizing, lifecycle_decision
        
        RULE: Copilot NEVER modifies decisions, ONLY explains
        """
        if self.mode == "SILENT":
            return {
                "status": "SILENT",
                "message": "Silence mode active - no explanations",
                "timestamp": datetime.now().isoformat(),
                "phase_6": {"component": "TraderCopilot", "mode": "SILENT"}
            }
        
        try:
            # Extract components from decision payload
            structure = decision_payload.get("structure_decision", {})
            risk = decision_payload.get("risk_sizing", {})
            lifecycle = decision_payload.get("lifecycle_decision", {})
            context = decision_payload.get("context", {})
            
            # Create explanation packet
            explanation_packet = {
                "summary": self._generate_summary(structure, risk, lifecycle),
                "reasoning": self._extract_reasoning(structure, context),
                "risk_notes": self._explain_risk(risk),
                "confidence": decision_payload.get("confidence", 0.5),
                "market_context": self._describe_market_context(context),
                "timestamp": datetime.now().isoformat()
            }
            
            # Enhance with Groq if available and allowed
            if (self.groq_live_reasoner and 
                self.silence_controller and 
                self.silence_controller.can_explain_decision().get("can_explain", True)):
                
                enhanced = self.groq_live_reasoner.explain_trade(explanation_packet)
                explanation_packet["enhanced_explanation"] = enhanced
                explanation_packet["explanation_source"] = "GROQ_ENHANCED"
            else:
                explanation_packet["explanation_source"] = "BASIC"
            
            # Store in history
            self._store_explanation(explanation_packet)
            
            # Add Phase-6 metadata
            explanation_packet["phase_6"] = {
                "component": "TraderCopilot",
                "version": "6.1",
                "mode": self.mode,
                "explains_only": True,
                "never_trades": True
            }
            
            logger.info(f"🔗 Copilot explained decision: {explanation_packet['summary'][:50]}...")
            return explanation_packet
            
        except Exception as e:
            logger.error(f"❌ Error explaining decision: {e}")
            return {
                "status": "ERROR",
                "error": str(e),
                "timestamp": datetime.now().isoformat(),
                "phase_6": {"component": "TraderCopilot", "error": True}
            }
    
    def explain_why_not(self, context: Dict[str, Any], rejected_reason: str) -> Dict[str, Any]:
        """
        PHASE-6.3: Explain why NOT to trade
        Critical for trader understanding
        """
        explanation = {
            "action": "NO_TRADE",
            "reason": rejected_reason,
            "explanation": self._explain_rejection(rejected_reason, context),
            "timestamp": datetime.now().isoformat(),
            "suggested_actions": self._suggest_alternatives(context),
            "phase_6": {
                "component": "ExplainabilityEngine",
                "explanation_type": "WHY_NOT_TRADE"
            }
        }
        
        # Enhance with Groq if available
        if self.groq_live_reasoner:
            groq_explanation = self.groq_live_reasoner.explain_why_not(
                rejected_reason, 
                context
            )
            explanation["groq_enhanced"] = groq_explanation
        
        return explanation
    
    def discuss_strategy(self, strategy_topic: str, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        PHASE-6.1: Strategy discussion (only when allowed)
        """
        # Check if discussion is allowed
        if (self.silence_controller and 
            not self.silence_controller.can_explain_decision().get("can_suggest_changes", True)):
            return {
                "status": "BLOCKED",
                "reason": "Strategy changes not allowed during execution",
                "suggested_time": "After market hours or during discussion mode"
            }
        
        discussion = {
            "topic": strategy_topic,
            "context_summary": self._summarize_context(context),
            "analysis": self._analyze_strategy_topic(strategy_topic, context),
            "timestamp": datetime.now().isoformat(),
            "mode": "DISCUSSION",
            "phase_6": {"component": "TraderCopilot", "mode": "DISCUSSION"}
        }
        
        return discussion
    
    def set_mode(self, mode: str) -> bool:
        """
        Set copilot mode
        """
        valid_modes = ["EXPLAIN", "DISCUSS", "SILENT", "REVIEW"]
        if mode in valid_modes:
            self.mode = mode
            logger.info(f"🔗 Copilot mode changed to: {mode}")
            return True
        return False
    
    def get_explanation_history(self, limit: int = 10) -> List[Dict[str, Any]]:
        """
        Get recent explanations for trader review
        """
        return self.explanation_history[-limit:] if self.explanation_history else []
    
    def clear_history(self):
        """Clear explanation history"""
        self.explanation_history = []
        logger.info("🔗 Copilot history cleared")
    
    def get_status(self) -> Dict[str, Any]:
        """
        Get copilot status
        """
        return {
            "mode": self.mode,
            "history_count": len(self.explanation_history),
            "components_available": {
                "silence_controller": self.silence_controller is not None,
                "groq_reasoner": self.groq_live_reasoner is not None,
                "chatgpt_planner": self.chatgpt_planner is not None,
                "intent_router": self.router is not None
            },
            "phase_6": {
                "component": "TraderCopilot",
                "version": "6.1",
                "responsibility": "Explain only, never trade"
            }
        }
    
    # 🔹 PHASE-6.1: PRIVATE HELPER METHODS
    
    def _generate_summary(self, structure: Dict, risk: Dict, lifecycle: Dict) -> str:
        """Generate decision summary"""
        instrument = structure.get("instrument", "Unknown")
        strategy = structure.get("strategy", "Unknown")
        direction = structure.get("direction", "NEUTRAL")
        
        if lifecycle.get("status") == "ACTIVE":
            return f"Managing {instrument} position - {lifecycle.get('action', 'Monitoring')}"
        
        if risk.get("status") == "BLOCKED":
            return f"Blocked: {risk.get('reason', 'Risk limit exceeded')}"
        
        return f"{direction} {strategy} in {instrument} - Risk controlled"
    
    def _extract_reasoning(self, structure: Dict, context: Dict) -> str:
        """Extract reasoning from structure decision"""
        reasoning = structure.get("reasoning", "")
        if reasoning:
            return reasoning
        
        # Generate reasoning from context
        market_state = context.get("market_state", "NEUTRAL")
        volatility = context.get("volatility", "MEDIUM")
        
        return f"Market: {market_state}, Volatility: {volatility}"
    
    def _explain_risk(self, risk: Dict) -> str:
        """Explain risk calculations"""
        if not risk:
            return "Risk not calculated"
        
        lot_size = risk.get("lot_size", 0)
        max_loss = risk.get("max_loss", 0)
        risk_percent = risk.get("risk_percentage", 0)
        
        return f"Lot size: {lot_size}, Max loss: ₹{max_loss:,.0f}, Risk: {risk_percent:.1f}% of capital"
    
    def _describe_market_context(self, context: Dict) -> str:
        """Describe market context"""
        market_state = context.get("market_state", "UNKNOWN")
        volatility = context.get("volatility", "MEDIUM")
        time_to_expiry = context.get("days_to_expiry", 0)
        
        return f"{market_state} market, {volatility} volatility, {time_to_expiry} days to expiry"
    
    def _explain_rejection(self, reason: str, context: Dict) -> str:
        """Explain why trade was rejected"""
        explanations = {
            "RISK_LIMIT_EXCEEDED": "Risk exceeds 2% per trade limit",
            "CAPITAL_INSUFFICIENT": "Insufficient capital for position size",
            "SAFETY_GATE_BLOCKED": "Safety rules prevented execution",
            "LIFECYCLE_ACTIVE": "Managing existing positions - no new trades",
            "MARKET_CONDITIONS": f"Market conditions not favorable: {context.get('market_state', 'UNKNOWN')}",
            "NO_EDGE_DETECTED": "No statistical edge detected in analysis",
            "SILENCE_MODE": "System in silence mode - execution only"
        }
        
        return explanations.get(reason, f"Trade rejected: {reason}")
    
    def _suggest_alternatives(self, context: Dict) -> List[str]:
        """Suggest alternative actions"""
        alternatives = []
        
        if context.get("market_state") == "RANGING":
            alternatives.append("Consider Iron Condor for range-bound market")
        
        if context.get("volatility") == "HIGH":
            alternatives.append("Consider Straddle/Strangle for high volatility")
        
        if context.get("days_to_expiry", 7) <= 3:
            alternatives.append("Consider calendar spread for theta decay")
        
        if not alternatives:
            alternatives.append("Wait for better market conditions")
        
        return alternatives
    
    def _summarize_context(self, context: Dict) -> str:
        """Summarize market context"""
        spot = context.get("spot", 0)
        iv = context.get("iv", 0)
        trend = context.get("trend_strength", 0)
        
        return f"Spot: {spot:,.0f}, IV: {iv:.1%}, Trend: {trend:+.2f}"
    
    def _analyze_strategy_topic(self, topic: str, context: Dict) -> str:
        """Analyze strategy topic"""
        if "iron condor" in topic.lower():
            return "Iron Condor: Best for range-bound markets with high IV"
        elif "straddle" in topic.lower():
            return "Straddle: Best for high volatility events"
        elif "calendar" in topic.lower():
            return "Calendar Spread: Capitalizes on time decay differences"
        else:
            return f"Analysis of {topic} based on current market conditions"
    
    def _store_explanation(self, explanation: Dict):
        """Store explanation in history"""
        self.explanation_history.append(explanation)
        if len(self.explanation_history) > self.max_history:
            self.explanation_history.pop(0)


# Factory function for PHASE-6.1
def create_trader_copilot(program_ai=None, silence_controller=None, 
                         groq_live_reasoner=None, chatgpt_planner=None) -> TraderCopilot:
    """
    Create and initialize Phase-6.1 Trader Copilot
    """
    return TraderCopilot(
        program_ai=program_ai,
        silence_controller=silence_controller,
        groq_live_reasoner=groq_live_reasoner,
        chatgpt_planner=chatgpt_planner
    )


# Mock classes for testing (if actual imports fail)
class MockGroqLiveReasoner:
    def explain_trade(self, explanation_packet):
        return f"Groq enhanced: {explanation_packet.get('summary', 'No summary')}"
    
    def explain_why_not(self, reason, context):
        return f"Groq explains why not: {reason}"

class MockChatGPTPlanner:
    def pre_market(self, context):
        return {"plan": "Mock pre-market plan"}
    
    def post_market(self, trade_log):
        return {"review": "Mock post-market review"}


# Test function for PHASE-6.1
def test_phase_6_1():
    """Test Phase-6.1 Trader Copilot"""
    print("\n" + "="*60)
    print("🧪 TESTING PHASE-6.1: TRADER COPILOT")
    print("="*60)
    
    # Create mock components
    mock_groq = MockGroqLiveReasoner()
    mock_chatgpt = MockChatGPTPlanner()
    
    # Create copilot
    copilot = create_trader_copilot(
        program_ai="MockAI",
        groq_live_reasoner=mock_groq,
        chatgpt_planner=mock_chatgpt
    )
    
    # Test 1: Get status
    status = copilot.get_status()
    print(f"\n1️⃣ COPILOT STATUS:")
    print(f"   Mode: {status['mode']}")
    print(f"   Phase-6: {status['phase_6']['component']} v{status['phase_6']['version']}")
    
    # Test 2: Explain decision
    decision_payload = {
        "structure_decision": {
            "instrument": "NIFTY",
            "strategy": "Bull Call Spread",
            "direction": "BULLISH",
            "reasoning": "Trend breakout with support"
        },
        "risk_sizing": {
            "lot_size": 2,
            "max_loss": 2500,
            "risk_percentage": 2.0
        },
        "lifecycle_decision": {"status": "NEW"},
        "confidence": 0.75,
        "context": {
            "market_state": "TRENDING",
            "volatility": "MEDIUM",
            "spot": 18250,
            "iv": 0.18
        }
    }
    
    explanation = copilot.explain_decision(decision_payload)
    print(f"\n2️⃣ EXPLAIN DECISION:")
    print(f"   Summary: {explanation.get('summary', 'No summary')}")
    print(f"   Risk notes: {explanation.get('risk_notes', 'No risk notes')}")
    print(f"   Source: {explanation.get('explanation_source', 'Unknown')}")
    
    # Test 3: Explain why not
    why_not = copilot.explain_why_not(
        context={"market_state": "RANGING", "volatility": "LOW"},
        rejected_reason="NO_EDGE_DETECTED"
    )
    print(f"\n3️⃣ EXPLAIN WHY NOT:")
    print(f"   Reason: {why_not.get('reason', 'No reason')}")
    print(f"   Explanation: {why_not.get('explanation', 'No explanation')}")
    
    # Test 4: Get history
    history = copilot.get_explanation_history()
    print(f"\n4️⃣ EXPLANATION HISTORY:")
    print(f"   Count: {len(history)} explanations stored")
    
    # Test 5: Phase-6 metadata
    print(f"\n5️⃣ PHASE-6 METADATA:")
    for key, value in explanation.get("phase_6", {}).items():
        print(f"   {key}: {value}")
    
    print("\n" + "="*60)
    print("✅ PHASE-6.1 TEST COMPLETE")
    print("="*60)
    
    return copilot


if __name__ == "__main__":
    test_phase_6_1()