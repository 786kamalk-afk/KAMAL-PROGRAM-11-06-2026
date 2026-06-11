# src/ai/intelligence/live/live_trade_support_facade.py

from datetime import datetime
from typing import Dict, Optional

from ai.intelligence.live.execution_safety_gate import ExecutionSafetyGate
from ai.intelligence.live.live_market_conversation_controller import LiveMarketConversationController
from ai.intelligence.live.live_position_intelligence import LivePositionIntelligence
from ai.intelligence.options.expiry_day_killer_mode import ExpiryDayKillerMode


class LiveTradeSupportFacade:
    """
    LIVE TRADE SUPPORT FACADE

    Role:
    - Single entry point for live trade intelligence
    - Aggregates strike, expiry, rate, timing, risk, position logic
    - Returns CONSOLIDATED guidance (no execution authority)
    """

    VERSION = "1.0"

    def __init__(self):
        self.conversation = LiveMarketConversationController()
        self.safety_gate = ExecutionSafetyGate()
        self.expiry_engine = ExpiryDayKillerMode()
        self.position_engine = LivePositionIntelligence()

    # -------------------------------------------------
    # PRE-EXECUTION CHECK (LAST SECOND)
    # -------------------------------------------------
    def pre_execution_check(
        self,
        *,
        symbol: str,
        option_type: str,
        strike: float,
        price: float,
        expiry_type: str,
        is_expiry_day: bool,
        time_now: datetime,
        plan_context: Dict,
        risk_context: Dict,
        live_flags: Dict
    ) -> Dict:

        gate = self.safety_gate.check(
            symbol=symbol,
            option_type=option_type,
            strike=strike,
            price=price,
            expiry_type=expiry_type,
            is_expiry_day=is_expiry_day,
            time_now=time_now,
            plan_context=plan_context,
            risk_context=risk_context,
            live_flags=live_flags
        )

        expiry = self.expiry_engine.evaluate(
            symbol=symbol,
            expiry_type=expiry_type,
            time_now=time_now,
            spot_price=live_flags.get("spot_price", 0),
            atm_strike=live_flags.get("atm_strike", strike),
            live_flags=live_flags
        )

        return {
            "decision_gate": gate,
            "expiry_context": expiry
        }

    # -------------------------------------------------
    # LIVE POSITION SUPPORT
    # -------------------------------------------------
    def manage_open_position(
        self,
        *,
        symbol: str,
        option_type: str,
        strike: float,
        entry_price: float,
        current_price: float,
        quantity: int,
        spot_price: float,
        atm_strike: float,
        expiry_type: str,
        days_to_expiry: int,
        time_now: datetime,
        greeks: Dict,
        live_flags: Dict
    ) -> Dict:

        return self.position_engine.evaluate_position(
            symbol=symbol,
            option_type=option_type,
            strike=strike,
            entry_price=entry_price,
            current_price=current_price,
            quantity=quantity,
            spot_price=spot_price,
            atm_strike=atm_strike,
            expiry_type=expiry_type,
            days_to_expiry=days_to_expiry,
            time_now=time_now,
            greeks=greeks,
            live_flags=live_flags
        )

    # -------------------------------------------------
    # QUICK LIVE CONFIRMATIONS (CHAT / VOICE)
    # -------------------------------------------------
    def quick_confirm(self, text: str, intent: str) -> Dict:
        return self.conversation.process_input(text=text, intent=intent)

    # -------------------------------------------------
    # AUTO ALERTS (SYSTEM PUSH)
    # -------------------------------------------------
    def push_alert(self, alert_type: str, message: str) -> Dict:
        return self.conversation.auto_alert(alert_type, message)

    # -------------------------------------------------
    # EXPORT SESSION (FOR MEMORY / REVIEW)
    # -------------------------------------------------
    def export_live_session(self) -> Dict:
        return {
            "conversation": self.conversation.export_live_session(),
            "positions": self.position_engine.export_position_log()
        }
