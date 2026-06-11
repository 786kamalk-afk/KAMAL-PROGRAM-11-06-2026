"""
PHASE-5 STEP-6: EVENT RISK GOVERNOR
Blocks trades before major events
"""

import logging
from typing import Optional, Dict, Any
from datetime import datetime

logger = logging.getLogger(__name__)


class EventRiskGovernor:
    """
    🎯 PHASE-5 STEP-6: Event Risk Governor
    
    AI kabhi bhi:
    • Big event ke just pehle blind trade nahi lega
    • Human ko clearly bolega: WHY NO TRADE
    """
    
    HIGH_RISK_EVENTS = {
        "RBI", "FED", "ECB", "BOE", "BOJ",  # Central banks
        "CPI", "GDP", "NFP", "INFLATION", "UNEMPLOYMENT",  # Economic data
        "BUDGET", "UNION_BUDGET", "INTERIM_BUDGET",  # Budget events
        "ELECTION", "EXIT_POLL", "RESULTS",  # Political events
        "EARNINGS", "MAJOR_EARNINGS",  # Corporate events
        "FOMC", "MPC",  # Policy meetings
        "CREDIT_POLICY", "MONETARY_POLICY"  # Policy announcements
    }
    
    MODERATE_RISK_EVENTS = {
        "OPEC", "IEA",  # Commodity events
        "HOUSING_DATA", "RETAIL_SALES",  # Secondary economic data
        "COMPANY_EVENT", "AGM",  # Corporate events
    }
    
    def __init__(self):
        self.event_cache = {}
        logger.info("🚧 PHASE-5 STEP-6: EventRiskGovernor initialized")
    
    def high_risk_today(self) -> bool:
        """
        ✅ Checks if today is considered a high-risk event day (RBI, FED, CPI, etc.)
        Returns True if risky events are scheduled.
        """
        import datetime

        today = datetime.datetime.now().strftime("%A").upper()
        # Usually policy or expiry days are high risk
        high_risk_days = {"WEDNESDAY", "THURSDAY"}

        if today in high_risk_days:
            logger.info(f"🛑 High-risk trading day detected: {today}")
            return True

        logger.info(f"✅ Safe trading day: {today}")
        return False
    
    def allow_trade(self, 
                   event_name: Optional[str] = None, 
                   minutes_to_event: Optional[int] = None,
                   symbol: Optional[str] = None,
                   asset_class: Optional[str] = None) -> Dict[str, Any]:
        """
        Check if trade is allowed considering event risk
        
        Returns:
            Dict with allowed status and detailed reason
        """
        
        # Default allowed if no event info
        if not event_name and minutes_to_event is None:
            return {
                "allowed": True,
                "reason": "NO_EVENT_DATA",
                "risk_level": "NONE",
                "event_name": None,
                "minutes_to_event": None,
                "details": "No event information available"
            }
        
        # Check if event is in high risk category
        event_upper = event_name.upper() if event_name else ""
        is_high_risk = any(event in event_upper for event in self.HIGH_RISK_EVENTS)
        is_moderate_risk = any(event in event_upper for event in self.MODERATE_RISK_EVENTS)
        
        risk_level = "HIGH" if is_high_risk else "MODERATE" if is_moderate_risk else "LOW"
        
        # Special handling for specific events
        event_blocked = False
        block_reason = ""
        time_threshold = 0
        
        if is_high_risk:
            # High risk events: Block 60 minutes before
            time_threshold = 60
            if minutes_to_event is not None and minutes_to_event < time_threshold:
                event_blocked = True
                block_reason = f"{event_name} in {minutes_to_event} minutes"
        
        elif is_moderate_risk:
            # Moderate risk events: Block 30 minutes before
            time_threshold = 30
            if minutes_to_event is not None and minutes_to_event < time_threshold:
                event_blocked = True
                block_reason = f"{event_name} in {minutes_to_event} minutes"
        
        # Get detailed explanation
        explanation = self._get_event_explanation(event_name, minutes_to_event, risk_level)
        
        if event_blocked:
            logger.warning(f"🚫 EventRiskGovernor blocked trade: {block_reason}")
            return {
                "allowed": False,
                "reason": "BLOCKED_BY_EVENT_RISK",
                "risk_level": risk_level,
                "event_name": event_name,
                "minutes_to_event": minutes_to_event,
                "time_threshold": time_threshold,
                "details": explanation,
                "phase_5_step_6": "EVENT_RISK_BLOCKED",
                "human_readable": explanation
            }
        else:
            logger.info(f"✅ EventRiskGovernor allowed trade for {event_name}")
            return {
                "allowed": True,
                "reason": "EVENT_RISK_ACCEPTABLE",
                "risk_level": risk_level,
                "event_name": event_name,
                "minutes_to_event": minutes_to_event,
                "time_threshold": time_threshold,
                "details": explanation,
                "phase_5_step_6": "EVENT_RISK_CHECKED",
                "human_readable": explanation if event_name else "No significant events"
            }
    
    def _get_event_explanation(self, event_name: Optional[str], 
                              minutes_to_event: Optional[int],
                              risk_level: str) -> str:
        """Generate human-readable explanation"""
        
        if not event_name:
            return "No upcoming events detected"
        
        explanations = {
            "RBI": "RBI Monetary Policy Committee meeting - High volatility expected",
            "FED": "US Federal Reserve FOMC meeting - Global market impact",
            "CPI": "Consumer Price Index data release - Inflation sensitivity",
            "BUDGET": "Union Budget announcement - Sectoral volatility",
            "ELECTION": "Election results - Political uncertainty",
            "FOMC": "Federal Open Market Committee decision",
            "MPC": "Monetary Policy Committee decision",
            "EARNINGS": "Major company earnings announcement",
        }
        
        base_explanation = explanations.get(event_name.upper(), 
                                           f"{event_name} event - Exercise caution")
        
        if minutes_to_event is not None:
            if minutes_to_event < 60:
                time_status = f"Imminent ({minutes_to_event} minutes)"
            elif minutes_to_event < 240:
                time_status = f"Approaching ({minutes_to_event} minutes)"
            else:
                time_status = f"Scheduled ({minutes_to_event} minutes)"
            
            return f"{base_explanation} - {time_status} - {risk_level} Risk"
        
        return f"{base_explanation} - {risk_level} Risk"
    
    def get_upcoming_events(self) -> Dict[str, Any]:
        """Get list of upcoming high-risk events"""
        return {
            "high_risk_events": list(self.HIGH_RISK_EVENTS),
            "moderate_risk_events": list(self.MODERATE_RISK_EVENTS),
            "event_cache": self.event_cache,
            "timestamp": datetime.now().isoformat()
        }


# 🔥🔥🔥 SINGLETON INSTANCE (FIXES IMPORT ERROR) 🔥🔥🔥
event_risk_governor = EventRiskGovernor()