"""
VWAP Reversal Strategy – For Index Options
"""

import numpy as np
from typing import Dict, Any
from ..base_strategy import BaseStrategy


class VWAPReversalStrategy(BaseStrategy):
    """Trade VWAP breakouts with retest confirmation"""
    
    def __init__(self):
        super().__init__(
            name="VWAP_REVERSAL",
            asset_class="INDEX",
            timeframe="INTRADAY"
        )
        self.lookback_periods = 20
        self.volume_threshold = 1.2
        self.atr_multiplier = 0.5
    
    def calculate_vwap(self, data: Dict[str, Any]) -> float:
        """Calculate VWAP for given data"""
        # VWAP = Σ(Price * Volume) / Σ(Volume)
        price = data.get("spot", 0)
        volume = data.get("volume", 0)
        
        # For simplicity, using single bar VWAP
        # In real implementation, you'd maintain running VWAP
        return price  # Placeholder
    
    def detect_breakout(self, data: Dict[str, Any], vwap: float) -> tuple:
        """
        Detect if price broke out from VWAP
        Returns (is_breakout, direction)
        """
        price = data.get("spot", 0)
        high = data.get("high", price)
        low = data.get("low", price)
        
        # Breakout above VWAP
        if high > vwap * 1.001:
            return True, "BULLISH"
        # Breakout below VWAP
        elif low < vwap * 0.999:
            return True, "BEARISH"
        else:
            return False, "NEUTRAL"
    
    def detect_retest(self, data: Dict[str, Any], vwap: float, direction: str) -> bool:
        """
        Detect if price is retesting VWAP after breakout
        """
        price = data.get("spot", 0)
        
        if direction == "BULLISH":
            # Price should be above VWAP but close to it
            return price > vwap and (price - vwap) / vwap < 0.002
        else:
            # Price should be below VWAP but close to it
            return price < vwap and (vwap - price) / vwap < 0.002
    
    def calculate_edge(self, data: Dict[str, Any]) -> float:
        """Calculate edge for VWAP reversal"""
        vwap = self.calculate_vwap(data)
        is_breakout, direction = self.detect_breakout(data, vwap)
        
        if not is_breakout:
            return 0.0
        
        # Check volume confirmation
        volume = data.get("volume", 0)
        avg_volume = data.get("avg_volume", volume)
        volume_ratio = volume / avg_volume if avg_volume > 0 else 1
        
        if volume_ratio < self.volume_threshold:
            return 0.0
        
        # Check if retesting
        is_retest = self.detect_retest(data, vwap, direction)
        
        if not is_retest:
            return 0.0
        
        # Calculate edge based on direction and volume
        edge = 0.5 + (volume_ratio - 1) * 0.2
        return min(edge, 0.85)
    
    def generate_signals(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Generate trading signals"""
        vwap = self.calculate_vwap(data)
        edge = self.calculate_edge(data)
        
        if edge < 0.5:
            return {"signal": "NO_TRADE", "edge": edge}
        
        _, direction = self.detect_breakout(data, vwap)
        
        # Calculate stop loss and target using ATR
        atr = data.get("atr", data.get("spot", 0) * 0.01)
        spot = data.get("spot", 0)
        
        if direction == "BULLISH":
            entry = spot
            stop_loss = spot - atr * self.atr_multiplier
            target = spot + atr * 1.5
            option_type = "CE"
        else:
            entry = spot
            stop_loss = spot + atr * self.atr_multiplier
            target = spot - atr * 1.5
            option_type = "PE"
        
        return {
            "signal": direction,
            "edge": edge,
            "entry": entry,
            "stop_loss": stop_loss,
            "target": target,
            "option_type": option_type,
            "strategy": self.name,
            "confidence": self.get_confidence()
        }