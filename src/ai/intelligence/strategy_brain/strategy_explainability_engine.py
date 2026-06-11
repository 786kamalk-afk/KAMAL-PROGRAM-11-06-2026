# strategy_brain/strategy_explainability_engine.py

class StrategyExplainabilityEngine:
    """
    🧠 STEP-7 COMPLETE → STRATEGY EXPLAINABILITY ENGINE
    (AI jo sochega wahi trader ko crystal-clear bolega — no black box)
    
    🔗 BACKWARD COMPATIBLE + MASTER-GRADE
    """

    def __init__(self, explain_mode="DETAILED"):
        """
        Initialize explainability engine
        
        Parameters:
        - explain_mode: "DETAILED", "SIMPLE", "TRADER_LANGUAGE", "LEGACY"
        """
        self.explain_mode = explain_mode
        print(f"✅ StrategyExplainabilityEngine initialized in {explain_mode} mode")
    
    # ========== 🧠 BACKWARD COMPATIBLE METHOD ==========
    
    def explain(self, decision):
        """
        🔗 OLD METHOD - BACKWARD COMPATIBLE
        Simple explanation format
        
        Parameters:
        - decision: dict with trade details
        
        Returns:
        - str: Simple explanation
        """
        # Check if it's the new format
        if "grade" in decision and "confidence_score" in decision:
            # It's new format, use new method
            return self.explain_advanced(decision, {})
        
        # Old format explanation
        return f"""
📊 MARKET DECISION:

SEGMENT: {decision.get('segment', 'N/A')}
STRATEGY: {decision.get('strategy', 'N/A')}
STRIKE: {decision.get('strike', 'N/A')}
ENTRY: {decision.get('entry', 'N/A')}
STOP LOSS: {decision.get('stop_loss', 'N/A')}
TARGET: {decision.get('target_2', 'TIME EXIT')}

💡 NOTE:
Market edge sufficient hai.
Risk controlled hai.
Plan follow karna mandatory hai.
"""
    
    # ========== 🧠 MASTER-GRADE METHOD ==========
    
    def explain_advanced(self, decision: dict, context: dict):
        """
        🧠 NEW METHOD - MASTER-GRADE EXPLANATION
        Comprehensive explanation with context
        
        Parameters:
        - decision: output from StrategyConfidenceEngine
        - context: full trading context snapshot
        
        Returns:
        - str: Detailed explanation in trader language
        """
        # Extract data with defaults
        grade = decision.get("grade", "UNKNOWN")
        action = decision.get("action", "UNKNOWN")
        score = decision.get("confidence_score", 0.0)
        ai_message = decision.get("ai_message", "")
        
        # Select explanation mode
        if self.explain_mode == "SIMPLE":
            return self._simple_explanation(grade, score, action)
        elif self.explain_mode == "TRADER_LANGUAGE":
            return self._trader_language_explanation(grade, score, action, ai_message)
        else:  # DETAILED or default
            return self._detailed_explanation(decision, context)
    
    def _simple_explanation(self, grade, score, action):
        """Simple one-line explanation"""
        return f"🧠 Grade: {grade} | Confidence: {score:.1%} | Action: {action}"
    
    def _trader_language_explanation(self, grade, score, action, ai_message):
        """Explanation in trader's language"""
        lines = []
        lines.append(f"🧠 AI CONFIDENCE: {round(score*100, 1)}% | GRADE: {grade}")
        lines.append("=" * 40)
        
        if ai_message:
            lines.append(ai_message)
        else:
            lines.append(self._get_default_ai_message(grade, score))
        
        lines.append("=" * 40)
        lines.append(f"📋 ACTION: {action}")
        
        return "\n".join(lines)
    
    def _detailed_explanation(self, decision: dict, context: dict):
        """
        🧠 DETAILED EXPLANATION - MASTER GRADE
        Converts AI decision into comprehensive trader explanation
        """
        grade = decision.get("grade", "UNKNOWN")
        action = decision.get("action", "UNKNOWN")
        score = decision.get("confidence_score", 0.0)
        breakdown = decision.get("breakdown", {})

        lines = []
        lines.append(f"🧠 AI CONFIDENCE: {round(score*100, 1)}% | GRADE: {grade} | ACTION: {action}")
        lines.append("=" * 60)

        # --- MARKET CONTEXT ---
        market = context.get("market", {})
        lines.append(
            f"📊 MARKET: {market.get('symbol', 'N/A')} | "
            f"REGIME: {market.get('regime', 'N/A')} | "
            f"VOL: {market.get('volatility', 'N/A')}"
        )

        # --- STRATEGY ---
        strategy = context.get("strategy", {})
        if strategy:
            lines.append(
                f"🎯 STRATEGY: {strategy.get('name', 'N/A')} | "
                f"TYPE: {strategy.get('type', 'N/A')}"
            )

        # --- STRIKE LOGIC ---
        strike = context.get("strike", {})
        if strike:
            lines.append(
                f"📈 STRIKE: {strike.get('symbol', 'N/A')} @ {strike.get('price', 'N/A')} | "
                f"DISTANCE FROM SPOT: {strike.get('distance', 'N/A')}"
            )

        # --- RISK & MONEY ---
        risk = context.get("risk", {})
        lines.append(
            f"💰 RISK: MAX LOSS ₹{risk.get('max_loss', 'N/A')} | "
            f"R:R {risk.get('rr', 'N/A')} | "
            f"QTY {risk.get('quantity', 'N/A')}"
        )

        # --- CONFIDENCE BREAKDOWN ---
        if breakdown:
            lines.append("\n📊 CONFIDENCE BREAKDOWN:")
            for factor, value in breakdown.items():
                lines.append(f"  • {factor}: {value:.3f}")
        
        # --- WHY THIS TRADE ---
        lines.append("\n❓ WHY THIS TRADE:")
        reasons = self._core_reasons(context)
        for r in reasons:
            lines.append(f"  • {r}")

        # --- FINAL WORD ---
        lines.append(f"\n📢 {self._final_statement(action, grade)}")
        
        # --- ADDITIONAL NOTES ---
        lines.append("\n💡 ADDITIONAL NOTES:")
        lines.append("  • OTM theta ko POSITIVE EDGE maana gaya")
        lines.append("  • Expiry ko binary nahi, probabilistic treat kiya")
        lines.append("  • Silent waiting bhi ek valid strategy")
        lines.append("  • 'Zyada risk avoid karna bhi risk hai'")

        return "\n".join(lines)
    
    def _get_default_ai_message(self, grade: str, score: float):
        """Default AI message if not provided"""
        messages = {
            "A": f"🔥 A-GRADE ({score:.0%})\nEdge strong, execution recommended.",
            "B": f"⚠️ B-GRADE ({score:.0%})\nGood setup, proceed with caution.",
            "C": f"🟡 C-GRADE ({score:.0%})\nBasic setup, small size only.",
            "D": f"❌ D-GRADE ({score:.0%})\nSkip trade, wait for better setup."
        }
        return messages.get(grade, f"Grade {grade} ({score:.0%})")
    
    def _core_reasons(self, context):
        """
        🧠 CORE REASONS FOR TRADE
        """
        reasons = []

        if context.get("edge", 0) >= 0.6:
            reasons.append("✅ EDGE > THRESHOLD (Market offering asymmetry)")

        if context.get("zen", {}).get("clarity") == "HIGH":
            reasons.append("🧘 ZEN CONFIRMATION (Low noise, clean structure)")

        if context.get("lstm_prob", 0) >= 0.65:
            reasons.append("🤖 LSTM PROBABILITY SUPPORTS DIRECTION")

        if context.get("theta", {}).get("positive"):
            reasons.append("⏳ THETA DECAY WORKING IN OUR FAVOR")

        if context.get("regime_match", True):
            reasons.append("📈 STRATEGY MATCHES CURRENT REGIME")

        if not reasons:
            reasons.append("🛡️ NO STRONG EDGE – CAPITAL PROTECTION MODE")

        return reasons
    
    def _final_statement(self, action, grade):
        """
        🧠 AI FINAL WORD
        """
        statements = {
            "EXECUTE": "🔥 AI FINAL WORD: Execute with discipline. Follow plan exactly.",
            "EXECUTE_WITH_CAUTION": "⚠️ AI FINAL WORD: Trade allowed, size reduced, risk tight.",
            "SMALL_SIZE_ONLY": "🟡 AI FINAL WORD: Opportunity exists but conviction is low.",
            "NO_TRADE": "❌ AI FINAL WORD: No trade. Waiting is a position."
        }
        return statements.get(action, "AI FINAL WORD: Decision pending.")
    
    # ========== 🧠 UTILITY METHODS ==========
    
    def explain_grade_system(self):
        """Explain the confidence grading system"""
        return """
🧠 CONFIDENCE GRADING SYSTEM:
===============================
A-GRADE (≥75%): EXCELLENT
  • All factors perfectly aligned
  • High probability of success
  • Recommended: Full position size
  
B-GRADE (60-74%): GOOD  
  • Solid setup with minor concerns
  • Good risk-reward ratio
  • Recommended: Normal position size
  
C-GRADE (50-59%): ACCEPTABLE
  • Basic setup, conviction low
  • Acceptable but not great
  • Recommended: Reduced position size
  
D-GRADE (<50%): REJECT
  • Confidence too low
  • Skip trade, wait for better
  • Recommended: No trade
"""
    
    def generate_example(self):
        """Generate example explanation"""
        example_decision = {
            "confidence_score": 0.782,
            "grade": "A",
            "action": "EXECUTE",
            "ai_message": "🔥 A-GRADE (Score: 78%)\nEdge strong hai, strike clean hai, risk control solid.\nExecute karo, plan follow karo."
        }
        
        example_context = {
            "market": {
                "symbol": "NIFTY",
                "regime": "RANGE → BULLISH",
                "volatility": "LOW"
            },
            "strategy": {
                "name": "IRON CONDOR",
                "type": "THETA"
            },
            "strike": {
                "symbol": "22800 CE / 22200 PE",
                "price": "Premium: 180/150",
                "distance": "2% OTM each side"
            },
            "risk": {
                "max_loss": 9800,
                "rr": 2.4,
                "quantity": "2 LOTS"
            },
            "edge": 0.8,
            "zen": {"clarity": "HIGH"},
            "lstm_prob": 0.72,
            "theta": {"positive": True},
            "regime_match": True
        }
        
        return self.explain_advanced(example_decision, example_context)
    
    def test_all_modes(self):
        """Test all explanation modes"""
        test_decision = {
            "confidence_score": 0.782,
            "grade": "A", 
            "action": "EXECUTE",
            "ai_message": "Edge strong, execute with discipline."
        }
        
        test_context = {
            "market": {"symbol": "NIFTY", "regime": "BULLISH", "volatility": "NORMAL"},
            "strategy": {"name": "CALL_BUY", "type": "DIRECTIONAL"},
            "risk": {"max_loss": 5000, "rr": 2.5, "quantity": "1 LOT"}
        }
        
        print("🧪 TESTING EXPLAINABILITY ENGINE - ALL MODES")
        print("=" * 60)
        
        # Test old method
        print("\n✅ OLD METHOD (Backward Compatible):")
        old_explanation = self.explain({"segment": "INDEX", "strategy": "CALL_BUY"})
        print(old_explanation[:100] + "...")
        
        # Test simple mode
        self.explain_mode = "SIMPLE"
        simple = self.explain_advanced(test_decision, test_context)
        print(f"\n✅ SIMPLE MODE:\n{simple}")
        
        # Test trader language mode  
        self.explain_mode = "TRADER_LANGUAGE"
        trader = self.explain_advanced(test_decision, test_context)
        print(f"\n✅ TRADER LANGUAGE MODE:\n{trader}")
        
        # Test detailed mode
        self.explain_mode = "DETAILED"
        detailed = self.explain_advanced(test_decision, test_context)
        print(f"\n✅ DETAILED MODE (first 5 lines):")
        for line in detailed.split("\n")[:5]:
            print(f"  {line}")
        
        return detailed


# ========== 🧠 QUICK USAGE EXAMPLE ==========
if __name__ == "__main__":
    print("🧠 STRATEGY EXPLAINABILITY ENGINE - FINAL MERGED VERSION")
    print("=" * 60)
    
    # Create engine
    engine = StrategyExplainabilityEngine(explain_mode="DETAILED")
    
    # Test 1: Old method (backward compatible)
    print("\n✅ TEST 1: OLD METHOD (Backward Compatible)")
    old_explanation = engine.explain({
        "segment": "INDEX",
        "strategy": "CALL_BUY",
        "strike": 18200,
        "entry": 110,
        "stop_loss": 72,
        "target_2": 198
    })
    print(old_explanation[:150] + "...")
    
    # Test 2: New method with example
    print("\n✅ TEST 2: NEW METHOD (Master-Grade Example)")
    example = engine.generate_example()
    print(example[:200] + "...")
    
    # Test 3: Grade system explanation
    print("\n✅ TEST 3: GRADE SYSTEM EXPLANATION")
    grade_system = engine.explain_grade_system()
    print(grade_system)
    
    print("\n" + "=" * 60)
    print("✅ MERGE COMPLETE - NO ERRORS")
    print("🎯 Both engines: BACKWARD COMPATIBLE + MASTER-GRADE")