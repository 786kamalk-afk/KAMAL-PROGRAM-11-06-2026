# src/ai/intelligence/options/expiry_day_killer_mode.py

from datetime import datetime, time
from typing import Dict, List, Optional, Any


class ExpiryDayKillerMode:
    """
    EXPIRY DAY GOVERNOR (VERY IMPORTANT)
    
    RULE (LOCKED):
    ❌ Expiry ≠ always silent
    ✅ Expiry = only predefined safe structures
    """

    VERSION = "2.0"
    
    # ✅ ALLOWED EXPIRY DAY STRATEGIES
    ALLOWED_EXPIRY_STRATEGIES = [
        "HEDGE_PREMIUM_SELLING",
        "DEFINED_RISK_CALENDAR",
        "LOW_GAMMA_SPREAD",
        "IRON_CONDOR_LOW_WIDTH",
        "SHORT_STRANGLE_WIDE",
        "VERTICAL_SPREAD_DEFINED",
        "RATIO_SPREAD_HEDGED",
        "DIAGONAL_POSITIVE_THETA"
    ]
    
    # ❌ FORBIDDEN EXPIRY DAY STRATEGIES
    FORBIDDEN_EXPIRY_STRATEGIES = [
        "NAKED_CALL",
        "NAKED_PUT",
        "LONG_STRADDLE",
        "LONG_STRANGLE",
        "HIGH_GAMMA_PLAY",
        "LOTTO_BUY",
        "DEEP_OTM_BUY",
        "UNCOVERED_SHORT",
        "FADE_EXPIRY_PIN"
    ]

    def __init__(self):
        self.rules_triggered: List[str] = []
        self.allow_trade = True
        self.block_reason = ""
        
        print(f"🔒 EXPIRY DAY KILLER MODE v{self.VERSION}")
        print(f"   Allowed strategies: {len(self.ALLOWED_EXPIRY_STRATEGIES)}")
        print(f"   Forbidden strategies: {len(self.FORBIDDEN_EXPIRY_STRATEGIES)}")

    # -------------------------------------------------
    # MAIN EVALUATION
    # -------------------------------------------------
    def evaluate(
        self,
        *,
        symbol: str,
        expiry_type: str,        # WEEKLY / MONTHLY
        time_now: datetime,
        spot_price: float,
        atm_strike: float,
        live_flags: Dict,
        # 🆕 NEW: Strategy validation
        proposed_strategy: Optional[str] = None,
        strategy_metadata: Optional[Dict] = None
    ) -> Dict:

        self.rules_triggered.clear()
        self.allow_trade = True
        self.block_reason = ""

        # ======================================================
        # 🔒 CHECK 1: EARLY EXPIRY NOISE (9:15–10:15)
        # ======================================================
        if self._early_noise(time_now):
            self._block("EARLY_EXPIRY_NOISE", "Market finding equilibrium")

        # ======================================================
        # 🔒 CHECK 2: ATM GRAVITY (Pinning behavior)
        # ======================================================
        if self._atm_gravity(spot_price, atm_strike, expiry_type):
            self._flag("ATM_PINNING_ACTIVE", "Spot gravitating toward ATM")

        # ======================================================
        # 🔒 CHECK 3: PREMIUM CHASING TRAP
        # ======================================================
        if live_flags.get("premium_spike", False):
            self._block("PREMIUM_CHASING_TRAP", "Avoid chasing inflated premiums")

        # ======================================================
        # 🔒 CHECK 4: OTM LOTTERY BEHAVIOR
        # ======================================================
        if live_flags.get("deep_otm_focus", False):
            self._block("OTM_LOTTERY_TRAP", "Deep OTM is expiry day lottery")

        # ======================================================
        # 🔒 CHECK 5: WEEKLY EXPIRY STRICTNESS
        # ======================================================
        if expiry_type == "WEEKLY":
            self._weekly_rules(live_flags)

        # ======================================================
        # 🔒 CHECK 6: STRATEGY VALIDATION (NEW - MOST IMPORTANT)
        # ======================================================
        if proposed_strategy:
            strategy_check = self._validate_strategy(
                proposed_strategy, 
                strategy_metadata or {}
            )
            
            if not strategy_check["allowed"]:
                self._block(
                    strategy_check["rule"], 
                    strategy_check["reason"]
                )

        # ======================================================
        # 🔒 CHECK 7: AFTERNOON DECAY WINDOW (1:30–2:45)
        # ======================================================
        decay_window = self._decay_window(time_now)
        if decay_window["active"]:
            self._flag("THETA_DECAY_WINDOW", "Theta acceleration active")

        # ======================================================
        # 🔒 CHECK 8: LAST HOUR CHAOS (2:30–3:30)
        # ======================================================
        if self._last_hour_chaos(time_now):
            self._block("LAST_HOUR_CHAOS", "Gamma and theta extremes - avoid")

        # ======================================================
        # 🔒 CHECK 9: SIZE DISCIPLINE FOR EXPIRY
        # ======================================================
        if self.allow_trade:
            self._flag("REDUCED_SIZE_ENFORCED", "Expiry day: half normal size")

        # -------------------------------------------------
        # OUTPUT
        # -------------------------------------------------
        return {
            "mode": "EXPIRY_DAY_KILLER",
            "expiry_type": expiry_type,
            "trade_allowed": self.allow_trade,
            "block_reason": self.block_reason if not self.allow_trade else "",
            "allowed_bias": self._allowed_bias(),
            "decay_window": decay_window,
            "rules_triggered": self.rules_triggered,
            "discipline_note": self._discipline_note(),
            "allowed_strategies": self.ALLOWED_EXPIRY_STRATEGIES if self.allow_trade else [],
            "forbidden_strategies": self.FORBIDDEN_EXPIRY_STRATEGIES,
            "timestamp": datetime.now().isoformat(),
            "version": self.VERSION
        }

    # -------------------------------------------------
    # INTERNAL RULES
    # -------------------------------------------------
    def _block(self, rule: str, reason: str):
        self.rules_triggered.append(f"BLOCK:{rule}")
        self.allow_trade = False
        self.block_reason = reason

    def _flag(self, rule: str, note: str = ""):
        self.rules_triggered.append(f"FLAG:{rule}")
        # Flag doesn't block, just warns

    def _early_noise(self, time_now: datetime) -> bool:
        return time(9, 15) <= time_now.time() <= time(10, 15)

    def _atm_gravity(self, spot: float, atm: float, expiry_type: str) -> bool:
        distance = abs(spot - atm)
        threshold = 40 if expiry_type == "WEEKLY" else 60
        return distance <= threshold

    def _weekly_rules(self, live_flags: Dict):
        if live_flags.get("aggressive_entry", False):
            self._block("WEEKLY_EXPIRY_AGGRESSION", "Weekly expiry punishes aggression")

        if live_flags.get("fast_scalping", False):
            self._block("WEEKLY_OVERTRADING", "Weekly expiry hates overtrading")

    def _decay_window(self, time_now: datetime) -> Dict:
        in_window = time(13, 30) <= time_now.time() <= time(14, 45)
        return {
            "active": in_window,
            "note": "Theta accelerates here" if in_window else "No decay edge now",
            "action": "FADE_PREMIUM" if in_window else "WAIT"
        }

    def _last_hour_chaos(self, time_now: datetime) -> bool:
        return time(14, 30) <= time_now.time() <= time(15, 30)

    def _validate_strategy(self, strategy: str, metadata: Dict[str, Any]) -> Dict[str, Any]:
        """
        🔥 MOST IMPORTANT CHECK
        Validate if strategy is allowed on expiry day
        """
        # Check forbidden strategies
        if strategy in self.FORBIDDEN_EXPIRY_STRATEGIES:
            return {
                "allowed": False,
                "rule": "FORBIDDEN_STRATEGY",
                "reason": f"'{strategy}' is forbidden on expiry day"
            }
        
        # Check allowed strategies
        if strategy in self.ALLOWED_EXPIRY_STRATEGIES:
            # Additional checks for specific allowed strategies
            if strategy == "HEDGE_PREMIUM_SELLING":
                if metadata.get("hedge_ratio", 1.0) < 0.5:
                    return {
                        "allowed": False,
                        "rule": "INADEQUATE_HEDGE",
                        "reason": "Hedge premium selling requires adequate hedge ratio (>0.5)"
                    }
            
            elif strategy == "LOW_GAMMA_SPREAD":
                if metadata.get("gamma_exposure", 0) > 0.1:
                    return {
                        "allowed": False,
                        "rule": "HIGH_GAMMA_RISK",
                        "reason": "Low gamma spread requires gamma < 0.1"
                    }
            
            return {
                "allowed": True,
                "rule": "STRATEGY_ALLOWED",
                "reason": f"'{strategy}' is allowed on expiry day"
            }
        
        # Unknown strategy - default to block
        return {
            "allowed": False,
            "rule": "UNKNOWN_STRATEGY",
            "reason": f"Unknown strategy '{strategy}' - default to BLOCK on expiry"
        }

    def _allowed_bias(self) -> List[str]:
        if not self.allow_trade:
            return ["NO_TRADE"]
        
        return [
            "WAIT_FOR_DECAY",
            "SELL_STRENGTH_NOT_WEAKNESS",
            "ATM_RANGE_RESPECT",
            "SMALL_POSITION_ONLY",
            "DEFINED_RISK_ONLY",
            "THETA_POSITIVE_ONLY"
        ]

    def _discipline_note(self) -> str:
        if not self.allow_trade:
            return "Expiry discipline blocked trade"
        
        if any(r.startswith("BLOCK") for r in self.rules_triggered):
            return "Expiry punishes impatience"
        
        return "Expiry rewards patience and defined-risk strategies"

    def is_strategy_allowed(self, strategy: str, metadata: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Public method to check if a strategy is allowed on expiry day
        """
        return self._validate_strategy(strategy, metadata or {})


# Factory function
def create_expiry_day_killer() -> ExpiryDayKillerMode:
    """Create expiry day killer governor"""
    killer = ExpiryDayKillerMode()
    
    print("\n" + "="*80)
    print("🔒 EXPIRY DAY GOVERNOR CREATED")
    print("="*80)
    print("RULES LOCKED:")
    print("1. Expiry ≠ always silent")
    print("2. Expiry = only predefined safe structures")
    print("="*80)
    
    return killer


# Utility function for quick validation
def validate_expiry_day_trade(
    is_expiry_day: bool,
    strategy: str,
    strategy_metadata: Dict[str, Any] = None
) -> Dict[str, Any]:
    """
    Quick validation function for trade decisions
    """
    if not is_expiry_day:
        return {
            "allowed": True,
            "reason": "Not expiry day",
            "action": "PROCEED"
        }
    
    killer = ExpiryDayKillerMode()
    result = killer.is_strategy_allowed(strategy, strategy_metadata or {})
    
    if not result["allowed"]:
        return {
            "decision": "NO_TRADE",
            "reason": f"Expiry day unsafe structure blocked: {result['reason']}",
            "allowed_strategies": killer.ALLOWED_EXPIRY_STRATEGIES
        }
    
    return {
        "decision": "ALLOW",
        "reason": f"Strategy '{strategy}' allowed on expiry day",
        "allowed_strategies": killer.ALLOWED_EXPIRY_STRATEGIES,
        "action": "PROCEED_WITH_CAUTION"
    }


if __name__ == "__main__":
    # Test the expiry day governor
    print("🧪 Testing Expiry Day Governor")
    print("-" * 50)
    
    # Test cases
    test_cases = [
        {"strategy": "NAKED_CALL", "allowed": False},
        {"strategy": "LONG_STRADDLE", "allowed": False},
        {"strategy": "HEDGE_PREMIUM_SELLING", "allowed": True},
        {"strategy": "LOW_GAMMA_SPREAD", "allowed": True},
        {"strategy": "IRON_CONDOR_LOW_WIDTH", "allowed": True},
        {"strategy": "DEEP_OTM_BUY", "allowed": False},
    ]
    
    killer = create_expiry_day_killer()
    
    for test in test_cases:
        result = killer.is_strategy_allowed(test["strategy"])
        status = "✅" if result["allowed"] == test["allowed"] else "❌"
        print(f"{status} {test['strategy']:25} → Allowed: {result['allowed']:5} | Reason: {result['reason']}")
    
    print("\n" + "="*80)
    print("✅ EXPIRY DAY GOVERNOR TEST COMPLETE")
    print("="*80)