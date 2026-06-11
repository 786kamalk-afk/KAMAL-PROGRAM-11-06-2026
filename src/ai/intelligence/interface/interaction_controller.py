"""
PHASE-6.3: INTERACTION CONTROLLER
Bridge between AI decisions and human interface
Explainability Engine (Why trade / Why not)
"""

from typing import Dict, Any, Optional, Tuple
from datetime import datetime
import logging

logger = logging.getLogger(__name__)


class InteractionController:
    """
    PHASE-6.3: Interaction Controller Master
    Controls VOICE + TEXT interaction with HARD RULES
    
    🔑 RESPONSIBILITY:
    - Enforces discipline in LIVE market
    - Manages explainability requests
    - Bridges AI decisions ↔ Human understanding
    - Respects Silence Mode
    """
    
    def __init__(self, silence_controller=None, trader_copilot=None):
        """
        Initialize with Phase-6 components
        """
        # Import with fallback
        try:
            from ai.intelligence.live.mode_governor import AIModeGovernor
            from ai.intelligence.voice.intent_classifier import IntentClassifier
            self.mode_governor = AIModeGovernor()
            self.intent_classifier = IntentClassifier()
        except ImportError:
            self.mode_governor = None
            self.intent_classifier = None
            logger.warning("ModeGovernor or IntentClassifier not available")
        
        # Phase-6 components
        self.silence_controller = silence_controller
        self.trader_copilot = trader_copilot
        
        # Interaction state
        self.interaction_history = []
        self.max_history = 100
        self.active_explanations = {}
        
        # HARD RULES
        self.hard_rules = {
            "NO_CHAT_DURING_EXECUTION": True,
            "NO_VOICE_DURING_SILENCE": True,
            "EXPLANATIONS_ONLY_WHEN_ALLOWED": True,
            "NO_STRATEGY_CHANGES_MID_TRADE": True,
            "CAPITAL_PROTECTION_FIRST": True
        }
        
        logger.info("🔗 PHASE-6.3: InteractionController initialized")
    
    def process_input(self, *, input_type: str, content: str, context: dict) -> Dict[str, Any]:
        """
        PHASE-6.3: Process trader input with HARD RULES
        
        input_type: VOICE / TEXT / TOUCH
        Returns: Allowed status with detailed permissions
        """
        # Get current mode
        if self.mode_governor:
            mode = self.mode_governor.decide_mode(context.get("now", datetime.now()))
        else:
            mode = context.get("mode", "RESEARCH")
        
        # Classify intent
        if self.intent_classifier:
            intent = self.intent_classifier.classify(content)
        else:
            intent = self._classify_intent_basic(content)
        
        # 🔒 HARD RULE CHECK 1: Silence Mode
        if self.silence_controller and not self.silence_controller.can_chat():
            return {
                "allowed": False,
                "mode": mode,
                "intent": intent,
                "reason": "SILENCE_MODE_ACTIVE",
                "detailed_reason": "AI is in execution mode - no discussions allowed",
                "suggested_action": "Wait for execution to complete or disable silence mode",
                "input_type": input_type,
                "content_preview": content[:50] + "..." if len(content) > 50 else content,
                "timestamp": datetime.now().isoformat(),
                "phase_6": {
                    "component": "InteractionController",
                    "rule_violated": "NO_CHAT_DURING_EXECUTION",
                    "blocked": True
                }
            }
        
        # 🔒 HARD RULE CHECK 2: LIVE Market restrictions
        if mode == "LIVE" and intent not in ("CONFIRM", "STATUS", "WARNING", "EMERGENCY"):
            return {
                "allowed": False,
                "mode": mode,
                "intent": intent,
                "reason": "LIVE_MARKET_RESTRICTION",
                "detailed_reason": "LIVE market: long discussions blocked for execution purity",
                "allowed_intents": ["CONFIRM", "STATUS", "WARNING", "EMERGENCY"],
                "input_type": input_type,
                "timestamp": datetime.now().isoformat(),
                "phase_6": {
                    "component": "InteractionController",
                    "rule_violated": "LIVE_MARKET_NO_DISCUSSION",
                    "blocked": True
                }
            }
        
        # 🔒 HARD RULE CHECK 3: Voice during silence
        if (input_type == "VOICE" and 
            self.silence_controller and 
            not self.silence_controller.can_voice()):
            return {
                "allowed": False,
                "mode": mode,
                "intent": intent,
                "reason": "VOICE_BLOCKED",
                "detailed_reason": "Voice responses blocked in current mode",
                "suggested_action": "Use text input or change to discussion mode",
                "timestamp": datetime.now().isoformat(),
                "phase_6": {
                    "component": "InteractionController",
                    "rule_violated": "NO_VOICE_DURING_SILENCE",
                    "blocked": True
                }
            }
        
        # Input allowed - process based on intent
        self._log_interaction(input_type, content, intent, mode, allowed=True)
        
        # Handle specific intents
        response = self._handle_intent(intent, content, context, mode, input_type)
        
        return {
            "allowed": True,
            "mode": mode,
            "input_type": input_type,
            "intent": intent,
            "content": content,
            "response": response,
            "permissions": {
                "can_explain": self._can_explain(intent, mode),
                "can_suggest_changes": self._can_suggest_changes(intent, mode),
                "can_execute": intent == "EXECUTE" and mode == "LIVE",
                "can_research": intent == "RESEARCH" and mode != "LIVE",
                "can_review": intent == "REVIEW"
            },
            "timestamp": datetime.now().isoformat(),
            "phase_6": {
                "component": "InteractionController",
                "status": "ALLOWED",
                "hard_rules_applied": list(self.hard_rules.keys())
            }
        }
    
    def explain_if_requested(self, decision: Dict[str, Any], 
                           explanation_type: str = "AUTO") -> Optional[Dict[str, Any]]:
        """
        PHASE-6.3: Explainability Engine
        Provides explanations ONLY when allowed
        
        Returns: Explanation dict or None if not allowed
        """
        # Check if explanation is allowed
        if not self._can_provide_explanation(decision, explanation_type):
            logger.debug(f"Explanation not allowed for {explanation_type}")
            return None
        
        # Get explanation from copilot if available
        if self.trader_copilot:
            try:
                explanation = self.trader_copilot.explain_decision(decision)
                
                # Add interaction metadata
                explanation["interaction_metadata"] = {
                    "provided_by": "TraderCopilot",
                    "explanation_type": explanation_type,
                    "decision_id": decision.get("decision_id", "unknown"),
                    "timestamp": datetime.now().isoformat()
                }
                
                # Store in active explanations
                exp_id = f"exp_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
                self.active_explanations[exp_id] = {
                    "explanation": explanation,
                    "decision": decision,
                    "timestamp": datetime.now().isoformat()
                }
                
                # Clean old explanations
                self._cleanup_explanations()
                
                logger.info(f"🔗 Explanation provided: {explanation_type}")
                return explanation
                
            except Exception as e:
                logger.error(f"❌ Error getting explanation: {e}")
        
        # Fallback basic explanation
        return self._create_basic_explanation(decision, explanation_type)
    
    def explain_why_not(self, context: Dict[str, Any], 
                       rejected_reason: str) -> Dict[str, Any]:
        """
        PHASE-6.3: Explain why trade was NOT taken
        Critical for trader understanding
        """
        if self.trader_copilot:
            return self.trader_copilot.explain_why_not(context, rejected_reason)
        
        # Fallback explanation
        return {
            "action": "NO_TRADE",
            "reason": rejected_reason,
            "explanation": f"Trade rejected: {rejected_reason}",
            "context_summary": self._summarize_context(context),
            "timestamp": datetime.now().isoformat(),
            "phase_6": {
                "component": "InteractionController",
                "explanation_type": "WHY_NOT_TRADE",
                "source": "FALLBACK"
            }
        }
    
    def get_explanation(self, explanation_id: str) -> Optional[Dict[str, Any]]:
        """
        Get stored explanation by ID
        """
        return self.active_explanations.get(explanation_id)
    
    def clear_explanations(self):
        """Clear all stored explanations"""
        self.active_explanations.clear()
        logger.info("🔗 All explanations cleared")
    
    def get_interaction_history(self, limit: int = 20) -> list:
        """
        Get interaction history for review
        """
        return self.interaction_history[-limit:] if self.interaction_history else []
    
    def get_status(self) -> Dict[str, Any]:
        """
        Get controller status
        """
        return {
            "components": {
                "mode_governor": self.mode_governor is not None,
                "intent_classifier": self.intent_classifier is not None,
                "silence_controller": self.silence_controller is not None,
                "trader_copilot": self.trader_copilot is not None
            },
            "stats": {
                "interaction_history": len(self.interaction_history),
                "active_explanations": len(self.active_explanations),
                "hard_rules_active": len([r for r in self.hard_rules.values() if r])
            },
            "hard_rules": self.hard_rules,
            "phase_6": {
                "component": "InteractionController",
                "version": "6.3",
                "responsibility": "Explainability Engine"
            }
        }
    
    # 🔹 PHASE-6.3: PRIVATE METHODS
    
    def _handle_intent(self, intent: str, content: str, context: dict, 
                      mode: str, input_type: str) -> Optional[Dict[str, Any]]:
        """
        Handle specific intents with appropriate responses
        """
        # Intent handling stubs (would call actual modules)
        if intent == "EXECUTE":
            # execution_blocked() would be called here
            return {"action": "EXECUTE_REQUESTED", "status": "PROCESSING"}
        
        elif intent == "RESEARCH":
            # chat_engine.respond(query) would be called here
            return {"action": "RESEARCH_REQUESTED", "query": content}
        
        elif intent == "REVIEW":
            # explain_agent.explain(trade_id) would be called here
            trade_id = self._extract_trade_id(content)
            return {"action": "REVIEW_REQUESTED", "trade_id": trade_id}
        
        elif intent == "EXPLAIN":
            # Request explanation for current decision
            return {"action": "EXPLANATION_REQUESTED", "topic": content}
        
        elif intent == "STATUS":
            return {"action": "STATUS_REQUESTED", "mode": mode}
        
        elif intent == "CONFIRM":
            return {"action": "CONFIRMATION_REQUESTED", "content": content}
        
        elif intent == "EMERGENCY":
            return {"action": "EMERGENCY_HANDLED", "priority": "HIGH"}
        
        return None
    
    def _can_explain(self, intent: str, mode: str) -> bool:
        """
        Check if explanation is allowed
        """
        if not self.silence_controller:
            return True
        
        # Check silence controller permissions
        perms = self.silence_controller.can_explain_decision()
        return perms.get("can_explain", True)
    
    def _can_suggest_changes(self, intent: str, mode: str) -> bool:
        """
        Check if strategy changes can be suggested
        """
        if not self.silence_controller:
            return mode != "LIVE"
        
        # Check silence controller permissions
        perms = self.silence_controller.can_explain_decision()
        return perms.get("can_suggest_changes", mode != "LIVE")
    
    def _can_provide_explanation(self, decision: Dict, explanation_type: str) -> bool:
        """
        Check if explanation can be provided
        """
        # Check silence mode
        if self.silence_controller and not self.silence_controller.can_explain_decision().get("can_explain", True):
            return False
        
        # Check decision type
        decision_status = decision.get("status", "")
        if decision_status == "EXECUTING" and explanation_type == "DETAILED":
            return False  # No detailed explanations during execution
        
        return True
    
    def _create_basic_explanation(self, decision: Dict, explanation_type: str) -> Dict[str, Any]:
        """
        Create basic explanation when copilot not available
        """
        return {
            "summary": decision.get("summary", "Decision made"),
            "reasoning": decision.get("reasoning", "Based on market analysis"),
            "confidence": decision.get("confidence", 0.5),
            "timestamp": datetime.now().isoformat(),
            "explanation_type": explanation_type,
            "source": "InteractionController_Fallback",
            "phase_6": {
                "component": "InteractionController",
                "fallback": True
            }
        }
    
    def _classify_intent_basic(self, content: str) -> str:
        """
        Basic intent classification fallback
        """
        content_lower = content.lower()
        
        if any(word in content_lower for word in ["execute", "trade", "buy", "sell", "order"]):
            return "EXECUTE"
        elif any(word in content_lower for word in ["research", "analyze", "study", "learn"]):
            return "RESEARCH"
        elif any(word in content_lower for word in ["review", "explain", "why", "reason"]):
            return "REVIEW"
        elif any(word in content_lower for word in ["status", "how", "what", "where"]):
            return "STATUS"
        elif any(word in content_lower for word in ["confirm", "yes", "no", "ok"]):
            return "CONFIRM"
        elif any(word in content_lower for word in ["emergency", "stop", "cancel", "help"]):
            return "EMERGENCY"
        
        return "GENERAL"
    
    def _extract_trade_id(self, content: str) -> str:
        """
        Extract trade ID from content (basic)
        """
        # Simple extraction - would be more sophisticated
        words = content.split()
        for word in words:
            if word.startswith("TRADE_") or word.startswith("T"):
                return word
        return "UNKNOWN"
    
    def _summarize_context(self, context: Dict) -> str:
        """
        Summarize market context
        """
        spot = context.get("spot", 0)
        market_state = context.get("market_state", "UNKNOWN")
        return f"Spot: {spot:,.0f}, Market: {market_state}"
    
    def _log_interaction(self, input_type: str, content: str, intent: str, 
                        mode: str, allowed: bool):
        """
        Log interaction for history
        """
        log_entry = {
            "timestamp": datetime.now().isoformat(),
            "input_type": input_type,
            "content_preview": content[:100] + "..." if len(content) > 100 else content,
            "intent": intent,
            "mode": mode,
            "allowed": allowed,
            "phase_6": True
        }
        
        self.interaction_history.append(log_entry)
        if len(self.interaction_history) > self.max_history:
            self.interaction_history.pop(0)
    
    def _cleanup_explanations(self):
        """
        Clean up old explanations
        """
        current_time = datetime.now()
        expired_ids = []
        
        for exp_id, exp_data in self.active_explanations.items():
            exp_time = datetime.fromisoformat(exp_data["timestamp"])
            age_hours = (current_time - exp_time).total_seconds() / 3600
            
            if age_hours > 24:  # Keep for 24 hours
                expired_ids.append(exp_id)
        
        for exp_id in expired_ids:
            del self.active_explanations[exp_id]
        
        if expired_ids:
            logger.debug(f"Cleaned up {len(expired_ids)} expired explanations")


# Factory function for PHASE-6.3
def create_interaction_controller(silence_controller=None, 
                                 trader_copilot=None) -> InteractionController:
    """
    Create and initialize Phase-6.3 Interaction Controller
    """
    return InteractionController(
        silence_controller=silence_controller,
        trader_copilot=trader_copilot
    )


# Test function for PHASE-6.3
def test_phase_6_3():
    """Test Phase-6.3 Interaction Controller"""
    print("\n" + "="*60)
    print("🧪 TESTING PHASE-6.3: INTERACTION CONTROLLER")
    print("="*60)
    
    # Create mock silence controller
    class MockSilenceController:
        def can_chat(self):
            return True
        def can_voice(self):
            return True
        def can_explain_decision(self):
            return {"can_explain": True, "can_suggest_changes": True}
    
    # Create mock trader copilot
    class MockTraderCopilot:
        def explain_decision(self, decision):
            return {"summary": "Mock explanation", "source": "Mock"}
        def explain_why_not(self, context, reason):
            return {"reason": reason, "explanation": "Mock why not"}
    
    # Create controller
    controller = create_interaction_controller(
        silence_controller=MockSilenceController(),
        trader_copilot=MockTraderCopilot()
    )
    
    # Test 1: Allowed input
    print("\n1️⃣ TEST ALLOWED INPUT:")
    result = controller.process_input(
        input_type="TEXT",
        content="What's the market status?",
        context={"mode": "RESEARCH", "now": datetime.now()}
    )
    print(f"   Allowed: {result['allowed']}")
    print(f"   Intent: {result['intent']}")
    print(f"   Mode: {result['mode']}")
    
    # Test 2: Explain decision
    print("\n2️⃣ TEST EXPLAIN DECISION:")
    decision = {
        "status": "ATTACK_APPROVED",
        "summary": "Bull Call Spread in NIFTY",
        "reasoning": "Trend breakout with support",
        "confidence": 0.75,
        "decision_id": "DEC_123"
    }
    explanation = controller.explain_if_requested(decision, "TRADE")
    if explanation:
        print(f"   Explanation provided: {explanation.get('summary', 'No summary')}")
        print(f"   Source: {explanation.get('source', 'Unknown')}")
    
    # Test 3: Explain why not
    print("\n3️⃣ TEST EXPLAIN WHY NOT:")
    why_not = controller.explain_why_not(
        context={"spot": 18250, "market_state": "RANGING"},
        rejected_reason="NO_EDGE_DETECTED"
    )
    print(f"   Reason: {why_not.get('reason', 'No reason')}")
    print(f"   Explanation: {why_not.get('explanation', 'No explanation')}")
    
    # Test 4: Get status
    print("\n4️⃣ CONTROLLER STATUS:")
    status = controller.get_status()
    print(f"   Phase-6: {status['phase_6']['component']} v{status['phase_6']['version']}")
    print(f"   Hard rules active: {status['stats']['hard_rules_active']}")
    
    # Test 5: Interaction history
    history = controller.get_interaction_history()
    print(f"\n5️⃣ INTERACTION HISTORY:")
    print(f"   Count: {len(history)} interactions logged")
    
    print("\n" + "="*60)
    print("✅ PHASE-6.3 TEST COMPLETE")
    print("="*60)
    
    return controller


if __name__ == "__main__":
    test_phase_6_3()