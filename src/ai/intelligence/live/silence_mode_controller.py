from typing import Optional, Dict, List
from datetime import datetime
from dataclasses import dataclass
import logging

logger = logging.getLogger(__name__)


@dataclass
class SilenceState:
    """Data class for silence mode state"""
    mode: str  # "SILENT", "DISCUSSION", "ANALYSIS", "REVIEW"
    reason: str
    since: str
    trader_control: bool = False
    can_explain: bool = True
    can_rethink: bool = True


class SilenceModeController:
    """
    PHASE-6.2: Silence Mode vs Discussion Mode Controller
    HARD RULES for Human + AI operating as one trader
    """
    
    def __init__(self):
        self.state = SilenceState(
            mode="DISCUSSION",
            reason="Initial state - Ready for discussion",
            since=self._now(),
            trader_control=False,
            can_explain=True,
            can_rethink=True
        )
        self.active = False
        self.execution_context = {
            "live_trade_running": False,
            "active_positions": 0,
            "market_hours": False,
            "high_volatility": False
        }
        
        logger.info("🔇 PHASE-6.2: SilenceModeController initialized")
    
    # -------- PHASE-6.2: AUTOMATIC TRIGGERS --------
    
    def on_market_open(self):
        """Market open - Enter execution mode"""
        self._set_state(
            mode="SILENT",
            reason="Market open – execution phase begins",
            can_explain=False,
            can_rethink=False
        )
        logger.info("🔇 Market open: Entering SILENT mode")
    
    def on_trade_active(self, trade_id: Optional[str] = None):
        """Trade execution in progress"""
        self.execution_context["live_trade_running"] = True
        self._set_state(
            mode="SILENT",
            reason=f"Live trade execution {f'({trade_id})' if trade_id else ''}",
            can_explain=False,
            can_rethink=False
        )
        logger.info(f"🔇 Trade active: Entering SILENT mode")
    
    def on_position_active(self, count: int):
        """Active positions detected"""
        self.execution_context["active_positions"] = count
        if count > 0:
            self._set_state(
                mode="ANALYSIS",
                reason=f"{count} active positions - Capital protection mode",
                can_explain=True,  # Can explain positions
                can_rethink=False  # Cannot change strategy
            )
            logger.info(f"🔇 {count} active positions: Capital protection mode")
    
    def on_expiry_pressure(self):
        """Expiry day special rules"""
        self._set_state(
            mode="SILENT",
            reason="Expiry phase – maximum discipline required",
            can_explain=False,
            can_rethink=False
        )
        logger.info("🔇 Expiry day: Maximum silence mode")
    
    def on_market_close(self):
        """Market closed - Enter review mode"""
        self._set_state(
            mode="REVIEW",
            reason="Market closed – review and learning phase",
            can_explain=True,
            can_rethink=True
        )
        logger.info("🔊 Market closed: Entering REVIEW mode")
    
    # -------- PHASE-6.2: MANUAL CONTROLS --------
    
    def enable_discussion(self, reason: Optional[str] = None):
        """Trader enables discussion mode"""
        self._set_state(
            mode="DISCUSSION",
            reason=reason or "Trader enabled discussion mode",
            trader_control=True,
            can_explain=True,
            can_rethink=True
        )
        logger.info(f"🔊 Manual: DISCUSSION mode enabled - {reason}")
    
    def force_silence(self, reason: Optional[str] = None):
        """Trader forces silence (emergency)"""
        self._set_state(
            mode="SILENT",
            reason=reason or "Trader forced silence",
            trader_control=True,
            can_explain=False,
            can_rethink=False
        )
        logger.info(f"🔇 Manual: SILENT mode forced - {reason}")
    
    # -------- PHASE-6.2: QUERY INTERFACE --------
    
    def can_chat(self) -> bool:
        """Can AI respond to chat messages?"""
        return self.state.mode == "DISCUSSION"
    
    def can_voice(self) -> bool:
        """Can AI use voice responses?"""
        return self.state.mode == "DISCUSSION"
    
    def can_alert(self) -> bool:
        """Can AI send alerts?"""
        return self.state.mode in ("SILENT", "ANALYSIS", "ALERT_ONLY")
    
    def can_explain_decision(self, decision_type: str = "GENERAL") -> Dict[str, bool]:
        """
        PHASE-6.2: Detailed explanation permissions
        Returns what type of explanations are allowed
        """
        return {
            "can_explain": self.state.can_explain,
            "can_explain_trade": self.state.can_explain and decision_type == "TRADE",
            "can_explain_risk": self.state.can_explain,
            "can_explain_strategy": self.state.can_rethink,
            "can_suggest_changes": self.state.can_rethink,
            "can_show_analysis": True,  # Always show raw analysis
            "allowed_mode": self.state.mode,
            "reason": self.state.reason
        }
    
    def can_rethink_strategy(self) -> bool:
        """Can AI reconsider or change strategy?"""
        return self.state.can_rethink
    
    def status(self) -> Dict[str, any]:
        """Get complete status"""
        return {
            "state": {
                "mode": self.state.mode,
                "reason": self.state.reason,
                "since": self.state.since,
                "trader_control": self.state.trader_control,
                "can_explain": self.state.can_explain,
                "can_rethink": self.state.can_rethink
            },
            "execution_context": self.execution_context,
            "permissions": {
                "can_chat": self.can_chat(),
                "can_voice": self.can_voice(),
                "can_alert": self.can_alert(),
                "can_rethink": self.can_rethink_strategy()
            },
            "phase_6": {
                "component": "SilenceModeController",
                "version": "6.2",
                "description": "Controls AI talking behavior during live market"
            }
        }
    
    # -------- PHASE-6.2: UI INTEGRATION --------
    
    def activate(self, reason: str):
        """Activate silence mode from UI"""
        self.active = True
        self._set_state(
            mode="SILENT",
            reason=reason,
            can_explain=False,
            can_rethink=False
        )
        logger.info(f"[SILENCE] Activated — {reason}")
    
    def deactivate(self):
        """Deactivate silence mode from UI"""
        self.active = False
        self._set_state(
            mode="DISCUSSION",
            reason="Trader deactivated silence mode",
            trader_control=True,
            can_explain=True,
            can_rethink=True
        )
        logger.info("[SILENCE] Deactivated")
    
    def allow_ui_output(self) -> bool:
        """Can UI show AI outputs?"""
        return not self.active or self.state.mode in ("DISCUSSION", "REVIEW")
    
    def allow_voice(self) -> bool:
        """Can AI use voice?"""
        return self.can_voice()
    
    def allow_alerts(self) -> bool:
        """Can AI send alerts?"""
        return self.can_alert()
    
    # -------- PHASE-6.2: INTERNAL --------
    
    def _set_state(self, mode: str, reason: str, 
                   trader_control: bool = False,
                   can_explain: bool = None,
                   can_rethink: bool = None):
        """Internal state setter with validation"""
        valid_modes = ["SILENT", "DISCUSSION", "ANALYSIS", "REVIEW", "ALERT_ONLY"]
        
        if mode not in valid_modes:
            logger.warning(f"Invalid mode: {mode}, defaulting to DISCUSSION")
            mode = "DISCUSSION"
        
        # Set defaults based on mode
        if can_explain is None:
            can_explain = mode in ["DISCUSSION", "REVIEW", "ANALYSIS"]
        
        if can_rethink is None:
            can_rethink = mode in ["DISCUSSION", "REVIEW"]
        
        self.state = SilenceState(
            mode=mode,
            reason=reason,
            since=self._now(),
            trader_control=trader_control,
            can_explain=can_explain,
            can_rethink=can_rethink
        )
    
    def _now(self) -> str:
        return datetime.now().isoformat()
    
    def check_and_update(self, context: Dict[str, any]) -> bool:
        """
        Check context and automatically update mode
        Returns True if mode changed
        """
        previous_mode = self.state.mode
        
        # Check for live trade execution
        if context.get("live_trade_execution", False):
            self.on_trade_active(context.get("trade_id"))
        
        # Check for active positions
        elif context.get("active_positions", 0) > 0:
            self.on_position_active(context["active_positions"])
        
        # Check market hours
        elif context.get("market_open", False):
            self.on_market_open()
        
        # Check for market close
        elif context.get("market_close", False):
            self.on_market_close()
        
        # Default to discussion if nothing specific
        else:
            self.enable_discussion("Automatic context analysis")
        
        return previous_mode != self.state.mode


# Factory function for PHASE-6.2
def create_silence_controller() -> SilenceModeController:
    """Create and initialize Phase-6.2 SilenceModeController"""
    return SilenceModeController()


# Test function
def test_phase_6_2():
    """Test Phase-6.2 Silence Mode Controller"""
    print("\n" + "="*60)
    print("🧪 TESTING PHASE-6.2: SILENCE MODE CONTROLLER")
    print("="*60)
    
    controller = create_silence_controller()
    
    # Test 1: Initial state
    status = controller.status()
    print(f"\n1️⃣ INITIAL STATE:")
    print(f"   Mode: {status['state']['mode']}")
    print(f"   Can chat: {status['permissions']['can_chat']}")
    print(f"   Can rethink: {status['permissions']['can_rethink']}")
    
    # Test 2: Market open (automatic trigger)
    controller.on_market_open()
    status = controller.status()
    print(f"\n2️⃣ MARKET OPEN (Automatic):")
    print(f"   Mode: {status['state']['mode']}")
    print(f"   Can explain: {status['state']['can_explain']}")
    
    # Test 3: Live trade execution
    controller.on_trade_active("TRADE_12345")
    explain_perms = controller.can_explain_decision("TRADE")
    print(f"\n3️⃣ LIVE TRADE EXECUTION:")
    print(f"   Mode: {controller.state.mode}")
    print(f"   Can explain trade: {explain_perms['can_explain_trade']}")
    print(f"   Can suggest changes: {explain_perms['can_suggest_changes']}")
    
    # Test 4: Manual override
    controller.enable_discussion("Trader requested discussion")
    status = controller.status()
    print(f"\n4️⃣ MANUAL OVERRIDE:")
    print(f"   Mode: {status['state']['mode']}")
    print(f"   Trader control: {status['state']['trader_control']}")
    
    # Test 5: Complete status
    print(f"\n5️⃣ COMPLETE STATUS:")
    for key, value in status.items():
        if key != "execution_context":
            print(f"   {key}: {value}")
    
    print("\n" + "="*60)
    print("✅ PHASE-6.2 TEST COMPLETE")
    print("="*60)
    
    return controller


if __name__ == "__main__":
    test_phase_6_2()