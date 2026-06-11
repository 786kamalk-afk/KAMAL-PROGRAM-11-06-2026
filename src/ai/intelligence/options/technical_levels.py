from typing import Dict, List, Optional
import numpy as np


class TechnicalLevels:  # 🔥 FIXED: Class name changed to match import
    """
    Deep Technical Intelligence Engine
    Works for Index / Equity / Commodity / Futures
    FIXED: Added safety checks for empty dataframes
    ENHANCED: Guard clauses for all array indexing
    """

    def __init__(self, candles: List[Dict]):
        """
        candles: list of dicts
        Each dict = {
            open, high, low, close, volume
        }
        """
        self.candles = candles
        
        # 🔥 SAFETY CHECK: Handle empty candles
        if not candles or len(candles) == 0:
            self.closes = np.array([])
            self.highs = np.array([])
            self.lows = np.array([])
            self.volumes = np.array([])
            return
        
        try:
            self.closes = np.array([c["close"] for c in candles])
            self.highs = np.array([c["high"] for c in candles])
            self.lows = np.array([c["low"] for c in candles])
            self.volumes = np.array([c["volume"] for c in candles])
        except (KeyError, TypeError) as e:
            # Handle malformed candle data
            self.closes = np.array([])
            self.highs = np.array([])
            self.lows = np.array([])
            self.volumes = np.array([])
            print(f"⚠️ TechnicalLevels: Malformed candle data: {e}")

    # -------------------------------------------------
    # SAFE ARRAY ACCESS HELPERS
    # -------------------------------------------------
    
    def _safe_get_last(self, arr: np.array, default: float = 0.0) -> float:
        """Safely get last element of array"""
        if arr is None or len(arr) == 0:
            return default
        return float(arr[-1])
    
    def _safe_get_range(self, arr: np.array, start: int, end: int, default: float = 0.0) -> np.array:
        """Safely get range of array"""
        if arr is None or len(arr) == 0:
            return np.array([])
        start_idx = max(0, start)
        end_idx = min(len(arr), end)
        if start_idx >= end_idx:
            return np.array([])
        return arr[start_idx:end_idx]
    
    def _safe_mean(self, arr: np.array, default: float = 0.0) -> float:
        """Safely calculate mean"""
        if arr is None or len(arr) == 0:
            return default
        return float(np.mean(arr))
    
    def _safe_max(self, arr: np.array, default: float = 0.0) -> float:
        """Safely calculate max"""
        if arr is None or len(arr) == 0:
            return default
        return float(np.max(arr))
    
    def _safe_min(self, arr: np.array, default: float = 0.0) -> float:
        """Safely calculate min"""
        if arr is None or len(arr) == 0:
            return default
        return float(np.min(arr))

    # -------------------------------------------------
    # CORE LEVELS
    # -------------------------------------------------

    def vwap(self) -> float:
        """Calculate Volume Weighted Average Price"""
        if len(self.closes) == 0 or len(self.volumes) == 0:
            return 0.0
        
        typical_price = (self.highs + self.lows + self.closes) / 3
        vol_sum = np.sum(self.volumes)
        
        if vol_sum == 0:
            return 0.0
            
        return float(np.sum(typical_price * self.volumes) / vol_sum)

    def pivot_levels(self) -> Dict:
        """Calculate pivot points with safety checks"""
        if len(self.closes) == 0:
            return {
                "pivot": 0.0,
                "r1": 0.0,
                "r2": 0.0,
                "s1": 0.0,
                "s2": 0.0
            }
        
        high = self._safe_get_last(self.highs, 0.0)
        low = self._safe_get_last(self.lows, 0.0)
        close = self._safe_get_last(self.closes, 0.0)

        pivot = (high + low + close) / 3
        r1 = 2 * pivot - low
        s1 = 2 * pivot - high
        r2 = pivot + (high - low)
        s2 = pivot - (high - low)

        return {
            "pivot": round(pivot, 2),
            "r1": round(r1, 2),
            "r2": round(r2, 2),
            "s1": round(s1, 2),
            "s2": round(s2, 2)
        }

    # -------------------------------------------------
    # TREND & REGIME
    # -------------------------------------------------

    def trend_strength(self) -> str:
        """
        STRONG_UP / WEAK_UP / CHOP / WEAK_DOWN / STRONG_DOWN
        """
        if len(self.closes) < 20:
            return "CHOP"
        
        short_ma = self._safe_mean(self.closes[-5:])
        long_ma = self._safe_mean(self.closes[-20:])
        
        if len(self.closes) >= 5:
            slope = self.closes[-1] - self.closes[-5]
        else:
            slope = 0

        if short_ma > long_ma and slope > 0:
            return "STRONG_UP"
        if short_ma > long_ma:
            return "WEAK_UP"
        if short_ma < long_ma and slope < 0:
            return "STRONG_DOWN"
        if short_ma < long_ma:
            return "WEAK_DOWN"

        return "CHOP"

    def market_regime(self) -> str:
        """
        TREND / RANGE / CHOP
        """
        if len(self.highs) < 10 or len(self.lows) < 10:
            return "CHOP"
        
        atr = self._safe_mean(self.highs[-10:] - self.lows[-10:])
        range_size = self._safe_max(self.highs[-10:]) - self._safe_min(self.lows[-10:])

        if range_size > atr * 2:
            return "TREND"
        if range_size < atr * 1.2:
            return "CHOP"
        return "RANGE"

    # -------------------------------------------------
    # BREAKOUT LOGIC
    # -------------------------------------------------

    def breakout_signal(self) -> Dict:
        """Detect breakout with volume confirmation"""
        if len(self.closes) < 5 or len(self.volumes) < 10:
            return {"type": "NONE", "valid": False}
        
        last = self._safe_get_last(self.closes, 0.0)
        prev_high = self._safe_max(self.highs[-5:-1]) if len(self.highs) >= 5 else 0.0
        prev_low = self._safe_min(self.lows[-5:-1]) if len(self.lows) >= 5 else 0.0
        
        avg_volume = self._safe_mean(self.volumes[-10:])
        volume_spike = self._safe_get_last(self.volumes, 0.0) > avg_volume * 1.5

        if last > prev_high and volume_spike:
            return {"type": "BREAKOUT_UP", "valid": True}

        if last < prev_low and volume_spike:
            return {"type": "BREAKOUT_DOWN", "valid": True}

        return {"type": "NONE", "valid": False}

    # -------------------------------------------------
    # ENTRY / SL / TARGET
    # -------------------------------------------------

    def trade_levels(self, spot: float = None) -> Dict:
        """
        Calculate entry, SL, target levels
        If data insufficient, return safe fallback levels
        """
        trend = self.trend_strength()
        vwap = self.vwap()
        pivots = self.pivot_levels()
        
        # 🔥 SAFETY FALLBACK: If no data, use spot-based levels
        if len(self.closes) == 0:
            if spot is None or spot == 0:
                spot = 100  # Default fallback
            return {
                "entry": round(spot, 2),
                "sl": round(spot * 0.99, 2),
                "target": round(spot * 1.02, 2),
                "atr": round(spot * 0.01, 2)
            }
        
        last = self._safe_get_last(self.closes, 0.0)
        
        # Calculate ATR for fallback
        if len(self.highs) >= 10 and len(self.lows) >= 10:
            atr = self._safe_mean(self.highs[-10:] - self.lows[-10:])
        else:
            atr = last * 0.01 if last > 0 else 100

        if trend in ("STRONG_UP", "WEAK_UP"):
            entry = max(last, vwap) if last > 0 and vwap > 0 else last
            sl = min(pivots["s1"], vwap) if pivots["s1"] > 0 and vwap > 0 else last * 0.99
            target = pivots["r1"] if pivots["r1"] > 0 else last * 1.02

        elif trend in ("STRONG_DOWN", "WEAK_DOWN"):
            entry = min(last, vwap) if last > 0 and vwap > 0 else last
            sl = max(pivots["r1"], vwap) if pivots["r1"] > 0 and vwap > 0 else last * 1.01
            target = pivots["s1"] if pivots["s1"] > 0 else last * 0.98

        else:
            # CHOP or RANGE mode
            entry = last if last > 0 else spot
            sl = last * 0.99 if last > 0 else spot * 0.99
            target = last * 1.01 if last > 0 else spot * 1.01

        return {
            "entry": round(entry, 2) if entry else 0,
            "sl": round(sl, 2) if sl else 0,
            "target": round(target, 2) if target else 0,
            "atr": round(atr, 2)
        }

    # -------------------------------------------------
    # FUTURES PERMISSION
    # -------------------------------------------------

    def futures_allowed(self) -> bool:
        """Check if futures trading is allowed in current regime"""
        return self.market_regime() == "TREND" and \
               self.trend_strength() in ("STRONG_UP", "STRONG_DOWN")

    # -------------------------------------------------
    # FINAL SNAPSHOT (USED BY AI)
    # -------------------------------------------------

    def snapshot(self, spot: float = None) -> Dict:
        """
        Get complete technical snapshot
        🔥 FIXED: Safe fallbacks for all values
        """
        try:
            # Calculate all values with safety
            trend_val = self.trend_strength()
            regime_val = self.market_regime()
            vwap_val = self.vwap()
            pivot_dict = self.pivot_levels()
            breakout_dict = self.breakout_signal()
            levels_dict = self.trade_levels(spot)
            
            return {
                "trend": trend_val,
                "regime": regime_val,
                "vwap": round(vwap_val, 2),
                "pivot": pivot_dict,
                "breakout": breakout_dict,
                "levels": levels_dict,
                "futures_allowed": self.futures_allowed(),
                "has_data": len(self.closes) > 0
            }
        except Exception as e:
            # Ultimate fallback
            print(f"⚠️ TechnicalLevels snapshot error: {e}")
            safe_spot = spot if spot and spot > 0 else 100
            return {
                "trend": "CHOP",
                "regime": "UNKNOWN",
                "vwap": round(safe_spot, 2),
                "pivot": {
                    "pivot": safe_spot,
                    "r1": round(safe_spot * 1.01, 2),
                    "r2": round(safe_spot * 1.02, 2),
                    "s1": round(safe_spot * 0.99, 2),
                    "s2": round(safe_spot * 0.98, 2)
                },
                "breakout": {"type": "NONE", "valid": False},
                "levels": {
                    "entry": round(safe_spot, 2),
                    "sl": round(safe_spot * 0.99, 2),
                    "target": round(safe_spot * 1.01, 2),
                    "atr": round(safe_spot * 0.01, 2)
                },
                "futures_allowed": False,
                "has_data": False
            }