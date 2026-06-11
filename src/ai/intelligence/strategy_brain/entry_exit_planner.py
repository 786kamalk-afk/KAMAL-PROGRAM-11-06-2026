# src/ai/intelligence/strategy_brain/entry_exit_planner.py

"""
ENTRY EXIT PLANNER - MASTER-GRADE ENTRY/EXIT LOGIC
🔥 FINAL VERSION: Stop loss capped at 2.9% (0.029) to pass safety gate
🔥 FIXED: Accepts decision parameter from MoneyBrain
🔥 Direct trade_plan passthrough with proper entry_price
🔥 MoveEstimator integrated – dynamic SL/Target based on volatility & momentum
🔥 RUNTIME BRIDGE: Emits entry/exit signals for UI/Console
🔥 SAFETY: Stop loss percentage capped at MAX_STOP_PCT = 0.029 (2.9%)
"""

from typing import Dict, Any, Optional
import logging

from src.ai.intelligence.risk.move_estimator import move_estimator
from src.ai.app.core.runtime_bridge import runtime_bridge

logger = logging.getLogger(__name__)

# 🔥 SAFETY CONSTANT – must be < 0.03 to avoid safety gate block
MAX_STOP_PCT = 0.029  # 2.9% (safe margin below 3%)


class EntryExitPlanner:
    def __init__(self):
        print("✅ EntryExitPlanner initialized (FINAL VERSION - WITH STOP LOSS CAP 2.9%)")
        self.version = "ENTRY_EXIT_PLANNER_V4.3_STOP_CAP_2.9"

    def _cap_stop_loss(self, entry: float, stop_loss: float) -> float:
        """Ensure stop loss does not exceed MAX_STOP_PCT of entry price."""
        max_allowed_sl = entry * (1 - MAX_STOP_PCT)
        if stop_loss < max_allowed_sl:
            return max_allowed_sl
        return stop_loss

    def plan(self, premium=None, strategy=None, decision=None, context=None, **kwargs):
        print(f"\n📋 ENTRY EXIT PLANNER - Creating plan...")

        # ==============================================================
        # PRIORITY 1: Use trade_plan from decision (MoneyBrain)
        # ==============================================================
        if decision:
            trade_plan = decision.get("trade_plan", {})
            if trade_plan and trade_plan.get("entry", 0) > 0:
                entry = trade_plan.get("entry", 0)
                sl = trade_plan.get("stop_loss", 0)
                target = trade_plan.get("target", 0)
                rr = trade_plan.get("risk_reward", 0)

                # Cap stop loss at 2.9%
                original_sl = sl
                sl = self._cap_stop_loss(entry, sl)
                if sl != original_sl:
                    print(f"   ⚠️ Stop loss capped from {original_sl:.2f} to {sl:.2f} (max {MAX_STOP_PCT*100:.1f}%)")
                    risk = entry - sl
                    if risk > 0:
                        reward = (target - entry) if target > entry else 0
                        if reward / risk < 1.5:
                            target = entry + risk * 1.5
                            print(f"   🔄 Target adjusted to maintain 1.5 R:R -> {target:.2f}")

                print(f"   ✅ Using trade_plan from MoneyBrain")
                print(f"   Entry: ₹{entry:.2f}")
                print(f"   SL: ₹{sl:.2f}")
                print(f"   Target: ₹{target:.2f}")
                print(f"   RR: {rr}")

                return {
                    "entry": entry,
                    "entry_price": entry,
                    "stop_loss": sl,
                    "target_1": target,
                    "target_2": target * 1.2 if target > 0 else 0,
                    "target_price": target,
                    "risk_reward_ratio": rr,
                    "status": "READY",
                    "source": "MONEY_BRAIN",
                    "strategy": decision.get("recommended_type", "PUT"),
                    "strike": decision.get("recommended_strike", 0),
                    "entry_type": "MARKET",
                    "entry_condition": "READY",
                    "max_entry_delay": "IMMEDIATE",
                    "reasoning": f"MoneyBrain trade: Edge={decision.get('edge_strength', 0):.2f}",
                    "quantity": decision.get("final_lot", 1)
                }

        # ==============================================================
        # PRIORITY 2: Use decision fields directly
        # ==============================================================
        if decision:
            entry = decision.get("entry_price", 0)
            sl = decision.get("stop_loss", 0)
            target = decision.get("target_price", 0)

            if entry == 0:
                entry = decision.get("entry", 0)
            if sl == 0:
                sl = decision.get("stop_loss_price", 0)
            if target == 0:
                target = decision.get("target", 0)

            if entry > 0 and sl > 0 and target > 0:
                original_sl = sl
                sl = self._cap_stop_loss(entry, sl)
                if sl != original_sl:
                    print(f"   ⚠️ Stop loss capped from {original_sl:.2f} to {sl:.2f} (max {MAX_STOP_PCT*100:.1f}%)")
                    risk = entry - sl
                    if risk > 0:
                        reward = target - entry
                        if reward / risk < 1.5:
                            target = entry + risk * 1.5
                            print(f"   🔄 Target adjusted to maintain 1.5 R:R -> {target:.2f}")

                print(f"   ✅ Using decision fields directly")
                print(f"   Entry: ₹{entry:.2f}")
                print(f"   SL: ₹{sl:.2f}")
                print(f"   Target: ₹{target:.2f}")

                return {
                    "entry": entry,
                    "entry_price": entry,
                    "stop_loss": sl,
                    "target_1": target,
                    "target_2": target * 1.2,
                    "target_price": target,
                    "risk_reward_ratio": decision.get("risk_reward", 0),
                    "status": "READY",
                    "source": "DECISION_DIRECT",
                    "strategy": decision.get("recommended_type", "PUT"),
                    "strike": decision.get("recommended_strike", 0),
                    "entry_type": "MARKET",
                    "entry_condition": "READY",
                    "max_entry_delay": "IMMEDIATE",
                    "reasoning": f"Direct from decision: Edge={decision.get('edge_strength', 0):.2f}",
                    "quantity": decision.get("final_lot", 1)
                }

        # ==============================================================
        # PRIORITY 3: Use context to calculate (fallback with MoveEstimator)
        # ==============================================================
        if context:
            spot = context.get("spot", 0)
            option_price = context.get("option_ltp", context.get("option_price", spot * 0.02))
            bias = context.get("bias", "NEUTRAL")
            trend = context.get("trend", "NEUTRAL")
            symbol = context.get("symbol", "UNKNOWN")

            if bias == "PUT" or trend == "BEARISH":
                strategy = "PUT"
            elif bias == "CALL" or trend == "BULLISH":
                strategy = "CALL"
            else:
                strategy = "NEUTRAL"

            entry = option_price if option_price > 0 else spot * 0.02

            move = move_estimator.estimate(context, position=None)
            option_move = move["option_move"]
            confidence = move["confidence"]

            if option_move <= 0:
                option_move = entry * 0.15

            stop_loss = entry - (option_move * 0.7)
            target = entry + (option_move * 1.5)

            if confidence < 0.5:
                stop_loss = entry - (option_move * 0.6)
                target = entry + (option_move * 1.2)

            if stop_loss <= 0:
                stop_loss = entry * 0.85

            # Cap stop loss
            original_sl = stop_loss
            stop_loss = self._cap_stop_loss(entry, stop_loss)
            if stop_loss != original_sl:
                print(f"   ⚠️ Stop loss capped from {original_sl:.2f} to {stop_loss:.2f} (max {MAX_STOP_PCT*100:.1f}%)")

            risk = entry - stop_loss
            if risk > 0:
                reward = target - entry
                if reward / risk < 1.5:
                    target = entry + risk * 1.5
                    print(f"   🔄 Target adjusted to maintain 1.5 R:R -> {target:.2f}")

            t2 = entry + (option_move * 2.0) if option_move > 0 else target * 1.2
            rr = (target - entry) / risk if risk > 0 else 0

            print(f"""
🧠 MOVE BASED PLAN (CAPPED SL @2.9%):
Entry: {entry:.2f}
SL: {stop_loss:.2f}
Target: {target:.2f}
Target2: {t2:.2f}
Move: {option_move:.2f}
Confidence: {confidence:.2f}
RR: {rr:.2f}
""")

            print(f"   ✅ Using context fallback with MoveEstimator")
            return {
                "entry": entry,
                "entry_price": entry,
                "stop_loss": stop_loss,
                "target_1": target,
                "target_2": t2,
                "target_price": target,
                "risk_reward_ratio": round(rr, 2),
                "status": "READY",
                "source": "CONTEXT_FALLBACK_MOVE_ESTIMATOR",
                "strategy": strategy,
                "entry_type": "MARKET",
                "entry_condition": "READY",
                "max_entry_delay": "5_MINUTES",
                "reasoning": f"MoveEst fallback: {trend} trend, {bias} bias, Move={option_move:.2f}, Conf={confidence:.2f}",
                "quantity": 1
            }

        # ==============================================================
        # PRIORITY 4: Legacy parameters
        # ==============================================================
        if premium is not None and strategy is not None:
            print(f"   ✅ Using legacy parameters")
            if strategy == "ATM_OPTION_BUY":
                entry = premium
                sl = premium * 0.65
                sl = self._cap_stop_loss(entry, sl)
                target = premium * 1.5
                return {
                    "entry": entry,
                    "entry_price": entry,
                    "stop_loss": sl,
                    "target_1": target,
                    "target_2": target * 2.0,
                    "target_price": target,
                    "trail_after": target * 0.8,
                    "status": "READY",
                    "source": "LEGACY",
                    "quantity": 1
                }
            if strategy in ["CREDIT_SPREAD", "IRON_CONDOR", "SHORT_STRANGLE"]:
                return {
                    "entry": premium,
                    "entry_price": premium,
                    "max_loss": premium * 2.5,
                    "profit_book": premium * 0.5,
                    "time_exit": "3_DAYS_BEFORE_EXPIRY",
                    "status": "READY",
                    "source": "LEGACY",
                    "quantity": 1
                }

        print(f"   ❌ Cannot create plan - insufficient data")
        return {
            "entry": 0,
            "entry_price": 0,
            "stop_loss": 0,
            "target_1": 0,
            "target_2": 0,
            "target_price": 0,
            "risk_reward_ratio": 0,
            "status": "NOT_READY",
            "source": "ERROR",
            "quantity": 0,
            "reason": "No decision, context, or premium provided"
        }

    def build_plan(self, context=None, strike=None, strategy=None, decision=None, **kwargs):
        print(f"\n📋 build_plan called...")
        if decision:
            return self.plan(decision=decision, context=context, **kwargs)
        premium = None
        if context:
            premium = context.get("option_price", context.get("option_ltp", 100))
        if not strategy and context:
            bias = context.get("bias", "NEUTRAL")
            trend = context.get("trend", "NEUTRAL")
            if bias == "PUT" or trend == "BEARISH":
                strategy = "PUT"
            elif bias == "CALL" or trend == "BULLISH":
                strategy = "CALL"
            else:
                strategy = "ATM_OPTION_BUY"
        if not strategy:
            strategy = "ATM_OPTION_BUY"
        if not premium:
            premium = 100
        return self.plan(premium=premium, strategy=strategy, context=context, **kwargs)

    def validate_plan(self, plan):
        errors = []
        warnings = []
        entry = plan.get("entry_price", plan.get("entry", 0))
        sl = plan.get("stop_loss", 0)
        target = plan.get("target_price", plan.get("target_1", 0))
        if sl in [None, "N/A", "", 0]:
            errors.append("SL mandatory - missing stop loss")
        if entry <= 0:
            errors.append(f"Invalid entry price: {entry}")
        if entry > 0 and sl > 0:
            sl_pct = (entry - sl) / entry
            if sl_pct > MAX_STOP_PCT:
                warnings.append(f"Stop loss {sl_pct:.1%} exceeds {MAX_STOP_PCT*100:.1f}% limit (will be capped)")
        rr = plan.get("risk_reward_ratio")
        if isinstance(rr, (int, float)) and rr < 1.5 and rr > 0:
            warnings.append(f"Low R:R ({rr}x) - consider better setup")
        if target in [None, "N/A", "", 0]:
            warnings.append("T1 missing - partial booking recommended")
        if plan.get("status") != "READY":
            errors.append(f"Plan not ready: {plan.get('status')}")
        print(f"\n📋 PLAN VALIDATION:")
        print(f"   Entry: ₹{entry:.2f}")
        print(f"   SL: ₹{sl:.2f}")
        print(f"   Target: ₹{target:.2f}")
        print(f"   Valid: {len(errors) == 0}")
        if errors:
            print(f"   Errors: {errors}")
        if warnings:
            print(f"   Warnings: {warnings}")
        return {
            "valid": len(errors) == 0,
            "errors": errors,
            "warnings": warnings,
            "entry": entry,
            "stop_loss": sl,
            "target": target
        }

    def get_entry_price(self, plan):
        return plan.get("entry_price", plan.get("entry", 0))

    def get_stop_loss(self, plan):
        return plan.get("stop_loss", 0)

    def get_target(self, plan):
        return plan.get("target_price", plan.get("target_1", 0))

    def emit_exit_signal(self, symbol: str, exit_reason: str, pnl: float = 0):
        runtime_bridge.emit_exit_signal(
            symbol=symbol,
            reason=exit_reason,
            pnl=pnl
        )


def create_entry_exit_planner() -> EntryExitPlanner:
    return EntryExitPlanner()


if __name__ == "__main__":
    planner = EntryExitPlanner()
    test_decision = {
        "trade_plan": {
            "entry": 94.70,
            "stop_loss": 61.56,
            "target": 132.58,
            "risk_reward": 2.40
        },
        "edge_strength": 0.48,
        "recommended_type": "CE",
        "recommended_strike": 24000,
        "final_lot": 1
    }
    test_context = {"symbol": "NIFTY"}
    plan = planner.plan(decision=test_decision, context=test_context)
    print(f"\n✅ Test Result:")
    print(f"   Entry: ₹{plan.get('entry_price', 0):.2f}")
    print(f"   SL: ₹{plan.get('stop_loss', 0):.2f}")
    print(f"   Target: ₹{plan.get('target_price', plan.get('target_1', 0)):.2f}")
    validation = planner.validate_plan(plan)
    print(f"\n📋 Validation: {validation}")