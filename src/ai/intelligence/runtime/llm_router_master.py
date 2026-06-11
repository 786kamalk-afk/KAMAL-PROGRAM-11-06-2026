from datetime import datetime
import logging

logger = logging.getLogger(__name__)

class LLMRouter:
    """
    MASTER LLM ROUTER
    ------------------
    Decides which LLM should respond.
    No trading logic.
    No execution.
    No intelligence mutation.
    """

    def __init__(
        self,
        groq_client,
        chatgpt_client,
        intent_classifier,
        decision_governor=None
    ):
        self.groq = groq_client
        self.chatgpt = chatgpt_client
        self.intent_classifier = intent_classifier
        self.decision_governor = decision_governor
        self.version = "LLM_ROUTER_MASTER_v1.0"
        
        # Statistics tracking
        self.stats = {
            "total_requests": 0,
            "groq_requests": 0,
            "chatgpt_requests": 0,
            "blocked_requests": 0,
            "intent_counts": {},
            "mode_counts": {}
        }
        
        # Request log
        self.request_log = []
        self.max_log_size = 1000
        
        logger.info(f"✅ LLM Router initialized v{self.version}")

    # =====================================================
    def route(self, request: dict) -> dict:
        """
        request expects:
        {
            "text": str,
            "mode": "LIVE" | "PRE_MARKET" | "AFTER_MARKET" | "RESEARCH",
            "context": dict
        }
        """
        # Update stats
        self.stats["total_requests"] += 1
        
        text = request.get("text", "")
        mode = request.get("mode", "RESEARCH")
        context = request.get("context", {})

        intent = self.intent_classifier.classify(text)
        
        # Update intent and mode counts
        self.stats["intent_counts"][intent] = self.stats["intent_counts"].get(intent, 0) + 1
        self.stats["mode_counts"][mode] = self.stats["mode_counts"].get(mode, 0) + 1

        # Log the request
        self._log_request(request, intent)

        # -------------------------------
        # GOVERNOR CHECK (OPTIONAL)
        # -------------------------------
        if self.decision_governor:
            allowed = self.decision_governor.allow_llm(intent, mode, context)
            if not allowed:
                self.stats["blocked_requests"] += 1
                logger.warning(f"🚫 LLM request blocked: intent={intent}, mode={mode}")
                return self._blocked_response(intent, mode)

        # -------------------------------
        # ROUTING RULES (LOCKED)
        # -------------------------------
        if mode == "LIVE":
            self.stats["groq_requests"] += 1
            return self._call_groq(text, context, intent, reason="LIVE_MARKET")

        if mode == "PRE_MARKET":
            self.stats["chatgpt_requests"] += 1
            return self._call_chatgpt(text, context, intent, reason="PRE_MARKET_PLANNING")

        if mode == "AFTER_MARKET":
            self.stats["chatgpt_requests"] += 1
            return self._call_chatgpt(text, context, intent, reason="POST_MARKET_REVIEW")

        # -------------------------------
        # INTENT BASED FALLBACK
        # -------------------------------
        if intent in ["EXPLAIN_EDGE", "WHY_TRADE", "FAST_CLARIFICATION"]:
            self.stats["groq_requests"] += 1
            return self._call_groq(text, context, intent, reason="FAST_REASONING")

        if intent in ["STRATEGY_DISCUSSION", "PLANNING", "LEARNING"]:
            self.stats["chatgpt_requests"] += 1
            return self._call_chatgpt(text, context, intent, reason="DEEP_DISCUSSION")

        # -------------------------------
        # DEFAULT SAFE ROUTE
        # -------------------------------
        self.stats["chatgpt_requests"] += 1
        return self._call_chatgpt(text, context, intent, reason="DEFAULT_RESEARCH")

    # =====================================================
    def _call_groq(self, text, context, intent, reason):
        """
        Lightning fast reasoning (live market)
        """
        logger.debug(f"📡 Routing to GROQ: intent={intent}, reason={reason}")
        
        try:
            response = self.groq.ask(
                prompt=text,
                context=context
            )
            
            return {
                "success": True,
                "llm": "GROQ",
                "reason": reason,
                "intent": intent,
                "response": response,
                "timestamp": datetime.now().isoformat(),
                "router_version": self.version,
                "latency_ms": response.get("latency_ms", 0) if isinstance(response, dict) else 0
            }
            
        except Exception as e:
            logger.error(f"❌ GROQ call failed: {e}")
            # Fallback to ChatGPT
            return self._fallback_to_chatgpt(text, context, intent, reason, f"GROQ_ERROR: {str(e)}")

    # =====================================================
    def _call_chatgpt(self, text, context, intent, reason):
        """
        Deep thinking, planning, review
        """
        logger.debug(f"📡 Routing to ChatGPT: intent={intent}, reason={reason}")
        
        try:
            response = self.chatgpt.ask(
                prompt=text,
                context=context
            )
            
            return {
                "success": True,
                "llm": "CHATGPT",
                "reason": reason,
                "intent": intent,
                "response": response,
                "timestamp": datetime.now().isoformat(),
                "router_version": self.version
            }
            
        except Exception as e:
            logger.error(f"❌ ChatGPT call failed: {e}")
            # Fallback to Groq
            return self._fallback_to_groq(text, context, intent, reason, f"CHATGPT_ERROR: {str(e)}")

    # =====================================================
    def _fallback_to_chatgpt(self, text, context, intent, original_reason, error_msg):
        """Fallback to ChatGPT when Groq fails"""
        logger.warning(f"⚠️ Falling back to ChatGPT: {error_msg}")
        
        try:
            response = self.chatgpt.ask(
                prompt=f"{text} [Note: GROQ failed: {error_msg}]",
                context=context
            )
            
            return {
                "success": True,
                "llm": "CHATGPT",
                "reason": f"FALLBACK_{original_reason}",
                "intent": intent,
                "response": response,
                "original_error": error_msg,
                "timestamp": datetime.now().isoformat(),
                "router_version": self.version
            }
            
        except Exception as e:
            logger.error(f"❌ Both LLMs failed: {e}")
            return self._error_response(intent, f"Both LLMs failed: {str(e)}")

    # =====================================================
    def _fallback_to_groq(self, text, context, intent, original_reason, error_msg):
        """Fallback to Groq when ChatGPT fails"""
        logger.warning(f"⚠️ Falling back to GROQ: {error_msg}")
        
        try:
            response = self.groq.ask(
                prompt=f"{text} [Note: ChatGPT failed: {error_msg}]",
                context=context
            )
            
            return {
                "success": True,
                "llm": "GROQ",
                "reason": f"FALLBACK_{original_reason}",
                "intent": intent,
                "response": response,
                "original_error": error_msg,
                "timestamp": datetime.now().isoformat(),
                "router_version": self.version
            }
            
        except Exception as e:
            logger.error(f"❌ Both LLMs failed: {e}")
            return self._error_response(intent, f"Both LLMs failed: {str(e)}")

    # =====================================================
    def _blocked_response(self, intent, mode):
        """
        Governor blocked LLM interaction
        """
        return {
            "success": False,
            "llm": "BLOCKED",
            "reason": "DECISION_GOVERNOR_BLOCK",
            "intent": intent,
            "mode": mode,
            "response": "LLM interaction blocked by safety governor.",
            "timestamp": datetime.now().isoformat(),
            "router_version": self.version
        }

    # =====================================================
    def _error_response(self, intent, error_msg):
        """Error response when all LLMs fail"""
        return {
            "success": False,
            "llm": "ERROR",
            "reason": "ALL_LLMS_FAILED",
            "intent": intent,
            "response": f"System error: {error_msg}",
            "timestamp": datetime.now().isoformat(),
            "router_version": self.version
        }

    # =====================================================
    def _log_request(self, request, intent):
        """Log the request"""
        log_entry = {
            "timestamp": datetime.now().isoformat(),
            "text_preview": request.get("text", "")[:100],
            "mode": request.get("mode", "UNKNOWN"),
            "intent": intent,
            "context_keys": list(request.get("context", {}).keys())
        }
        
        self.request_log.append(log_entry)
        
        # Limit log size
        if len(self.request_log) > self.max_log_size:
            self.request_log.pop(0)

    # =====================================================
    def get_stats(self):
        """Get routing statistics"""
        return {
            "version": self.version,
            "total_requests": self.stats["total_requests"],
            "groq_requests": self.stats["groq_requests"],
            "chatgpt_requests": self.stats["chatgpt_requests"],
            "blocked_requests": self.stats["blocked_requests"],
            "success_rate": (self.stats["total_requests"] - self.stats["blocked_requests"]) / max(self.stats["total_requests"], 1),
            "intent_distribution": self.stats["intent_counts"],
            "mode_distribution": self.stats["mode_counts"],
            "first_request": self.request_log[0]["timestamp"] if self.request_log else None,
            "last_request": self.request_log[-1]["timestamp"] if self.request_log else None
        }

    # =====================================================
    def clear_stats(self):
        """Clear statistics"""
        self.stats = {
            "total_requests": 0,
            "groq_requests": 0,
            "chatgpt_requests": 0,
            "blocked_requests": 0,
            "intent_counts": {},
            "mode_counts": {}
        }
        self.request_log = []
        logger.info("🧹 LLM Router stats cleared")

    # =====================================================
    def get_recent_requests(self, limit=10):
        """Get recent requests"""
        return self.request_log[-limit:] if self.request_log else []


# =====================================================
# FACTORY FUNCTION
# =====================================================
def create_llm_router(groq_client, chatgpt_client, intent_classifier, decision_governor=None):
    """
    Factory function to create LLM Router
    """
    return LLMRouter(groq_client, chatgpt_client, intent_classifier, decision_governor)


# =====================================================
# TEST FUNCTION
# =====================================================
def test_llm_router():
    """Test the LLM Router"""
    print("\n🧪 TESTING LLM ROUTER")
    print("="*80)
    
    # Mock clients
    class MockGroq:
        def ask(self, prompt, context):
            return {
                "answer": f"GROQ: {prompt[:50]}...",
                "latency_ms": 18,
                "model": "llama-3.1-70b"
            }
    
    class MockChatGPT:
        def ask(self, prompt, context):
            return f"ChatGPT: Analysis of '{prompt[:50]}...' in mode {context.get('mode', 'unknown')}"
    
    class MockIntentClassifier:
        def classify(self, text):
            if "trade" in text.lower():
                return "TRADE_QUERY"
            elif "plan" in text.lower():
                return "PLANNING"
            elif "explain" in text.lower():
                return "EXPLAIN_EDGE"
            else:
                return "GENERAL"
    
    class MockDecisionGovernor:
        def allow_llm(self, intent, mode, context):
            # Block certain intents in LIVE mode
            if mode == "LIVE" and intent == "PLANNING":
                return False
            return True
    
    # Create router
    router = create_llm_router(
        groq_client=MockGroq(),
        chatgpt_client=MockChatGPT(),
        intent_classifier=MockIntentClassifier(),
        decision_governor=MockDecisionGovernor()
    )
    
    # Test cases
    test_cases = [
        {"text": "Should I buy NIFTY CALL now?", "mode": "LIVE", "context": {"spot": 18250}},
        {"text": "Explain iron condor edge", "mode": "LIVE", "context": {"iv": 18.5}},
        {"text": "Plan for tomorrow's expiry", "mode": "PRE_MARKET", "context": {"expiry_day": True}},
        {"text": "Review today's losses", "mode": "AFTER_MARKET", "context": {"trades": []}},
        {"text": "Research about options Greeks", "mode": "RESEARCH", "context": {}},
        # This should be blocked by governor
        {"text": "Plan for next week", "mode": "LIVE", "context": {}}
    ]
    
    for i, test in enumerate(test_cases, 1):
        print(f"\n{i}. Testing: '{test['text'][:30]}...' [{test['mode']}]")
        result = router.route(test)
        
        print(f"   → LLM: {result.get('llm')}")
        print(f"   → Intent: {result.get('intent')}")
        print(f"   → Success: {result.get('success')}")
        if result.get('success'):
            response = result.get('response', {})
            if isinstance(response, dict):
                print(f"   → Response: {response.get('answer', 'No answer')[:50]}...")
            else:
                print(f"   → Response: {str(response)[:50]}...")
    
    # Show stats
    stats = router.get_stats()
    print(f"\n📊 ROUTER STATISTICS:")
    print(f"   Total Requests: {stats['total_requests']}")
    print(f"   GROQ Requests: {stats['groq_requests']}")
    print(f"   ChatGPT Requests: {stats['chatgpt_requests']}")
    print(f"   Blocked Requests: {stats['blocked_requests']}")
    print(f"   Success Rate: {stats['success_rate']:.1%}")
    
    print(f"\n📈 INTENT DISTRIBUTION:")
    for intent, count in stats['intent_distribution'].items():
        print(f"   {intent}: {count}")
    
    print("\n" + "="*80)
    print("✅ LLM ROUTER TEST COMPLETE")
    print("="*80)
    
    return router


# =====================================================
# MAIN EXECUTION
# =====================================================
if __name__ == "__main__":
    # Configure logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    # Run test
    test_llm_router()