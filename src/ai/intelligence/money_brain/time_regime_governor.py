"""
Time Regime Governor - Time-based trading restrictions
Blocks trades during dangerous time periods
"""

from datetime import datetime, time
from typing import Dict, Any, Optional
import random


class TimeRegimeGovernor:
    """
    Time-based regime governor for institutional trading discipline
    Prevents trading during dangerous time periods
    """
    
    def __init__(self):
        self.name = "Time Regime Governor"
        self.version = "2.0"
        print(f"⏰ {self.name} v{self.version} Initialized")
        
        # Dangerous time periods (in market hours)
        self.DANGEROUS_PERIODS = [
            {"start": "09:15", "end": "09:45", "name": "MARKET_OPEN_CHAOS", "block_level": "HIGH"},
            {"start": "10:30", "end": "11:00", "name": "GAP_FILL_PHASE", "block_level": "MEDIUM"},
            {"start": "14:30", "end": "15:00", "name": "EXPIRY_CRUSH", "block_level": "HIGH"},
            {"start": "15:00", "end": "15:30", "name": "END_OF_DAY_CHOP", "block_level": "MEDIUM"}
        ]
        
        # Expiry day special rules
        self.EXPIRY_DAY_BLOCKS = [
            {"start": "10:00", "end": "12:00", "name": "THETA_ACCELERATION", "block_level": "HIGH"},
            {"start": "14:30", "end": "15:30", "name": "EXPIRY_CHAOS", "block_level": "HIGH"}
        ]
        
        # Regime types and their characteristics
        self.REGIMES = {
            "HIGH_PROBABILITY": {
                "description": "High probability setup time",
                "confidence_boost": 1.2,
                "allowed_markets": ["NIFTY", "BANKNIFTY", "CRUDEOIL", "GOLD"],
                "blocked_markets": [],
                "edge_threshold": 0.55
            },
            "LOW_PROBABILITY": {
                "description": "Low probability, high noise time",
                "confidence_boost": 0.8,
                "allowed_markets": ["NIFTY"],
                "blocked_markets": ["BANKNIFTY", "CRUDEOIL"],
                "edge_threshold": 0.7
            },
            "DANGEROUS": {
                "description": "Dangerous time - avoid trading",
                "confidence_boost": 0.3,
                "allowed_markets": [],
                "blocked_markets": ["NIFTY", "BANKNIFTY", "CRUDEOIL", "GOLD"],
                "edge_threshold": 0.9
            }
        }
    
    def get_time_regime(self, current_time_str: Optional[str] = None) -> Dict[str, Any]:
        """
        Get current time regime based on time of day
        
        Args:
            current_time_str: Time in HH:MM format, defaults to current time
            
        Returns:
            Dict with regime info
        """
        if current_time_str:
            current_time = datetime.strptime(current_time_str, "%H:%M").time()
        else:
            current_time = datetime.now().time()
        
        # Convert to minutes for easy comparison
        current_minutes = current_time.hour * 60 + current_time.minute
        
        # Check if in dangerous period
        for period in self.DANGEROUS_PERIODS:
            start_minutes = self._time_to_minutes(period["start"])
            end_minutes = self._time_to_minutes(period["end"])
            
            if start_minutes <= current_minutes <= end_minutes:
                regime = self.REGIMES["DANGEROUS"]
                return {
                    "regime": "DANGEROUS",
                    "name": period["name"],
                    "confidence_boost": regime["confidence_boost"],
                    "allowed_markets": regime["allowed_markets"],
                    "blocked_markets": regime["blocked_markets"],
                    "edge_threshold": regime["edge_threshold"],
                    "description": f"Dangerous period: {period['name']}",
                    "time_left_minutes": end_minutes - current_minutes,
                    "human_readable": f"⚠️  {period['name']} - Avoid trading"
                }
        
        # Check for expiry day blocks (Thursday)
        if datetime.now().weekday() == 3:  # Thursday (NIFTY expiry)
            for block in self.EXPIRY_DAY_BLOCKS:
                start_minutes = self._time_to_minutes(block["start"])
                end_minutes = self._time_to_minutes(block["end"])
                
                if start_minutes <= current_minutes <= end_minutes:
                    regime = self.REGIMES["DANGEROUS"]
                    return {
                        "regime": "DANGEROUS",
                        "name": block["name"],
                        "confidence_boost": regime["confidence_boost"],
                        "allowed_markets": [],
                        "blocked_markets": ["NIFTY", "BANKNIFTY"],
                        "edge_threshold": 0.9,
                        "description": f"Expiry day danger: {block['name']}",
                        "time_left_minutes": end_minutes - current_minutes,
                        "human_readable": f"🚫 EXPIRY DAY: {block['name']} - No index trades"
                    }
        
        # Default regimes based on time
        if 9.5 * 60 <= current_minutes <= 10.5 * 60:  # 09:30 - 10:30
            regime = self.REGIMES["HIGH_PROBABILITY"]
            return {
                "regime": "HIGH_PROBABILITY",
                "name": "MORNING_SESSION",
                "confidence_boost": regime["confidence_boost"],
                "allowed_markets": regime["allowed_markets"],
                "blocked_markets": regime["blocked_markets"],
                "edge_threshold": regime["edge_threshold"],
                "description": "Morning session - Good for trend trades",
                "human_readable": "✅ Good trading time"
            }
        elif 13.5 * 60 <= current_minutes <= 14.5 * 60:  # 13:30 - 14:30
            regime = self.REGIMES["HIGH_PROBABILITY"]
            return {
                "regime": "HIGH_PROBABILITY",
                "name": "POST_LUNCH_SESSION",
                "confidence_boost": regime["confidence_boost"],
                "allowed_markets": regime["allowed_markets"],
                "blocked_markets": regime["blocked_markets"],
                "edge_threshold": regime["edge_threshold"],
                "description": "Post-lunch session - Good for continuation",
                "human_readable": "✅ Good trading time"
            }
        else:
            regime = self.REGIMES["LOW_PROBABILITY"]
            return {
                "regime": "LOW_PROBABILITY",
                "name": "REGULAR_SESSION",
                "confidence_boost": regime["confidence_boost"],
                "allowed_markets": regime["allowed_markets"],
                "blocked_markets": regime["blocked_markets"],
                "edge_threshold": regime["edge_threshold"],
                "description": "Regular session - Trade with caution",
                "human_readable": "⚠️  Trade with caution"
            }
    
    def allow_trade(self, 
                    market: str, 
                    current_time_str: Optional[str] = None,
                    expiry_day: bool = False) -> Dict[str, Any]:
        """
        Check if trading is allowed for given market at current time
        
        Args:
            market: Market name (NIFTY, BANKNIFTY, etc.)
            current_time_str: Time in HH:MM format
            expiry_day: Whether it's expiry day
            
        Returns:
            Dict with permission info
        """
        regime = self.get_time_regime(current_time_str)
        
        # Override for expiry day
        if expiry_day and market in ["NIFTY", "BANKNIFTY"]:
            return {
                "allowed": False,
                "reason": "INDEX_EXPIRY_DAY",
                "human_readable": "🚫 Index expiry day - No index trades",
                "regime": regime["regime"],
                "confidence": regime["confidence_boost"]
            }
        
        if market in regime["blocked_markets"]:
            return {
                "allowed": False,
                "reason": "MARKET_BLOCKED_BY_TIME_REGIME",
                "human_readable": f"⏰ {regime['description']} - {market} blocked",
                "regime": regime["regime"],
                "confidence": regime["confidence_boost"]
            }
        
        if regime["regime"] == "DANGEROUS":
            return {
                "allowed": False,
                "reason": "DANGEROUS_TIME_PERIOD",
                "human_readable": f"⚠️  Dangerous period: {regime.get('name', 'Unknown')}",
                "regime": regime["regime"],
                "confidence": regime["confidence_boost"]
            }
        
        return {
            "allowed": True,
            "reason": "ALLOWED_BY_TIME_REGIME",
            "human_readable": f"✅ {regime['human_readable']}",
            "regime": regime["regime"],
            "confidence": regime["confidence_boost"],
            "edge_threshold": regime["edge_threshold"],
            "confidence_boost": regime["confidence_boost"]
        }
    
    def get_current_regime_info(self) -> Dict[str, Any]:
        """Get comprehensive current regime info"""
        regime = self.get_time_regime()
        
        return {
            "current_time": datetime.now().strftime("%H:%M"),
            "regime": regime["regime"],
            "regime_name": regime["name"],
            "description": regime["description"],
            "allowed_markets": regime["allowed_markets"],
            "blocked_markets": regime["blocked_markets"],
            "edge_threshold": regime["edge_threshold"],
            "confidence_boost": regime["confidence_boost"],
            "human_readable": regime["human_readable"],
            "is_expiry_day": datetime.now().weekday() == 3,
            "is_market_hours": self._is_market_hours(),
            "dangerous_periods": self._get_upcoming_dangerous_periods()
        }
    
    def _time_to_minutes(self, time_str: str) -> int:
        """Convert HH:MM string to minutes"""
        hours, minutes = map(int, time_str.split(":"))
        return hours * 60 + minutes
    
    def _is_market_hours(self) -> bool:
        """Check if current time is within market hours"""
        current = datetime.now().time()
        market_open = time(9, 15)
        market_close = time(15, 30)
        return market_open <= current <= market_close
    
    def _get_upcoming_dangerous_periods(self) -> list:
        """Get upcoming dangerous periods"""
        current_time = datetime.now().time()
        current_minutes = current_time.hour * 60 + current_time.minute
        
        upcoming = []
        for period in self.DANGEROUS_PERIODS:
            start_minutes = self._time_to_minutes(period["start"])
            if start_minutes > current_minutes:
                upcoming.append({
                    "name": period["name"],
                    "start": period["start"],
                    "end": period["end"],
                    "minutes_until": start_minutes - current_minutes,
                    "block_level": period["block_level"]
                })
        
        # Sort by time
        upcoming.sort(key=lambda x: x["minutes_until"])
        return upcoming[:2]  # Return next 2 dangerous periods
    
    def test_all_regimes(self):
        """Test all time regimes"""
        test_times = [
            ("09:15", "MARKET_OPEN_CHAOS"),
            ("10:00", "MORNING_SESSION"),
            ("11:00", "REGULAR_SESSION"),
            ("13:30", "POST_LUNCH_SESSION"),
            ("14:45", "EXPIRY_CRUSH"),
            ("15:15", "END_OF_DAY_CHOP"),
            ("16:00", "AFTER_HOURS")
        ]
        
        results = []
        for test_time, expected in test_times:
            regime = self.get_time_regime(test_time)
            results.append({
                "time": test_time,
                "regime": regime["regime"],
                "expected": expected,
                "match": regime["name"] == expected or regime["regime"] == "DANGEROUS",
                "human_readable": regime["human_readable"]
            })
        
        return results


# Test function
if __name__ == "__main__":
    governor = TimeRegimeGovernor()
    
    print("\n🔍 TESTING TIME REGIME GOVERNOR:")
    print("="*50)
    
    # Test current regime
    current = governor.get_current_regime_info()
    print(f"🕐 Current Time: {current['current_time']}")
    print(f"📊 Current Regime: {current['regime']} ({current['regime_name']})")
    print(f"📝 Description: {current['description']}")
    print(f"✅ Allowed Markets: {current['allowed_markets']}")
    print(f"🚫 Blocked Markets: {current['blocked_markets']}")
    
    # Test market permission
    print(f"\n🔒 MARKET PERMISSIONS:")
    for market in ["NIFTY", "BANKNIFTY", "CRUDEOIL"]:
        permission = governor.allow_trade(market)
        icon = "✅" if permission["allowed"] else "❌"
        print(f"   {icon} {market}: {permission['human_readable']}")
    
    # Test upcoming dangerous periods
    print(f"\n⚠️  UPCOMING DANGEROUS PERIODS:")
    for period in current["dangerous_periods"]:
        print(f"   ⏰ {period['name']}: {period['start']}-{period['end']} (in {period['minutes_until']} min)")
    
    print("\n✅ Time Regime Governor initialized successfully!")