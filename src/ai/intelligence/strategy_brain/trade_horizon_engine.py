# strategy_brain/trade_horizon_engine.py

from datetime import datetime, time
from typing import Dict, Any, Tuple, Optional


class TradeHorizonEngine:
    """
    Dual-purpose engine:
    1. Decides HOW LONG to hold (holding period)
    2. Decides WHICH SEGMENT deserves focus based on TIME (active segments)
    """

    def __init__(self):
        # Segment timing rules: (segment, start_time, end_time)
        self.segment_rules = [
            ("INDEX", time(9, 15), time(15, 30)),
            ("EQUITY", time(9, 15), time(15, 30)),
            ("COMMODITY", time(18, 0), time(23, 30)),
            ("GLOBAL_COMMODITY", time(0, 0), time(6, 0)),  # London/NY hours
            ("CURRENCY", time(9, 0), time(17, 0)),
        ]
        
        # Horizon priority mapping
        self.horizon_priority = {
            "SCALPING": ["INTRADAY_MOMENTUM"],
            "INTRADAY": ["NORMAL_INTRADAY", "EXPIRY_THETA"],
            "SWING": ["POSITIONAL", "SWING"],
            "INVESTMENT": ["LONG_TERM"]
        }

    def decide(self, market_context: Dict[str, Any] = None) -> str:
        """
        Decide HOW LONG to hold (original functionality)
        Returns: holding period horizon
        """
        now = datetime.now().time()

        if now < time(10, 0):
            return "INTRADAY_MOMENTUM"

        if time(10, 0) <= now <= time(14, 30):
            return "NORMAL_INTRADAY"

        if now > time(14, 30):
            return "EXPIRY_THETA"

        return "NO_TRADE"
    
    def get_active_segment(self) -> str:
        """
        Decides WHICH SEGMENT deserves focus based on TIME (new functionality)
        Returns: active trading segment
        """
        now = datetime.now().time()

        for segment, start, end in self.segment_rules:
            if start <= now <= end:
                return segment

        return "NO_TRADE"
    
    def get_active_segments(self) -> list:
        """
        Get ALL currently active segments
        Returns: list of active segments
        """
        now = datetime.now().time()
        active_segments = []
        
        for segment, start, end in self.segment_rules:
            if start <= now <= end:
                active_segments.append(segment)
        
        return active_segments if active_segments else ["NO_TRADE"]
    
    def get_segment_schedule(self, segment: str) -> Optional[Tuple[time, time]]:
        """
        Get trading schedule for a specific segment
        Returns: (start_time, end_time) or None if segment not found
        """
        for seg, start, end in self.segment_rules:
            if seg == segment:
                return (start, end)
        return None
    
    def is_segment_active(self, segment: str) -> bool:
        """
        Check if specific segment is currently active
        """
        schedule = self.get_segment_schedule(segment)
        if not schedule:
            return False
        
        start, end = schedule
        now = datetime.now().time()
        return start <= now <= end
    
    def time_to_next_segment(self, segment: str) -> Optional[Tuple[int, int]]:
        """
        Calculate time remaining until segment becomes active
        Returns: (hours, minutes) or None if segment not found
        """
        schedule = self.get_segment_schedule(segment)
        if not schedule:
            return None
        
        start, end = schedule
        now = datetime.now()
        current_time = now.time()
        
        # If segment is currently active
        if start <= current_time <= end:
            return (0, 0)
        
        # Calculate time to start
        if current_time < start:
            # Start is today
            target_datetime = datetime.combine(now.date(), start)
        else:
            # Start is tomorrow
            tomorrow = now.date().replace(day=now.date().day + 1)
            target_datetime = datetime.combine(tomorrow, start)
        
        time_diff = target_datetime - now
        hours = time_diff.seconds // 3600
        minutes = (time_diff.seconds % 3600) // 60
        
        return (hours, minutes)
    
    def get_market_status(self) -> Dict[str, Any]:
        """
        Get comprehensive market status
        """
        now = datetime.now()
        current_time = now.time()
        
        # Get horizon decision
        horizon = self.decide()
        
        # Get active segments
        active_segments = self.get_active_segments()
        
        # Check if any segment is active
        any_segment_active = len(active_segments) > 0 and active_segments[0] != "NO_TRADE"
        
        # Calculate time to next market open
        next_market_time = None
        if not any_segment_active:
            # Find the next segment to open
            for segment, start, _ in self.segment_rules:
                if current_time < start:
                    next_market_time = start
                    break
        
        return {
            "current_time": current_time.strftime("%H:%M:%S"),
            "current_date": now.strftime("%Y-%m-%d"),
            "horizon": horizon,
            "active_segments": active_segments,
            "any_segment_active": any_segment_active,
            "next_market_time": next_market_time.strftime("%H:%M") if next_market_time else None,
            "is_trading_hours": any_segment_active,
            "market_status": "OPEN" if any_segment_active else "CLOSED"
        }
    
    def get_recommended_horizon_for_segment(self, segment: str, market_context: Dict[str, Any] = None) -> str:
        """
        Get recommended trading horizon for specific segment
        """
        if not self.is_segment_active(segment):
            return "NO_TRADE"
        
        # Get base horizon
        base_horizon = self.decide(market_context)
        
        # Segment-specific adjustments
        if segment == "COMMODITY":
            # Commodities often have longer holding periods
            if base_horizon == "INTRADAY_MOMENTUM":
                return "NORMAL_INTRADAY"
            elif base_horizon == "EXPIRY_THETA":
                return "SWING"
        
        elif segment == "CURRENCY":
            # Forex might have different timing
            now = datetime.now().time()
            if time(21, 0) <= now <= time(2, 0):
                return "INTRADAY_MOMENTUM"  # NY-London overlap
        
        return base_horizon
    
    def get_trading_window(self, segment: str) -> Dict[str, Any]:
        """
        Get complete trading window information for a segment
        """
        schedule = self.get_segment_schedule(segment)
        if not schedule:
            return {
                "segment": segment,
                "available": False,
                "reason": "Segment not defined"
            }
        
        start, end = schedule
        now = datetime.now().time()
        is_active = start <= now <= end
        
        time_to_start = self.time_to_next_segment(segment)
        
        return {
            "segment": segment,
            "available": is_active,
            "trading_hours": {
                "start": start.strftime("%H:%M"),
                "end": end.strftime("%H:%M"),
                "duration_hours": (end.hour - start.hour) + (end.minute - start.minute) / 60
            },
            "current_status": "ACTIVE" if is_active else "CLOSED",
            "time_to_start": {
                "hours": time_to_start[0] if time_to_start else None,
                "minutes": time_to_start[1] if time_to_start else None
            } if time_to_start else None,
            "next_session": "TODAY" if now < start else "TOMORROW"
        }
    
    def validate_trade_timing(self, segment: str, horizon: str) -> Dict[str, Any]:
        """
        Validate if trade timing is appropriate
        """
        is_segment_active = self.is_segment_active(segment)
        current_horizon = self.decide()
        
        # Check horizon compatibility
        horizon_compatible = True
        if horizon in ["SWING", "POSITIONAL"] and current_horizon == "EXPIRY_THETA":
            horizon_compatible = False
        
        return {
            "segment_valid": is_segment_active,
            "horizon_valid": horizon_compatible,
            "current_horizon": current_horizon,
            "requested_horizon": horizon,
            "overall_valid": is_segment_active and horizon_compatible,
            "rejection_reason": None if (is_segment_active and horizon_compatible) else 
                               f"Segment {segment} not active" if not is_segment_active else 
                               f"Horizon {horizon} not compatible with {current_horizon}"
        }


# Example usage and testing
if __name__ == "__main__":
    engine = TradeHorizonEngine()
    
    print("=" * 60)
    print("TRADE HORIZON ENGINE TEST")
    print("=" * 60)
    
    # Test 1: Original functionality
    print("\n1. Original functionality (Horizon Decision):")
    horizon = engine.decide()
    print(f"   Current Horizon: {horizon}")
    
    # Test 2: New functionality
    print("\n2. New functionality (Segment Focus):")
    active_segment = engine.get_active_segment()
    print(f"   Active Segment: {active_segment}")
    
    # Test 3: All active segments
    print("\n3. All Active Segments:")
    active_segments = engine.get_active_segments()
    print(f"   Active Segments: {active_segments}")
    
    # Test 4: Market status
    print("\n4. Market Status:")
    status = engine.get_market_status()
    for key, value in status.items():
        print(f"   {key}: {value}")
    
    # Test 5: Segment-specific information
    print("\n5. Segment Details:")
    for segment in ["INDEX", "EQUITY", "COMMODITY", "CURRENCY"]:
        window = engine.get_trading_window(segment)
        print(f"\n   {segment}:")
        for k, v in window.items():
            if k != "segment":
                print(f"     {k}: {v}")
    
    # Test 6: Time calculations
    print("\n6. Time to Next Session:")
    for segment in ["INDEX", "COMMODITY"]:
        time_to_start = engine.time_to_next_segment(segment)
        if time_to_start and time_to_start != (0, 0):
            print(f"   {segment}: {time_to_start[0]}h {time_to_start[1]}m")
    
    print("\n" + "=" * 60)
    print("✅ TradeHorizonEngine with dual functionality ready!")
    print("=" * 60)