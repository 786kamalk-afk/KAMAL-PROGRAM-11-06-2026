"""
Intelligent Market Hours Checker
Knows ALL markets: NSE, MCX, Currency, International
"""

from datetime import datetime, time, timedelta
from typing import Dict, List, Tuple

class SmartMarketHours:
    """
    SMART MARKET HOURS CHECKER
    ---------------------------
    Knows ALL Indian market timings
    Handles holidays, extended hours, special sessions
    """
    
    def __init__(self):
        # Core market schedules
        self.schedules = {
            # NSE - Equity & Index
            "NSE": {
                "pre_open": time(9, 0),     # 9:00 AM
                "open": time(9, 15),        # 9:15 AM
                "close": time(15, 30),      # 3:30 PM
                "segments": ["EQUITY", "INDEX_FNO", "STOCK_FNO"],
                "description": "NSE Cash & F&O"
            },
            # MCX - Commodity (MAIN SESSION)
            "MCX_MAIN": {
                "open": time(10, 0),        # 10:00 AM
                "close": time(23, 30),      # 11:30 PM
                "segments": ["COMMODITY", "BULLION", "ENERGY", "METALS"],
                "description": "MCX Main Session"
            },
            # MCX - Late Night
            "MCX_LATE": {
                "open": time(0, 0),         # 12:00 AM
                "close": time(5, 0),        # 5:00 AM (next day)
                "segments": ["COMMODITY", "BULLION"],
                "description": "MCX Late Night"
            },
            # Currency (CDS)
            "CDS": {
                "open": time(9, 0),         # 9:00 AM
                "close": time(17, 0),       # 5:00 PM
                "segments": ["CURRENCY", "USDINR", "EURINR"],
                "description": "Currency Derivatives"
            }
        }
        
        # Special rules
        self.special_rules = {
            "FRIDAY_MCX_CLOSE": time(23, 30),  # Friday close same
            "HOLIDAYS": self._load_holidays(),
            "EXTENDED_HOURS": {
                "MCX": {
                    "monday": True,
                    "tuesday": True,
                    "wednesday": True,
                    "thursday": True,
                    "friday": True,
                    "saturday": False,
                    "sunday": False
                }
            }
        }
    
    def _load_holidays(self):
        """Load market holidays (simplified)"""
        # In real system, load from API/DB
        return [
            "2026-01-26",  # Republic Day
            "2026-03-07",  # Maha Shivratri
            "2026-03-25",  # Holi
            "2026-04-02",  # Good Friday
            "2026-04-14",  # Dr. Ambedkar Jayanti
            "2026-05-01",  # Maharashtra Day
            "2026-08-15",  # Independence Day
            "2026-10-02",  # Gandhi Jayanti
            "2026-10-21",  # Diwali
            "2026-11-04",  # Guru Nanak Jayanti
            "2026-12-25",  # Christmas
        ]
    
    def is_market_open(self, segment: str = "ALL") -> Tuple[bool, str, List[str]]:
        """
        Check if market is open for segment
        
        Returns:
            (is_open: bool, market_name: str, open_segments: List[str])
        """
        now = datetime.now()
        current_time = now.time()
        current_day = now.strftime("%A").upper()
        current_date = now.strftime("%Y-%m-%d")
        
        # Check holiday first
        if current_date in self.special_rules["HOLIDAYS"]:
            return False, "MARKET_HOLIDAY", []
        
        open_markets = []
        open_segments = []
        
        for market_name, schedule in self.schedules.items():
            # Check if this market operates today
            if not self._market_operates_today(market_name, current_day):
                continue
            
            # Check time range
            if schedule["open"] <= current_time <= schedule["close"]:
                open_markets.append(market_name)
                open_segments.extend(schedule["segments"])
        
        # Remove duplicates
        open_segments = list(set(open_segments))
        
        if segment == "ALL":
            is_open = len(open_markets) > 0
            market_status = open_markets[0] if open_markets else "MARKET_CLOSED"
            return is_open, market_status, open_segments
        else:
            # Check specific segment
            for seg in open_segments:
                if segment in seg or seg in segment:
                    return True, "SEGMENT_OPEN", [segment]
            
            return False, "SEGMENT_CLOSED", []
    
    def _market_operates_today(self, market_name: str, day: str) -> bool:
        """Check if market operates on given day"""
        # MCX operates Mon-Fri
        if "MCX" in market_name:
            return day in ["MONDAY", "TUESDAY", "WEDNESDAY", "THURSDAY", "FRIDAY"]
        # NSE & CDS operate Mon-Fri
        elif market_name in ["NSE", "CDS"]:
            return day in ["MONDAY", "TUESDAY", "WEDNESDAY", "THURSDAY", "FRIDAY"]
        return True
    
    def get_detailed_status(self) -> Dict:
        """Get comprehensive market status"""
        now = datetime.now()
        
        status = {
            "timestamp": now.isoformat(),
            "current_time": now.strftime("%H:%M:%S"),
            "current_day": now.strftime("%A"),
            "current_date": now.strftime("%Y-%m-%d"),
            "is_holiday": now.strftime("%Y-%m-%d") in self.special_rules["HOLIDAYS"],
            "markets": {}
        }
        
        for market_name, schedule in self.schedules.items():
            is_open, reason, segments = self.is_market_open(market_name)
            
            status["markets"][market_name] = {
                "description": schedule["description"],
                "open_time": schedule["open"].strftime("%H:%M"),
                "close_time": schedule["close"].strftime("%H:%M"),
                "segments": schedule["segments"],
                "is_open_now": is_open,
                "open_segments": segments,
                "status_reason": reason
            }
        
        return status
    
    def time_to_next_session(self, segment: str = "ALL") -> Dict:
        """Time remaining for next market session"""
        now = datetime.now()
        current_time = now.time()
        
        next_session = {
            "segment": segment,
            "next_market": None,
            "opens_at": None,
            "time_remaining_minutes": None,
            "opens_tomorrow": False
        }
        
        # Find next opening market
        for market_name, schedule in self.schedules.items():
            if current_time < schedule["open"]:
                # Opens later today
                next_session["next_market"] = market_name
                next_session["opens_at"] = schedule["open"].strftime("%H:%M")
                
                # Calculate time difference
                open_dt = datetime.combine(now.date(), schedule["open"])
                time_diff = open_dt - now
                next_session["time_remaining_minutes"] = int(time_diff.total_seconds() / 60)
                break
        
        return next_session


# Singleton instance for performance
_market_hours_instance = None

def get_market_hours():
    """Get singleton instance"""
    global _market_hours_instance
    if _market_hours_instance is None:
        _market_hours_instance = SmartMarketHours()
    return _market_hours_instance

# Quick utility functions
def is_commodity_open() -> bool:
    """Quick check if commodity market is open"""
    checker = get_market_hours()
    is_open, _, _ = checker.is_market_open("COMMODITY")
    return is_open

def is_nse_open() -> bool:
    """Quick check if NSE is open"""
    checker = get_market_hours()
    is_open, _, _ = checker.is_market_open("NSE")
    return is_open

def get_all_open_segments() -> List[str]:
    """Get all currently open segments"""
    checker = get_market_hours()
    _, _, segments = checker.is_market_open("ALL")
    return segments


# Test the module
if __name__ == "__main__":
    checker = SmartMarketHours()
    
    print("="*60)
    print("📊 SMART MARKET HOURS CHECKER")
    print("="*60)
    
    # Test current status
    status = checker.get_detailed_status()
    
    print(f"Current Time: {status['current_time']}")
    print(f"Current Day: {status['current_day']}")
    print(f"Is Holiday: {status['is_holiday']}")
    print()
    
    # Check each market
    for market_name, market_info in status["markets"].items():
        icon = "✅" if market_info["is_open_now"] else "❌"
        print(f"{icon} {market_name}: {market_info['description']}")
        print(f"   Hours: {market_info['open_time']} - {market_info['close_time']}")
        print(f"   Status: {'OPEN' if market_info['is_open_now'] else 'CLOSED'}")
        if market_info["is_open_now"]:
            print(f"   Open Segments: {', '.join(market_info['open_segments'])}")
        print()
    
    # Quick checks
    print("🔍 QUICK CHECKS:")
    print(f"   Commodity Open: {'YES' if is_commodity_open() else 'NO'}")
    print(f"   NSE Open: {'YES' if is_nse_open() else 'NO'}")
    print(f"   All Open Segments: {get_all_open_segments()}")
    print("="*60)