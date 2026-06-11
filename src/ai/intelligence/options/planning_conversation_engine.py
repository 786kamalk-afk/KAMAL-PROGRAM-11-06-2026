# src/ai/intelligence/options/planning_conversation_engine.py

from datetime import datetime
from typing import Dict, List, Optional
import json


class PlanningConversationEngine:
    """
    PLANNING MODE ONLY
    - Structured conversation with LLM (ChatGPT / DeepSeek)
    - Converts discussion into a clean, machine-readable plan
    - NO execution | NO decisions
    - 🔥 NEW: Displays Central Decision Brain output for trader awareness
    """

    def __init__(self, llm_adapter):
        """
        llm_adapter: abstraction over ChatGPT / DeepSeek
        Must implement: generate(messages: List[Dict]) -> str (JSON string)
        """
        self.llm = llm_adapter
        self.last_central_decision = None

    def start_session(self, symbol: str, context: Dict) -> Dict:
        """
        Starts a planning session with context:
        - expiry type
        - recent behavior
        - events / holidays
        - IV / volume notes
        - 🔥 NEW: Central Decision Brain output
        """
        system_prompt = (
            "You are a senior options research partner. "
            "Do NOT give buy/sell advice. "
            "Help structure next-day hypotheses, traps, strikes, and rates.\n\n"
            "🔧 IMPORTANT: The Central Decision Brain has already analyzed the market. "
            "Your job is to PLAN, not decide. Show trader what the central brain thinks."
        )

        # 🔥 NEW: Extract central decision from context
        central_decision = context.get("central_decision", {})
        self.last_central_decision = central_decision

        user_prompt = {
            "symbol": symbol,
            "context": context,
            "central_decision": central_decision,  # 🔥 Pass to LLM
            "task": "Build next-day planning hypotheses and strike traps"
        }

        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": json.dumps(user_prompt, indent=2)}
        ]

        raw = self.llm.generate(messages)
        plan = self._sanitize_plan(raw, symbol, central_decision)

        # 🔥 NEW: Print central decision for trader
        self._print_central_decision(central_decision)

        return {
            "status": "PLANNING_READY",
            "plan": plan,
            "central_decision": central_decision  # 🔥 Include in output
        }

    def refine(self, current_plan: Dict, trader_notes: str, context: Dict = None) -> Dict:
        """
        Trader adds experience-based notes.
        LLM refines but still outputs structured plan only.
        🔥 NEW: Shows central decision during refinement
        """
        # 🔥 NEW: Extract central decision from context if provided
        central_decision = {}
        if context:
            central_decision = context.get("central_decision", {})
            self.last_central_decision = central_decision

        messages = [
            {"role": "system", "content": "Refine the plan. Keep it structured JSON.\n\nShow trader the central decision summary."},
            {"role": "user", "content": f"PLAN: {json.dumps(current_plan, indent=2)}\nNOTES: {trader_notes}\nCENTRAL_DECISION: {json.dumps(central_decision, indent=2)}"}
        ]

        raw = self.llm.generate(messages)
        refined = self._sanitize_plan(raw, current_plan.get("symbol"), central_decision)

        # 🔥 NEW: Print central decision for trader during refinement
        self._print_central_decision(central_decision)

        return {
            "status": "PLAN_REFINED",
            "plan": refined,
            "central_decision": central_decision
        }

    def _sanitize_plan(self, raw_output: str, symbol: str, central_decision: Dict = None) -> Dict:
        """
        Ensures plan stays within allowed schema.
        🔥 NEW: Adds central decision summary to plan
        """
        # Expecting LLM to return JSON-like string
        try:
            if isinstance(raw_output, str):
                # Try to parse JSON
                try:
                    plan = json.loads(raw_output)
                except:
                    plan = eval(raw_output)
            else:
                plan = raw_output
        except Exception as e:
            plan = {}
            print(f"⚠️ Plan parsing error: {e}")

        # 🔥 NEW: Add central decision summary to plan
        central_summary = {}
        if central_decision:
            central_summary = {
                "decision": central_decision.get("decision", "UNKNOWN"),
                "confidence": central_decision.get("confidence", 0),
                "direction": central_decision.get("direction", "NEUTRAL"),
                "reason": central_decision.get("reason", "No reason provided"),
                "recommended_strike": central_decision.get("recommended_strike", 0),
                "recommended_type": central_decision.get("recommended_type", "CE")
            }

        return {
            "symbol": symbol,
            "date": datetime.now().strftime("%Y-%m-%d"),
            "time": datetime.now().strftime("%H:%M:%S"),
            "hypotheses": plan.get("hypotheses", []),
            "strike_traps": plan.get("strike_traps", []),
            "zones": plan.get("zones", []),
            "notes": plan.get("notes", []),
            "confidence": plan.get("confidence", 0.0),
            "mode": "PLANNING_ONLY",
            # 🔥 NEW: Central decision summary
            "central_decision_summary": central_summary
        }

    def _print_central_decision(self, central_decision: Dict):
        """
        🔥 NEW: Print central decision for trader in clear format
        """
        if not central_decision:
            print("\n" + "="*60)
            print("⚠️ CENTRAL DECISION BRAIN: No decision available")
            print("="*60)
            return

        print("\n" + "="*70)
        print("🧠🔥 CENTRAL DECISION BRAIN - TRADER AWARENESS")
        print("="*70)
        print(f"   Decision: {central_decision.get('decision', 'UNKNOWN')}")
        print(f"   Confidence: {central_decision.get('confidence', 0):.2%}")
        print(f"   Direction: {central_decision.get('direction', 'NEUTRAL')}")
        print(f"   Reason: {central_decision.get('reason', 'No reason provided')}")

        if central_decision.get("recommended_strike"):
            print(f"   Recommended Strike: {central_decision.get('recommended_strike')} {central_decision.get('recommended_type', 'CE')}")

        if central_decision.get("risk_level"):
            print(f"   Risk Level: {central_decision.get('risk_level')}")

        if central_decision.get("scores"):
            scores = central_decision.get("scores", {})
            print(f"\n   📊 Layer Scores:")
            for layer, score in scores.items():
                print(f"      {layer}: {score:.2f}")

        if central_decision.get("reasoning"):
            print(f"\n   📝 Reasoning:")
            for reason in central_decision.get("reasoning", [])[:5]:
                print(f"      • {reason}")

        if central_decision.get("warnings"):
            print(f"\n   ⚠️ Warnings:")
            for warning in central_decision.get("warnings", [])[:3]:
                print(f"      • {warning}")

        print("="*70)
        print("📌 TRADER NOTE: This is planning mode. Central Decision Brain has already evaluated.")
        print("   Use this plan to understand market structure, NOT to override the decision.")
        print("="*70 + "\n")

    def get_last_central_decision(self) -> Optional[Dict]:
        """Get the last central decision seen by the planning engine"""
        return self.last_central_decision

    def generate_plan_summary(self, plan: Dict) -> str:
        """Generate human-readable summary of the plan"""
        if not plan:
            return "No plan available"

        summary = []
        summary.append("\n" + "="*60)
        summary.append("📋 PLANNING SUMMARY")
        summary.append("="*60)

        if plan.get("hypotheses"):
            summary.append(f"\n🎯 HYPOTHESES ({len(plan.get('hypotheses', []))}):")
            for i, h in enumerate(plan.get("hypotheses", [])[:5]):
                summary.append(f"   {i+1}. {h}")

        if plan.get("strike_traps"):
            summary.append(f"\n🚨 STRIKE TRAPS:")
            for trap in plan.get("strike_traps", [])[:3]:
                summary.append(f"   • {trap}")

        if plan.get("zones"):
            summary.append(f"\n📍 KEY ZONES:")
            for zone in plan.get("zones", [])[:3]:
                summary.append(f"   • {zone}")

        if plan.get("notes"):
            summary.append(f"\n📝 NOTES:")
            for note in plan.get("notes", [])[:5]:
                summary.append(f"   • {note}")

        if plan.get("central_decision_summary"):
            cd = plan.get("central_decision_summary")
            summary.append(f"\n🧠 CENTRAL DECISION SUMMARY:")
            summary.append(f"   Decision: {cd.get('decision', 'UNKNOWN')}")
            summary.append(f"   Confidence: {cd.get('confidence', 0):.2%}")
            summary.append(f"   Direction: {cd.get('direction', 'NEUTRAL')}")
            summary.append(f"   Reason: {cd.get('reason', 'N/A')[:100]}")

        summary.append("\n" + "="*60)

        return "\n".join(summary)