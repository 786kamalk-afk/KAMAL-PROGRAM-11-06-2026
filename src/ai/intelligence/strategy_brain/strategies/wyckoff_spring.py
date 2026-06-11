"""
Wyckoff Spring Strategy – For Commodity Futures & Options
"""

import numpy as np
from typing import Dict, Any, List
from ..base_strategy import BaseStrategy


class WyckoffSpringStrategy(BaseStrategy):
    """Detect Wyckoff Spring pattern – institutional shakeout"""
    
    def __init__(self):
        super().__init__(
            name="WYCKOFF_SPRING",
            asset_class="COMMODITY",
            timeframe="15MIN"
        )
        self.range_periods = 48  # 48 bars to identify range
        self.spring_volume_multiplier = 1.5
        self.recovery_volume_multiplier = 0.8
    
    def identify_range(self, data: List[Dict[str, Any]]) -> tuple:
        """
        Identify trading range from recent price action
        Returns (support, resistance, range_width)
        """
        if len(data) < self.range_periods:
            return None, None, None
        
        highs = [d.get("high", 0) for d in data[-self.range_periods:]]
        lows = [d.get("low", 0) for d in data[-self.range_periods:]]
        
        resistance = max(highs)
        support = min(lows)
        range_width = (resistance - support) / support
        
        return support, resistance, range_width
    
    def detect_spring(self, data: List[Dict[str, Any]], support: float) -> tuple:
        """
        Detect if spring pattern occurred
        Returns (is_spring, spring_candle, volume_confirmation)
        """
        if len(data) < 2:
            return False, None, False
        
        latest = data[-1]
        prev = data[-2]
        
        # Spring: price breaks below support then closes back above
        if prev.get("low", 0) < support and latest.get("close", 0) > support:
            # Check volume on spring candle
            spring_volume = prev.get("volume", 0)
            avg_volume = sum(d.get("volume", 0) for d in data[-10:-1]) / 9
            
            volume_confirmed = spring_volume > avg_volume * self.spring_volume_multiplier
            
            return True, prev, volume_confirmed
        
        return False, None, False
    
    def detect_test(self, data: List[Dict[str, Any]], support: float) -> bool:
        """
        Detect test of support after spring
        """
        if len(data) < 3:
            return False
        
        # Test: price approaches support with low volume
        latest = data[-1]
        low = latest.get("low", 0)
        volume = latest.get("volume", 0)
        avg_volume = sum(d.get("volume", 0) for d in data[-10:-1]) / 9
        
        return (low > support * 0.995 and low < support * 1.005 and 
                volume < avg_volume * self.recovery_volume_multiplier)
    
    def calculate_edge(self, data: List[Dict[str, Any]]) -> float:
        """Calculate edge for Wyckoff Spring"""
        if len(data) < self.range_periods + 5:
            return 0.0
        
        support, resistance, range_width = self.identify_range(data)
        if support is None or range_width < 0.02:  # Range too narrow
            return 0.0
        
        is_spring, spring_candle, volume_confirmed = self.detect_spring(data, support)
        if not is_spring or not volume_confirmed:
            return 0.0
        
        is_test = self.detect_test(data, support)
        if not is_test:
            return 0.0
        
        # Calculate edge based on range width and volume confirmation
        edge = 0.6 + range_width * 2  # Wider range = higher edge
        return min(edge, 0.85)
    
    def generate_signals(self, data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Generate trading signals"""
        edge = self.calculate_edge(data)
        
        if edge < 0.5:
            return {"signal": "NO_TRADE", "edge": edge}
        
        support, resistance, _ = self.identify_range(data)
        latest = data[-1]
        spot = latest.get("close", 0)
        
        # Calculate ATR for stop loss
        atr = self.calculate_atr(data)
        
        return {
            "signal": "BULLISH",  # Spring is always bullish
            "edge": edge,
            "entry": spot,
            "stop_loss": support * 0.98,  # 2% below support
            "target": resistance,
            "option_type": "CE",
            "strategy": self.name,
            "confidence": self.get_confidence(),
            "spring_details": {
                "support": support,
                "resistance": resistance,
                "range_width": (resistance - support) / support
            }
        }
    
    def calculate_atr(self, data: List[Dict[str, Any]], period: int = 14) -> float:
        """Calculate Average True Range"""
        if len(data) < period + 1:
            return data[-1].get("spot", 0) * 0.01
        
        tr_values = []
        for i in range(1, period + 1):
            high = data[-i].get("high", 0)
            low = data[-i].get("low", 0)
            prev_close = data[-i-1].get("close", 0) if i < len(data) - 1 else high
            
            tr = max(high - low, abs(high - prev_close), abs(low - prev_close))
            tr_values.append(tr)
        
        return sum(tr_values) / period