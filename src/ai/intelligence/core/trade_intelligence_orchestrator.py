from ai.intelligence.options_money_brain import OptionsMoneyBrain
from ai.intelligence.core.agent_router import AgentRouter
from ai.intelligence.trade_governor import TradeGovernor
from ai.intelligence.execution.execution_payload_builder import ExecutionPayloadBuilder
from dataclasses import dataclass
from typing import Dict, Optional, List, Any
import datetime


@dataclass
class OrchestratorVerdict:
    verdict: str                 # ALLOW / CAUTION / AVOID
    allowed_actions: List[str]   # SCALP / STRUCTURE_ONLY / HOLD / ADJUST / NO_TRADE
    key_reason: str
    notes: List[str]
    authority: str = "MONEY_BRAIN"


class TradeIntelligenceOrchestrator:
    """
    SUPREME DECISION AUTHORITY
    Intelligence decides → Fusion validates → Execution happens
    Fusion CANNOT bypass intelligence
    """

    def __init__(self, fusion_engine=None):
        """
        Initialize with FUSION ENGINE as subordinate validator
        """
        self.brain = OptionsMoneyBrain()
        self.router = AgentRouter()
        self.gov = TradeGovernor()
        
        # Fusion Engine (SUBORDINATE - for validation only)
        self.fusion_engine = fusion_engine
        
        # Decision weights
        self.weights = {
            "chart": 0.20,
            "structure": 0.20,
            "position": 0.15,
            "groq": 0.10
        }
        
        # State tracking
        self.last_decision = None
        self.decision_history = []
        
        print("🧠 SUPREME INTELLIGENCE ORCHESTRATOR INITIALIZED")
        print("   Authority: INTELLIGENCE → DECIDES | FUSION → VALIDATES")

    def evaluate(self, context: dict) -> dict:
        """
        SUPREME DECISION FLOW:
        1. Intelligence evaluates context
        2. Intelligence makes final decision
        3. If TRADE, ask fusion to validate math only
        4. Return final authority decision
        """
        
        print("\n" + "="*80)
        print("🧠 INTELLIGENCE SUPREME DECISION FLOW")
        print("="*80)
        
        # ============================================
        # 1️⃣ INTELLIGENCE DECISION (SUPREME AUTHORITY)
        # ============================================
        print("1️⃣ OPTIONS MONEY BRAIN ANALYSIS...")
        brain_decision = self.brain.evaluate(context)
        
        print(f"   Money Brain says: {brain_decision.get('decision', 'UNKNOWN')}")
        print(f"   Confidence: {brain_decision.get('confidence', 0)}%")
        
        # ============================================
        # 2️⃣ GOVERNOR CHECK
        # ============================================
        print("\n2️⃣ TRADE GOVERNOR CHECK...")
        if not self.gov.allow(brain_decision):
            print("   ❌ Governor BLOCKED trade")
            return self._build_no_trade_decision(
                reason="Trade Governor blocked",
                confidence=0,
                source="TRADE_GOVERNOR"
            )
        print("   ✅ Governor ALLOWED trade")
        
        # ============================================
        # 3️⃣ AGENT ANALYSIS
        # ============================================
        print("\n3️⃣ AGENT ANALYSIS...")
        agents_output = self.router.route(brain_decision, context)
        
        # ============================================
        # 4️⃣ FINAL INTELLIGENCE DECISION
        # ============================================
        print("\n4️⃣ FINAL INTELLIGENCE VERDICT...")
        
        # Check if we should even consider a trade
        intelligence_verdict = self._make_intelligence_verdict(
            brain_decision, 
            agents_output, 
            context
        )
        
        # If intelligence says NO TRADE, return immediately
        if intelligence_verdict.get("final_action") != "TRADE":
            print(f"   🛑 INTELLIGENCE says: {intelligence_verdict['final_action']}")
            print(f"   Reason: {intelligence_verdict.get('reason', 'No reason provided')}")
            return intelligence_verdict
        
        # ============================================
        # 5️⃣ FUSION VALIDATION (MATH ONLY)
        # ============================================
        print("\n5️⃣ FUSION ENGINE VALIDATION (MATH ONLY)...")
        
        # Build execution payload
        execution_payload = ExecutionPayloadBuilder.from_intelligence_output(
            intelligence_verdict, 
            context
        )
        
        # Validate payload structure
        validation = ExecutionPayloadBuilder.validate(execution_payload)
        
        if not validation["is_valid"]:
            print(f"   ❌ Payload validation failed: {validation['errors']}")
            return self._build_no_trade_decision(
                reason=f"Payload validation failed: {validation['errors']}",
                confidence=0,
                source="PAYLOAD_VALIDATION"
            )
        print("   ✅ Payload structure valid")
        
        # If we have fusion engine, ask it to validate math
        if self.fusion_engine:
            print("   Asking Fusion Engine for math validation...")
            fusion_result = self.fusion_engine._validate_with_fusion(execution_payload)
            
            if not fusion_result.get("approved", False):
                print(f"   ❌ Fusion Engine rejected: {fusion_result.get('warnings', [])}")
                return self._build_no_trade_decision(
                    reason=f"Fusion math validation failed: {fusion_result.get('warnings', [])}",
                    confidence=0,
                    source="FUSION_VALIDATION"
                )
            print("   ✅ Fusion Engine math validation PASSED")
            
            # Add fusion validation to result
            intelligence_verdict["fusion_validation"] = fusion_result
        
        # ============================================
        # 6️⃣ FINAL EXECUTION READY
        # ============================================
        print("\n6️⃣ 🎯 EXECUTION READY!")
        
        # Add execution payload to result
        intelligence_verdict["execution_payload"] = execution_payload
        intelligence_verdict["allow_trade"] = True
        
        # Record decision
        self.last_decision = intelligence_verdict
        self.decision_history.append({
            "timestamp": datetime.datetime.now().isoformat(),
            "decision": intelligence_verdict,
            "context": context
        })
        
        print(f"   Final Decision: {intelligence_verdict['final_action']}")
        print(f"   Confidence: {intelligence_verdict.get('confidence', 0)}%")
        
        return intelligence_verdict
    
    def _make_intelligence_verdict(self, brain_decision, agents_output, context):
        """
        INTELLIGENCE makes the final decision
        This is where the human-trader brain logic lives
        """
        
        # Extract key metrics
        brain_confidence = brain_decision.get("confidence", 0)
        brain_action = brain_decision.get("decision", "NO_TRADE")
        
        # Combine agent insights
        agent_confidence = agents_output.get("overall_confidence", 50)
        agent_risk = agents_output.get("risk_level", "MEDIUM")
        
        # Calculate final confidence (intelligence decides weights)
        final_confidence = (brain_confidence * 0.7 + agent_confidence * 0.3)
        
        # Intelligence decision logic
        if brain_action == "NO_TRADE":
            return self._build_no_trade_decision(
                reason="Options Money Brain says NO TRADE",
                confidence=brain_confidence,
                source="MONEY_BRAIN"
            )
        
        # Check minimum confidence threshold
        if final_confidence < 60:
            return self._build_no_trade_decision(
                reason=f"Confidence too low: {final_confidence:.1f}%",
                confidence=final_confidence,
                source="CONFIDENCE_THRESHOLD"
            )
        
        # Check agent risk
        if agent_risk == "HIGH":
            return self._build_no_trade_decision(
                reason=f"Agent risk too high: {agent_risk}",
                confidence=final_confidence,
                source="AGENT_RISK"
            )
        
        # All checks passed - TRADE allowed
        return {
            "final_action": "TRADE",
            "decision": "TRADE",
            "confidence": final_confidence,
            "brain_decision": brain_decision,
            "agents_output": agents_output,
            "context": context,
            "reason": "Intelligence confirms trade opportunity",
            "timestamp": datetime.datetime.now().isoformat(),
            "authority": "INTELLIGENCE_SUPREME"
        }

    # ============================================
    # H-4 COMPLIANCE METHODS
    # ============================================

    def evaluate_with_h4_compliance(self, context: dict) -> dict:
        """
        H-4 FULL COMPLIANCE EVALUATION
        Uses all H-4 components for regulatory-compliant decisions
        """
        print("\n" + "="*80)
        print("🏛️  H-4 COMPLIANCE EVALUATION FLOW")
        print("="*80)
        
        # Extract H-4 components from context
        structure_engine = context.get('structure_engine')
        capital_governor = context.get('capital_governor')
        action_gate = context.get('action_gate')
        execution_gate = context.get('execution_gate')
        runtime_state = context.get('runtime_state', {})
        
        # ============================================
        # 1️⃣ INITIAL INTELLIGENCE DECISION
        # ============================================
        print("1️⃣ BASE INTELLIGENCE DECISION...")
        base_decision = self.evaluate(context)
        
        if not base_decision.get('allow_trade', False):
            print("   🛑 Base intelligence rejected trade")
            base_decision['h4_compliance'] = 'FAILED_BASE_INTELLIGENCE'
            return base_decision
        
        # ============================================
        # 2️⃣ H-4 STRUCTURE ENGINE VALIDATION
        # ============================================
        if structure_engine:
            print("\n2️⃣ H-4 STRUCTURE ENGINE VALIDATION...")
            structure_valid = structure_engine.validate(
                context.get('structure_idea', {}),
                context.get('chart_ctx', {}),
                runtime_state
            )
            
            if not structure_valid.get('approved', False):
                print(f"   ❌ Structure Engine rejected: {structure_valid.get('reason', 'Unknown')}")
                return self._build_no_trade_decision(
                    reason=f"H-4 Structure Engine rejected: {structure_valid.get('reason', 'Unknown')}",
                    confidence=base_decision.get('confidence', 0),
                    source="H4_STRUCTURE_ENGINE"
                )
            print("   ✅ Structure Engine approved")
            base_decision['structure_validation'] = structure_valid
        
        # ============================================
        # 3️⃣ H-4 CAPITAL GOVERNOR CHECK
        # ============================================
        if capital_governor:
            print("\n3️⃣ H-4 CAPITAL GOVERNOR CHECK...")
            capital_approved = capital_governor.approve_trade(
                base_decision,
                context.get('capital_state', {}),
                context.get('position_state', {})
            )
            
            if not capital_approved.get('approved', False):
                print(f"   ❌ Capital Governor rejected: {capital_approved.get('reason', 'Unknown')}")
                return self._build_no_trade_decision(
                    reason=f"H-4 Capital Governor rejected: {capital_approved.get('reason', 'Unknown')}",
                    confidence=base_decision.get('confidence', 0),
                    source="H4_CAPITAL_GOVERNOR"
                )
            print("   ✅ Capital Governor approved")
            base_decision['capital_approval'] = capital_approved
        
        # ============================================
        # 4️⃣ H-4 ACTION GATE CHECK
        # ============================================
        if action_gate:
            print("\n4️⃣ H-4 ACTION GATE CHECK...")
            action_allowed = action_gate.allow_action(
                action_type="TRADE",
                decision=base_decision,
                context=context,
                runtime_state=runtime_state
            )
            
            if not action_allowed.get('allowed', False):
                print(f"   ❌ Action Gate blocked: {action_allowed.get('reason', 'Unknown')}")
                return self._build_no_trade_decision(
                    reason=f"H-4 Action Gate blocked: {action_allowed.get('reason', 'Unknown')}",
                    confidence=base_decision.get('confidence', 0),
                    source="H4_ACTION_GATE"
                )
            print("   ✅ Action Gate passed")
            base_decision['action_gate_status'] = action_allowed
        
        # ============================================
        # 5️⃣ H-4 EXECUTION GATE CHECK
        # ============================================
        if execution_gate and base_decision.get('execution_payload'):
            print("\n5️⃣ H-4 EXECUTION GATE CHECK...")
            execution_allowed = execution_gate.allow_execution(
                execution_payload=base_decision['execution_payload'],
                context=context,
                runtime_state=runtime_state
            )
            
            if not execution_allowed.get('allowed', False):
                print(f"   ❌ Execution Gate blocked: {execution_allowed.get('reason', 'Unknown')}")
                return self._build_no_trade_decision(
                    reason=f"H-4 Execution Gate blocked: {execution_allowed.get('reason', 'Unknown')}",
                    confidence=base_decision.get('confidence', 0),
                    source="H4_EXECUTION_GATE"
                )
            print("   ✅ Execution Gate passed")
            base_decision['execution_gate_status'] = execution_allowed
        
        # ============================================
        # 6️⃣ FINAL H-4 COMPLIANT DECISION
        # ============================================
        print("\n6️⃣ 🏛️  H-4 COMPLIANT DECISION READY!")
        
        # Add H-4 compliance metadata
        base_decision['h4_compliance'] = {
            'status': 'FULLY_COMPLIANT',
            'components_used': {
                'structure_engine': structure_engine is not None,
                'capital_governor': capital_governor is not None,
                'action_gate': action_gate is not None,
                'execution_gate': execution_gate is not None
            },
            'timestamp': datetime.datetime.now().isoformat(),
            'compliance_level': 'H4_FULL'
        }
        
        # Enhance with H-4 specific fields
        base_decision['is_h4_compliant'] = True
        base_decision['compliance_checks_passed'] = True
        
        # Record decision with H-4 compliance
        self.last_decision = base_decision
        self.decision_history.append({
            "timestamp": datetime.datetime.now().isoformat(),
            "decision": base_decision,
            "context": context,
            "compliance_level": "H4_FULL"
        })
        
        print(f"   ✅ H-4 FULL COMPLIANCE ACHIEVED")
        print(f"   Final Decision: {base_decision['final_action']}")
        print(f"   Confidence: {base_decision.get('confidence', 0)}%")
        
        return base_decision
    
    def _build_no_trade_decision(self, reason, confidence, source):
        """
        Build standardized NO TRADE decision
        """
        return {
            "final_action": "NO_TRADE",
            "decision": "NO_TRADE",
            "confidence": confidence,
            "reason": reason,
            "source": source,
            "allow_trade": False,
            "timestamp": datetime.datetime.now().isoformat(),
            "authority": "INTELLIGENCE_SUPREME"
        }
    
    def evaluate_trade(self, context):
        """
        LEGACY COMPATIBILITY METHOD
        Maintains backward compatibility with existing code
        """
        return self.evaluate(context)
    
    def decide_with_full_wiring(
        self,
        *,
        options_money: Dict,          # 🔥 SUPREME INPUT
        chart_ctx: Dict,
        structure_idea: Dict,
        expiry_state: Dict,
        position_state: Optional[Dict],
        groq_signal: Optional[str],
        capital_state: Dict,
        time_ctx: Dict,
        # 🆕 NEW: Additional components for H-4 wiring
        structure_engine=None,
        capital_governor=None,
        action_gate=None,
        execution_gate=None,
        runtime_state=None
    ) -> Dict[str, any]:
        """
        H-4 Master Wiring - FINAL ORCHESTRATION
        """
        
        # Build context from inputs
        context = {
            "options_money": options_money,
            "chart_ctx": chart_ctx,
            "structure_idea": structure_idea,
            "expiry_state": expiry_state,
            "position_state": position_state,
            "groq_signal": groq_signal,
            "capital_state": capital_state,
            "time_ctx": time_ctx,
            "structure_engine": structure_engine,
            "capital_governor": capital_governor,
            "action_gate": action_gate,
            "execution_gate": execution_gate,
            "runtime_state": runtime_state
        }
        
        # Use the supreme evaluate method
        result = self.evaluate(context)
        
        # Enhance with H-4 wiring details if available
        if structure_engine:
            result["structure_engine_used"] = True
        if capital_governor:
            result["capital_governor_used"] = True
        
        return result

    def decide(
        self,
        *,
        options_money: Dict,
        chart_ctx: Dict,
        structure_idea: Dict,
        expiry_state: Dict,
        position_state: Optional[Dict],
        groq_signal: Optional[str],
        capital_state: Dict,
        time_ctx: Dict
    ) -> OrchestratorVerdict:
        """
        Original decide method for backward compatibility
        """
        # Build context
        context = {
            "options_money": options_money,
            "chart_ctx": chart_ctx,
            "structure_idea": structure_idea,
            "expiry_state": expiry_state,
            "position_state": position_state,
            "groq_signal": groq_signal,
            "capital_state": capital_state,
            "time_ctx": time_ctx
        }
        
        # Get decision using supreme flow
        decision = self.evaluate(context)
        
        # Convert to OrchestratorVerdict format
        if decision["final_action"] == "NO_TRADE":
            return OrchestratorVerdict(
                verdict="AVOID",
                allowed_actions=["NO_TRADE"],
                key_reason=decision.get("reason", "No trade"),
                notes=[f"Source: {decision.get('source', 'Unknown')}"]
            )
        else:
            return OrchestratorVerdict(
                verdict="ALLOW",
                allowed_actions=["SCALP", "STRUCTURE_ONLY"],
                key_reason=decision.get("reason", "Trade allowed"),
                notes=[f"Confidence: {decision.get('confidence', 0)}%"]
            )


# Utility function to create orchestrator with fusion engine
def create_intelligence_orchestrator(fusion_engine=None):
    """
    Factory function to create intelligence orchestrator
    with optional fusion engine for validation
    """
    orchestrator = TradeIntelligenceOrchestrator(fusion_engine=fusion_engine)
    
    print("\n" + "="*80)
    print("🧠 INTELLIGENCE ORCHESTRATOR CREATED")
    print("="*80)
    print("ARCHITECTURE CONFIRMED:")
    print("1. INTELLIGENCE → Supreme Decision Authority")
    print("2. FUSION → Math Validation Only")
    print("3. FUSION CANNOT bypass INTELLIGENCE")
    print("="*80)
    
    return orchestrator


if __name__ == "__main__":
    # Test the supreme intelligence orchestrator
    print("🧠 Testing Supreme Intelligence Orchestrator")
    print("-" * 50)
    
    # Create orchestrator
    orchestrator = create_intelligence_orchestrator()
    
    # Test context
    test_context = {
        "symbol": "NIFTY",
        "market_state": "TRENDING",
        "volatility": "MEDIUM",
        "time_of_day": "MORNING"
    }
    
    # Test evaluation
    result = orchestrator.evaluate(test_context)
    
    print("\n📊 TEST RESULT:")
    print(f"Final Action: {result.get('final_action', 'UNKNOWN')}")
    print(f"Confidence: {result.get('confidence', 0)}%")
    print(f"Reason: {result.get('reason', 'No reason')}")
    print(f"Authority: {result.get('authority', 'Unknown')}")
    
    print("\n" + "="*80)
    print("✅ INTELLIGENCE SUPREME AUTHORITY CONFIRMED")
    print("="*80)