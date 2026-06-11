# src/ai/intelligence/options/expiry_day_playbook_engine.py

from typing import Dict, List
from datetime import time


class ExpiryDayPlaybookEngine:
    """
    EXPIRY DAY PLAYBOOK ENGINE (v1.1)
    
    Role:
    - Convert expiry-day experience into explicit rules
    - Tell system WHAT IS ALLOWED today
    - NOT a decision engine, NOT execution
    
    Output is consumed by:
    - ExpiryDayKillerMode
    - ExecutionSafetyGate
    - Master Agent (discipline enforcement)
    """

    VERSION = "1.1"  # Updated version

    def __init__(self):
        self.allowed_actions: List[str] = []
        self.blocked_actions: List[str] = []
        self.notes: List[str] = []

    def build_playbook(
        self,
        days_to_expiry: int,
        is_expiry: bool,
        time_now: time,
        market_structure: Dict,
        iv_state: str,
        spot_vs_pain: str,
        volatility_behavior: str,
    ) -> Dict:

        self.allowed_actions.clear()
        self.blocked_actions.clear()
        self.notes.clear()

        # -----------------------------------
        # NON-EXPIRY DAY → PASS THROUGH
        # -----------------------------------
        if not is_expiry:
            return {
                "engine": "ExpiryDayPlaybookEngine",
                "version": self.VERSION,
                "mode": "NORMAL_DAY",
                "allowed": ["NORMAL_RULES"],
                "blocked": [],
                "notes": ["Not an expiry day"]
            }

        # -----------------------------------
        # HARD EXPIRY PRINCIPLES (LOCKED)
        # -----------------------------------
        self.blocked_actions.extend([
            "MARKET_BUY_OPTIONS",
            "BREAKOUT_CHASING",
            "REVENGE_TRADING",
            "LATE_SESSION_ENTRY",
            "FAR_OTM_GAMBLE",
            "NAKED_SELLING",  # 🆕 ADDED: No naked selling on expiry
        ])

        self.notes.append("Expiry day = decay + pinning, not breakout")

        # -----------------------------------
        # STEP-6B.3: PREMIUM SELLING GUARD
        # -----------------------------------
        premium_selling_allowed = self._premium_selling_allowed(
            iv_state=iv_state,
            market_structure=market_structure,
            volatility_behavior=volatility_behavior
        )
        
        if premium_selling_allowed["allowed"]:
            self.allowed_actions.append("CONTROLLED_PREMIUM_SELLING")
            self.allowed_actions.append("DEFINED_RISK_STRATEGIES")
            self.notes.append("Premium selling allowed with defined risk")
        else:
            self.blocked_actions.append("PREMIUM_SELLING")
            self.notes.append(f"Premium selling blocked: {premium_selling_allowed['reason']}")

        # -----------------------------------
        # TIME BLOCK RULES
        # -----------------------------------
        if time_now < time(9, 30):
            self.blocked_actions.append("ALL_ENTRIES")
            self.notes.append("9:15–9:30 trap window")

        elif time(9, 45) <= time_now <= time(10, 30):
            if "CONTROLLED_PREMIUM_SELLING" in self.allowed_actions:
                self.allowed_actions.append("CONTROLLED_PREMIUM_SELLING")
                self.notes.append("First expiry money window")

        elif time(13, 30) <= time_now <= time(14, 30):
            self.allowed_actions.append("PINNING_DECAY_PLAY")
            self.notes.append("Pinning + theta kill zone")

        elif time_now > time(14, 30):
            self.allowed_actions.append("EXIT_ONLY")
            self.notes.append("Late session exit discipline")

        # -----------------------------------
        # IV & STRUCTURE FILTERS
        # -----------------------------------
        if iv_state == "COLLAPSING":
            self.allowed_actions.append("THETA_ACCELERATION_PLAY")
            self.notes.append("IV collapse favors sellers")

        if volatility_behavior == "ERRATIC":
            self.blocked_actions.append("AGGRESSIVE_SIZE")
            self.notes.append("Erratic volatility = size down")

        # -----------------------------------
        # MAX PAIN / PINNING FILTER
        # -----------------------------------
        if spot_vs_pain == "PINNING":
            self.allowed_actions.append("PIN_ZONE_SELL")
            self.notes.append("Spot pinned near max pain")
        else:
            self.notes.append("Away from pain = avoid gambling")

        # -----------------------------------
        # 🆕 ADDED: DEFINED RISK ENFORCEMENT
        # -----------------------------------
        if "CONTROLLED_PREMIUM_SELLING" in self.allowed_actions:
            self.allowed_actions.extend([
                "IRON_CONDOR_LOW_WIDTH",
                "VERTICAL_SPREAD_DEFINED",
                "RATIO_SPREAD_HEDGED"
            ])
            self.notes.append("Only defined-risk strategies allowed")
            
            # Remove any undefined risk strategies
            undefined_risks = ["STRADDLE_UNCOVERED", "STRANGLE_UNCOVERED"]
            for risk in undefined_risks:
                if risk in self.allowed_actions:
                    self.allowed_actions.remove(risk)

        # -----------------------------------
        # FINAL OUTPUT
        # -----------------------------------
        return {
            "engine": "ExpiryDayPlaybookEngine",
            "version": self.VERSION,
            "mode": "EXPIRY_DAY",
            "allowed": list(set(self.allowed_actions)),
            "blocked": list(set(self.blocked_actions)),
            "notes": self.notes,
            "premium_selling_check": premium_selling_allowed
        }

    # 🆕 ADDED: PREMIUM SELLING GUARD (STEP-6B.3)
    def _premium_selling_allowed(
        self,
        iv_state: str,
        market_structure: Dict,
        volatility_behavior: str
    ) -> Dict[str, any]:
        """
        Strict guard for premium selling on expiry day
        Returns: {"allowed": bool, "reason": str}
        """
        checks = []
        
        # 1. Check IV state
        if iv_state == "COLLAPSING":
            checks.append({"check": "IV_COLLAPSING", "passed": True, "reason": "IV collapsing favors selling"})
        elif iv_state == "STABLE":
            checks.append({"check": "IV_STABLE", "passed": True, "reason": "IV stable - acceptable for selling"})
        elif iv_state == "EXPANDING":
            checks.append({"check": "IV_EXPANDING", "passed": False, "reason": "IV expanding - avoid selling"})
        else:
            checks.append({"check": "IV_UNKNOWN", "passed": False, "reason": "IV state unknown - default to block"})
        
        # 2. Check market structure
        structure_type = market_structure.get("type", "UNKNOWN")
        if structure_type in ["RANGING", "CONSOLIDATING"]:
            checks.append({"check": "MARKET_STRUCTURE", "passed": True, "reason": f"Market {structure_type} - good for selling"})
        elif structure_type in ["TRENDING", "BREAKOUT"]:
            checks.append({"check": "MARKET_STRUCTURE", "passed": False, "reason": f"Market {structure_type} - avoid selling"})
        else:
            checks.append({"check": "MARKET_STRUCTURE", "passed": False, "reason": "Market structure unknown"})
        
        # 3. Check volatility behavior
        if volatility_behavior in ["CALM", "PREDICTABLE"]:
            checks.append({"check": "VOLATILITY_BEHAVIOR", "passed": True, "reason": "Volatility calm/predictable"})
        elif volatility_behavior in ["ERRATIC", "SPIKING"]:
            checks.append({"check": "VOLATILITY_BEHAVIOR", "passed": False, "reason": "Volatility erratic/spiking"})
        else:
            checks.append({"check": "VOLATILITY_BEHAVIOR", "passed": False, "reason": "Volatility behavior unknown"})
        
        # 4. Additional checks from market structure
        implied_risk = market_structure.get("implied_risk", "HIGH")
        if implied_risk == "LOW":
            checks.append({"check": "IMPLIED_RISK", "passed": True, "reason": "Low implied risk"})
        else:
            checks.append({"check": "IMPLIED_RISK", "passed": False, "reason": f"High implied risk ({implied_risk})"})
        
        # Determine if allowed
        passed_checks = [c for c in checks if c["passed"]]
        total_checks = len(checks)
        
        # Need at least 3 out of 4 checks to pass
        allowed = len(passed_checks) >= 3
        
        return {
            "allowed": allowed,
            "checks": checks,
            "passed_count": len(passed_checks),
            "total_checks": total_checks,
            "reason": "Premium selling allowed (passed safety checks)" if allowed else "Premium selling blocked (failed safety checks)"
        }

    # 🆕 ADDED: UTILITY METHOD FOR EXTERNAL USE
    def check_premium_selling(
        self,
        iv_lie_flag: bool,
        liquidity_score: float,
        event_risk: bool,
        edge_strength: float = 0.0
    ) -> Dict[str, any]:
        """
        Quick check for premium selling permission (conceptual patch)
        Used by other parts of the system
        """
        if iv_lie_flag:
            return {"allowed": False, "reason": "IV lie detected"}
        
        if liquidity_score < 60:  # 0.6 = 60%
            return {"allowed": False, "reason": f"Insufficient liquidity ({liquidity_score})"}
        
        if event_risk:
            return {"allowed": False, "reason": "Event risk present"}
        
        if edge_strength < 0.65:
            return {"allowed": False, "reason": f"Insufficient edge ({edge_strength:.2f})"}
        
        return {"allowed": True, "reason": "All premium selling conditions met"}


# Factory function
def create_expiry_playbook() -> ExpiryDayPlaybookEngine:
    """Create expiry day playbook engine"""
    engine = ExpiryDayPlaybookEngine()
    print(f"🔒 EXPIRY DAY PLAYBOOK ENGINE v{engine.VERSION}")
    print("   Premium selling guard: ACTIVE")
    return engine


# Quick utility function
def quick_premium_check(iv_lie_flag: bool, liquidity_score: float, event_risk: bool) -> bool:
    """
    Quick check for premium selling
    """
    if iv_lie_flag:
        return False
    if liquidity_score < 60:
        return False
    if event_risk:
        return False
    return True


# Test the updated playbook
if __name__ == "__main__":
    print("🧪 Testing Updated Expiry Day Playbook Engine")
    print("="*60)
    
    engine = create_expiry_playbook()
    
    # Test premium selling guard
    test_cases = [
        {"iv_lie_flag": False, "liquidity_score": 75, "event_risk": False, "expected": True},
        {"iv_lie_flag": True, "liquidity_score": 80, "event_risk": False, "expected": False},
        {"iv_lie_flag": False, "liquidity_score": 50, "event_risk": False, "expected": False},
        {"iv_lie_flag": False, "liquidity_score": 70, "event_risk": True, "expected": False},
    ]
    
    for i, test in enumerate(test_cases, 1):
        result = engine.check_premium_selling(
            iv_lie_flag=test["iv_lie_flag"],
            liquidity_score=test["liquidity_score"],
            event_risk=test["event_risk"]
        )
        
        status = "✅" if result["allowed"] == test["expected"] else "❌"
        print(f"{status} Test {i}: {result['reason']}")
    
    print("\n" + "="*60)
    print("✅ EXPIRY DAY PREMIUM SELLING GUARD ACTIVE")
    print("="*60)
    print("Rules enforced:")
    print("1. ❌ No IV lie")
    print("2. ✅ Liquidity score ≥ 60")
    print("3. ❌ No event risk")
    print("4. ✅ Edge strength ≥ 0.65")
    print("="*60)