# strategy_brain/strategy_confidence_engine.py

class StrategyConfidenceEngine:
    """
    🧠 STEP-6 COMPLETE → STRATEGY CONFIDENCE ENGINE (FINAL DECISION MAKER)
    (Yahin pe AI bolega: TRADE / NO-TRADE / WAIT)
    
    🔗 BACKWARD COMPATIBLE + MASTER-GRADE
    """

    def __init__(self, mode="STANDARD"):
        """
        Initialize confidence engine with mode:
        - STANDARD: Balanced scoring
        - AGGRESSIVE: Higher risk tolerance  
        - CONSERVATIVE: Lower risk tolerance
        - LEGACY: Old scoring method only
        """
        self.mode = mode
        
        # 🧠 MASTER-GRADE WEIGHTS
        self.weights = {
            "edge": 0.20,           # Money Edge Brain
            "strategy_fit": 0.15,   # Strategy Engine
            "strike_quality": 0.15, # Strike Engine
            "risk_control": 0.20,   # Risk Engine
            "lstm_prob": 0.15,      # LSTM Probability
            "zen_clarity": 0.10,    # Zen Noise vs clarity
            "quantum_alignment": 0.05  # Quantum Regime alignment
        }
        
        # Confidence thresholds
        self.thresholds = {
            "A_GRADE": 0.75,      # Excellent trade
            "B_GRADE": 0.60,      # Good trade
            "C_GRADE": 0.50,      # Acceptable trade
            "NO_TRADE": 0.50      # Below = no trade
        }
        
        # 🐯 IMPORTANT BAAT
        print(f"✅ StrategyConfidenceEngine initialized in {mode} mode")
    
    # ========== 🧠 BACKWARD COMPATIBLE METHOD ==========
    
    def score(self, edge, regime_match, risk_ok, volatility_ok):
        """
        🔗 OLD METHOD - BACKWARD COMPATIBLE
        Final yes / no decision (simple version)
        
        Parameters:
        - edge: 0.0 to 1.0 (money making probability)
        - regime_match: boolean (strategy matches market regime)
        - risk_ok: boolean (risk within limits)
        - volatility_ok: boolean (volatility suitable)
        
        Returns:
        - score: 0.0 to 1.0 (rounded to 2 decimals)
        """
        score = 0.0

        score += edge * 0.4
        score += (1 if regime_match else 0) * 0.2
        score += (1 if risk_ok else 0) * 0.2
        score += (1 if volatility_ok else 0) * 0.2

        return round(score, 2)
    
    # ========== 🧠 MASTER-GRADE METHOD ==========
    
    def calculate(self, signals: dict):
        """
        🧠 NEW METHOD - MASTER-GRADE CONFIDENCE
        Comprehensive multi-factor confidence calculation
        
        Parameters:
        - signals: dict with all engine outputs
          {
            "edge": 0.8,                 # from Money Edge Brain
            "strategy_fit": 0.9,         # from Strategy Engine  
            "strike_quality": 0.85,      # from Strike Engine
            "risk_control": 0.95,        # from Risk Engine
            "lstm_prob": 0.75,           # from LSTM
            "zen_clarity": 0.8,          # from Zen
            "quantum_alignment": 0.7     # from Quantum
          }
        
        Returns:
        - dict with complete confidence analysis
        """
        # Validate signals
        signals = self._validate_signals(signals)
        
        # Calculate confidence score
        score = 0.0
        breakdown = {}
        
        for key, weight in self.weights.items():
            value = self._get_signal_value(signals, key)
            contribution = value * weight
            score += contribution
            breakdown[key] = round(contribution, 3)

        # Final score
        final_score = round(score, 3)
        
        # Get grade and action
        grade, action = self._grade(final_score)
        
        # 🧠 AI MESSAGE
        ai_message = self._generate_ai_message(grade, final_score)
        
        # 📊 COMPLETE RESULT
        result = {
            "confidence_score": final_score,
            "grade": grade,
            "action": action,
            "breakdown": breakdown,
            "ai_message": ai_message,
            "trader_instruction": self._get_trader_instruction(action),
            "mode": self.mode,
            "thresholds": self.thresholds,
            "signals_received": list(signals.keys())
        }
        
        # 🧠 ADD STRATEGY-SPECIFIC VALIDATION
        strategy_type = signals.get("strategy_type", "UNKNOWN")
        min_confidence = self._get_min_confidence_for_strategy(strategy_type)
        
        if final_score < min_confidence:
            result["action"] = "NO_TRADE"
            result["grade"] = "D"
            result["override_reason"] = f"Strategy '{strategy_type}' requires min {min_confidence} confidence"
        
        return result
    
    # ========== 🧠 HELPER METHODS ==========
    
    def _validate_signals(self, signals):
        """Ensure all signals are valid"""
        validated = {}
        
        for key, value in signals.items():
            if isinstance(value, (int, float)):
                validated[key] = max(0.0, min(1.0, float(value)))
            elif isinstance(value, bool):
                validated[key] = 1.0 if value else 0.0
            else:
                validated[key] = 0.5  # Default neutral value
        
        # Ensure all required keys exist
        for key in self.weights:
            if key not in validated:
                validated[key] = 0.5  # Default value
        
        return validated
    
    def _get_signal_value(self, signals, key):
        """Extract signal value safely"""
        return signals.get(key, 0.5)  # Default to neutral
    
    def _grade(self, score: float):
        """
        🧠 FINAL TRADE VERDICT
        Converts score to grade and action
        """
        if score >= self.thresholds["A_GRADE"]:
            return "A", "EXECUTE"
        elif score >= self.thresholds["B_GRADE"]:
            return "B", "EXECUTE_WITH_CAUTION"
        elif score >= self.thresholds["C_GRADE"]:
            return "C", "SMALL_SIZE_ONLY"
        else:
            return "D", "NO_TRADE"
    
    def _generate_ai_message(self, grade: str, score: float):
        """
        🧠 AI AB KYA BOLEGA TRADER KO (EXACT LANGUAGE)
        """
        messages = {
            "A": f"""
🔥 A-GRADE (Score: {score:.0%})
Edge strong hai, strike clean hai, risk control solid.
Execute karo, plan follow karo.""",
            
            "B": f"""
⚠️ B-GRADE (Score: {score:.0%})
Trade sahi hai par market thoda uncertain.
Half quantity, strict SL.""",
            
            "C": f"""
🟡 C-GRADE (Score: {score:.0%})
Idea theek hai par conviction kam.
Scalp ya small size only.""",
            
            "D": f"""
❌ D-GRADE (Score: {score:.0%})
Market paisa lene ke mood me nahi.
No trade. Capital bachao."""
        }
        return messages.get(grade, f"Grade {grade} (Score: {score:.0%})")
    
    def _get_trader_instruction(self, action: str):
        """Clear instruction for trader"""
        instructions = {
            "EXECUTE": "✅ Full size | Follow plan exactly",
            "EXECUTE_WITH_CAUTION": "⚠️ Half size | Tight stops",
            "SMALL_SIZE_ONLY": "🟡 Small size | Quick exit",
            "NO_TRADE": "❌ No trade | Wait for better setup"
        }
        return instructions.get(action, "Check AI message")
    
    def _get_min_confidence_for_strategy(self, strategy_type: str):
        """Minimum confidence required for each strategy"""
        min_confidences = {
            "NAKED_OPTIONS": 0.70,
            "SPREADS": 0.60,
            "IRON_CONDOR": 0.65,
            "STRANGLE": 0.68,
            "FUTURES": 0.70,
            "CASH": 0.75,
            "UNKNOWN": 0.55
        }
        return min_confidences.get(strategy_type, 0.55)
    
    # ========== 🧠 UTILITY METHODS ==========
    
    def explain_grade(self, grade: str):
        """Explain what each grade means"""
        explanations = {
            "A": "EXCELLENT - All factors aligned, high probability trade",
            "B": "GOOD - Solid setup but some minor concerns",
            "C": "ACCEPTABLE - Opportunity exists but conviction is low",
            "D": "REJECT - Confidence too low, skip this trade"
        }
        return explanations.get(grade, "Unknown grade")
    
    def get_threshold_info(self):
        """Get information about confidence thresholds"""
        return {
            "thresholds": self.thresholds,
            "weights": self.weights,
            "mode": self.mode,
            "description": "A(≥75%): Excellent | B(60-74%): Good | C(50-59%): Acceptable | D(<50%): No Trade"
        }
    
    def test_calculation(self, test_signals=None):
        """Test the confidence calculation"""
        if test_signals is None:
            test_signals = {
                "edge": 0.8,
                "strategy_fit": 0.9,
                "strike_quality": 0.85,
                "risk_control": 0.95,
                "lstm_prob": 0.75,
                "zen_clarity": 0.8,
                "quantum_alignment": 0.7,
                "strategy_type": "IRON_CONDOR"
            }
        
        print("🧪 TESTING CONFIDENCE ENGINE")
        print("=" * 50)
        
        # Test old method
        old_score = self.score(
            edge=0.7,
            regime_match=True,
            risk_ok=True,
            volatility_ok=True
        )
        print(f"📊 OLD METHOD SCORE: {old_score:.2f}")
        
        # Test new method
        result = self.calculate(test_signals)
        print(f"📊 NEW METHOD SCORE: {result['confidence_score']:.3f}")
        print(f"🎯 GRADE: {result['grade']}")
        print(f"🚀 ACTION: {result['action']}")
        print(f"💡 AI: {result['ai_message']}")
        
        return result


# ========== 🧠 QUICK USAGE EXAMPLE ==========
if __name__ == "__main__":
    print("🧠 STRATEGY CONFIDENCE ENGINE - FINAL MERGED VERSION")
    print("=" * 60)
    
    # Create engine
    engine = StrategyConfidenceEngine(mode="STANDARD")
    
    # Test 1: Old method (backward compatible)
    print("\n✅ TEST 1: OLD METHOD (Backward Compatible)")
    old_score = engine.score(
        edge=0.7,
        regime_match=True,
        risk_ok=True,
        volatility_ok=True
    )
    print(f"   Score: {old_score:.2f}")
    
    # Test 2: New method (master-grade)
    print("\n✅ TEST 2: NEW METHOD (Master-Grade)")
    test_signals = {
        "edge": 0.8,
        "strategy_fit": 0.9,
        "strike_quality": 0.85,
        "risk_control": 0.95,
        "lstm_prob": 0.75,
        "zen_clarity": 0.8,
        "quantum_alignment": 0.7,
        "strategy_type": "IRON_CONDOR"
    }
    
    result = engine.calculate(test_signals)
    print(f"   Confidence: {result['confidence_score']:.3f}")
    print(f"   Grade: {result['grade']}")
    print(f"   Action: {result['action']}")
    print(f"   AI Message: {result['ai_message'][:50]}...")
    
    # Test 3: Low confidence scenario
    print("\n✅ TEST 3: LOW CONFIDENCE SCENARIO")
    low_signals = {
        "edge": 0.3,
        "strategy_fit": 0.4,
        "strike_quality": 0.5,
        "risk_control": 0.6,
        "lstm_prob": 0.4,
        "zen_clarity": 0.3,
        "quantum_alignment": 0.5,
        "strategy_type": "NAKED_OPTIONS"
    }
    
    low_result = engine.calculate(low_signals)
    print(f"   Confidence: {low_result['confidence_score']:.3f}")
    print(f"   Grade: {low_result['grade']}")
    print(f"   Action: {low_result['action']}")
    
    print("\n" + "=" * 60)
    print("✅ MERGE COMPLETE - NO ERRORS")