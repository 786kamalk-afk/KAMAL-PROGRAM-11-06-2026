import torch
import torch.nn as nn
import torch.optim as optim
import math
import random

# -*- coding: utf-8 -*-
"""
DEEPSEEK INTELLIGENT ALGORITHMS - BEST IN CLASS
Complete collection of advanced market algorithms
"""

import numpy as np
import pandas as pd
from datetime import datetime, timedelta
from typing import Dict, List, Tuple, Optional
import json
import warnings
warnings.filterwarnings('ignore')


class DeepSeekTechnicalAnalyzer:
    """
    Advanced Technical Analysis Algorithms
    Best in class implementations
    """
    
    def __init__(self):
        self.version = "DEEPSEEK_TECH_ANALYSIS_v3.0"
        
    # ==================== CORE INDICATORS ====================
    
    def calculate_rsi(self, prices: List[float], period: int = 14) -> float:
        """
        Relative Strength Index - Momentum oscillator
        Returns: 0-100 (Overbought >70, Oversold <30)
        """
        if len(prices) < period:
            return 50.0
        
        deltas = np.diff(prices)
        seed = deltas[:period]
        
        up = seed[seed >= 0].sum() / period
        down = -seed[seed < 0].sum() / period
        
        if down == 0:
            return 100.0
        if up == 0:
            return 0.0
        
        rs = up / down
        rsi = 100 - (100 / (1 + rs))
        
        # Smoothing
        rsi = 0.7 * rsi + 0.3 * 50
        
        return round(max(0, min(100, rsi)), 2)
    
    def calculate_macd(self, prices: List[float], 
                      fast_period: int = 12,
                      slow_period: int = 26,
                      signal_period: int = 9) -> Dict:
        """
        Moving Average Convergence Divergence
        Trend-following momentum indicator
        """
        if len(prices) < slow_period:
            return {"macd": 0, "signal": 0, "histogram": 0, "signal_type": "NEUTRAL"}
        
        prices_series = pd.Series(prices)
        
        # Calculate EMAs
        ema_fast = prices_series.ewm(span=fast_period, adjust=False).mean()
        ema_slow = prices_series.ewm(span=slow_period, adjust=False).mean()
        
        macd_line = ema_fast.iloc[-1] - ema_slow.iloc[-1]
        
        # Signal line (EMA of MACD)
        macd_series = ema_fast - ema_slow
        signal_line = macd_series.ewm(span=signal_period, adjust=False).mean().iloc[-1]
        
        histogram = macd_line - signal_line
        
        # Determine signal
        if macd_line > signal_line and histogram > 0:
            signal_type = "STRONG_BULLISH"
        elif macd_line > signal_line:
            signal_type = "BULLISH"
        elif macd_line < signal_line and histogram < 0:
            signal_type = "STRONG_BEARISH"
        elif macd_line < signal_line:
            signal_type = "BEARISH"
        else:
            signal_type = "NEUTRAL"
        
        return {
            "macd": round(macd_line, 4),
            "signal": round(signal_line, 4),
            "histogram": round(histogram, 4),
            "signal_type": signal_type,
            "crossover": "BULLISH" if macd_line > signal_line else "BEARISH"
        }
    
    def calculate_bollinger_bands(self, prices: List[float], 
                                 period: int = 20, 
                                 std_dev: float = 2) -> Dict:
        """
        Bollinger Bands - Volatility indicator
        """
        if len(prices) < period:
            return {"upper": 0, "middle": 0, "lower": 0, "position": "NEUTRAL"}
        
        recent_prices = prices[-period:]
        sma = np.mean(recent_prices)
        std = np.std(recent_prices)
        
        upper_band = sma + (std * std_dev)
        lower_band = sma - (std * std_dev)
        
        current_price = prices[-1]
        bandwidth = (upper_band - lower_band) / sma if sma != 0 else 0
        
        # Determine position
        if current_price > upper_band:
            position = "ABOVE_UPPER_BAND"
            squeeze = False
        elif current_price < lower_band:
            position = "BELOW_LOWER_BAND"
            squeeze = False
        elif bandwidth < 0.1:  # Squeeze condition
            position = "INSIDE_SQUEEZE"
            squeeze = True
        else:
            position = "INSIDE_BANDS"
            squeeze = False
        
        return {
            "upper": round(upper_band, 2),
            "middle": round(sma, 2),
            "lower": round(lower_band, 2),
            "bandwidth": round(bandwidth, 4),
            "position": position,
            "squeeze": squeeze,
            "percent_b": round((current_price - lower_band) / (upper_band - lower_band), 4) if (upper_band - lower_band) != 0 else 0.5
        }
    
    # ==================== ADVANCED INDICATORS ====================
    
    def calculate_atr(self, highs: List[float], lows: List[float], 
                     closes: List[float], period: int = 14) -> float:
        """
        Average True Range - Volatility measure
        """
        if len(highs) < period or len(lows) < period or len(closes) < period:
            return 0.0
        
        tr_values = []
        for i in range(1, len(highs)):
            hl = highs[i] - lows[i]
            hc = abs(highs[i] - closes[i-1])
            lc = abs(lows[i] - closes[i-1])
            true_range = max(hl, hc, lc)
            tr_values.append(true_range)
        
        # Calculate ATR with smoothing
        atr = np.mean(tr_values[-period:])
        return round(atr, 4)
    
    def calculate_stochastic(self, highs: List[float], lows: List[float], 
                           closes: List[float], k_period: int = 14,
                           d_period: int = 3) -> Dict:
        """
        Stochastic Oscillator - Momentum indicator
        """
        if len(highs) < k_period:
            return {"k": 50, "d": 50, "signal": "NEUTRAL"}
        
        # Calculate %K
        recent_highs = highs[-k_period:]
        recent_lows = lows[-k_period:]
        recent_closes = closes[-k_period:]
        
        highest_high = max(recent_highs)
        lowest_low = min(recent_lows)
        
        if highest_high == lowest_low:
            k = 50
        else:
            k = 100 * ((recent_closes[-1] - lowest_low) / (highest_high - lowest_low))
        
        # Calculate %D (simple moving average of %K)
        k_values = []
        for i in range(len(closes) - k_period + 1):
            hh = max(highs[i:i+k_period])
            ll = min(lows[i:i+k_period])
            if hh != ll:
                k_val = 100 * ((closes[i+k_period-1] - ll) / (hh - ll))
                k_values.append(k_val)
        
        d = np.mean(k_values[-d_period:]) if len(k_values) >= d_period else k
        
        # Determine signal
        if k > 80 and d > 80:
            signal = "OVERBOUGHT"
        elif k < 20 and d < 20:
            signal = "OVERSOLD"
        elif k > d:
            signal = "BULLISH_CROSS"
        elif k < d:
            signal = "BEARISH_CROSS"
        else:
            signal = "NEUTRAL"
        
        return {
            "k": round(k, 2),
            "d": round(d, 2),
            "signal": signal,
            "divergence": self._check_stochastic_divergence(closes, k_values)
        }
    
    def calculate_ichimoku(self, highs: List[float], lows: List[float], 
                          closes: List[float]) -> Dict:
        """
        Ichimoku Cloud - Comprehensive indicator
        """
        if len(highs) < 52:
            return {"cloud": "NEUTRAL", "tenkan": 0, "kijun": 0}
        
        # Tenkan-sen (Conversion Line)
        tenkan_high = max(highs[-9:])
        tenkan_low = min(lows[-9:])
        tenkan = (tenkan_high + tenkan_low) / 2
        
        # Kijun-sen (Base Line)
        kijun_high = max(highs[-26:])
        kijun_low = min(lows[-26:])
        kijun = (kijun_high + kijun_low) / 2
        
        # Senkou Span A (Leading Span A)
        senkou_a = (tenkan + kijun) / 2
        
        # Senkou Span B (Leading Span B)
        senkou_b_high = max(highs[-52:])
        senkou_b_low = min(lows[-52:])
        senkou_b = (senkou_b_high + senkou_b_low) / 2
        
        # Chikou Span (Lagging Span)
        chikou = closes[-26] if len(closes) >= 26 else closes[-1]
        
        # Determine cloud status
        current_price = closes[-1]
        
        if current_price > max(senkou_a, senkou_b):
            cloud_status = "ABOVE_CLOUD"
        elif current_price < min(senkou_a, senkou_b):
            cloud_status = "BELOW_CLOUD"
        else:
            cloud_status = "INSIDE_CLOUD"
        
        # Cloud color
        cloud_color = "GREEN" if senkou_a > senkou_b else "RED"
        
        # TK Cross
        tk_cross = "BULLISH" if tenkan > kijun else "BEARISH"
        
        return {
            "tenkan": round(tenkan, 2),
            "kijun": round(kijun, 2),
            "senkou_a": round(senkou_a, 2),
            "senkou_b": round(senkou_b, 2),
            "chikou": round(chikou, 2),
            "cloud_status": cloud_status,
            "cloud_color": cloud_color,
            "tk_cross": tk_cross,
            "cloud_thickness": round(abs(senkou_a - senkou_b), 2),
            "future_resistance": round(max(senkou_a, senkou_b), 2),
            "future_support": round(min(senkou_a, senkou_b), 2)
        }
    
    # ==================== PATTERN DETECTION ====================
    
    def detect_candlestick_patterns(self, opens: List[float], 
                                   highs: List[float],
                                   lows: List[float], 
                                   closes: List[float]) -> Dict:
        """
        Detect multiple candlestick patterns with confidence
        """
        patterns = []
        confidence_scores = []
        
        if len(closes) < 3:
            return {"patterns": [], "primary_pattern": "NONE", "confidence": 0}
        
        # Bullish Patterns
        if self._is_bullish_engulfing(opens, highs, lows, closes):
            patterns.append("BULLISH_ENGULFING")
            confidence_scores.append(0.85)
        
        if self._is_hammer(opens, highs, lows, closes):
            patterns.append("HAMMER")
            confidence_scores.append(0.80)
        
        if self._is_morning_star(opens, highs, lows, closes):
            patterns.append("MORNING_STAR")
            confidence_scores.append(0.90)
        
        if self._is_piercing_line(opens, highs, lows, closes):
            patterns.append("PIERCING_LINE")
            confidence_scores.append(0.75)
        
        # Bearish Patterns
        if self._is_bearish_engulfing(opens, highs, lows, closes):
            patterns.append("BEARISH_ENGULFING")
            confidence_scores.append(0.85)
        
        if self._is_shooting_star(opens, highs, lows, closes):
            patterns.append("SHOOTING_STAR")
            confidence_scores.append(0.80)
        
        if self._is_evening_star(opens, highs, lows, closes):
            patterns.append("EVENING_STAR")
            confidence_scores.append(0.90)
        
        if self._is_dark_cloud_cover(opens, highs, lows, closes):
            patterns.append("DARK_CLOUD_COVER")
            confidence_scores.append(0.75)
        
        # Determine primary pattern
        primary_pattern = "NONE"
        overall_confidence = 0
        
        if patterns:
            max_idx = confidence_scores.index(max(confidence_scores))
            primary_pattern = patterns[max_idx]
            overall_confidence = confidence_scores[max_idx]
        
        return {
            "patterns": patterns,
            "primary_pattern": primary_pattern,
            "confidence": round(overall_confidence, 3),
            "pattern_count": len(patterns),
            "bullish_patterns": len([p for p in patterns if "BULLISH" in p or p in ["HAMMER", "MORNING_STAR"]]),
            "bearish_patterns": len([p for p in patterns if "BEARISH" in p or p in ["SHOOTING_STAR", "EVENING_STAR"]])
        }
    
    # ==================== PRIVATE HELPER METHODS ====================
    
    def _is_bullish_engulfing(self, opens, highs, lows, closes):
        """Check for Bullish Engulfing pattern"""
        if len(closes) < 2:
            return False
        
        prev_open, prev_close = opens[-2], closes[-2]
        curr_open, curr_close = opens[-1], closes[-1]
        
        return (prev_close < prev_open and  # Previous bearish
                curr_close > curr_open and  # Current bullish
                curr_open < prev_close and
                curr_close > prev_open)
    
    def _is_bearish_engulfing(self, opens, highs, lows, closes):
        """Check for Bearish Engulfing pattern"""
        if len(closes) < 2:
            return False
        
        prev_open, prev_close = opens[-2], closes[-2]
        curr_open, curr_close = opens[-1], closes[-1]
        
        return (prev_close > prev_open and  # Previous bullish
                curr_close < curr_open and  # Current bearish
                curr_open > prev_close and
                curr_close < prev_open)
    
    def _is_hammer(self, opens, highs, lows, closes):
        """Check for Hammer pattern"""
        if len(closes) < 1:
            return False
        
        open_price, close_price = opens[-1], closes[-1]
        high_price, low_price = highs[-1], lows[-1]
        
        body_size = abs(close_price - open_price)
        lower_shadow = min(open_price, close_price) - low_price
        upper_shadow = high_price - max(open_price, close_price)
        
        return (lower_shadow > 2 * body_size and  # Long lower shadow
                upper_shadow < body_size * 0.3 and  # Small or no upper shadow
                close_price > open_price)  # Bullish close
    
    def _is_shooting_star(self, opens, highs, lows, closes):
        """Check for Shooting Star pattern"""
        if len(closes) < 1:
            return False
        
        open_price, close_price = opens[-1], closes[-1]
        high_price, low_price = highs[-1], lows[-1]
        
        body_size = abs(close_price - open_price)
        upper_shadow = high_price - max(open_price, close_price)
        lower_shadow = min(open_price, close_price) - low_price
        
        return (upper_shadow > 2 * body_size and  # Long upper shadow
                lower_shadow < body_size * 0.3 and  # Small or no lower shadow
                close_price < open_price)  # Bearish close
    
    def _is_morning_star(self, opens, highs, lows, closes):
        """Check for Morning Star pattern"""
        if len(closes) < 3:
            return False
        
        # Day 1: Long bearish candle
        day1_bearish = closes[-3] < opens[-3]
        day1_body = abs(closes[-3] - opens[-3])
        
        # Day 2: Small body (doji or spinning top)
        day2_body = abs(closes[-2] - opens[-2])
        day2_small = day2_body < day1_body * 0.3
        
        # Day 3: Long bullish candle that closes into day1 body
        day3_bullish = closes[-1] > opens[-1]
        day3_closes_into_day1 = closes[-1] > (opens[-3] + closes[-3]) / 2
        
        return day1_bearish and day2_small and day3_bullish and day3_closes_into_day1
    
    def _is_evening_star(self, opens, highs, lows, closes):
        """Check for Evening Star pattern"""
        if len(closes) < 3:
            return False
        
        # Day 1: Long bullish candle
        day1_bullish = closes[-3] > opens[-3]
        day1_body = abs(closes[-3] - opens[-3])
        
        # Day 2: Small body (doji or spinning top)
        day2_body = abs(closes[-2] - opens[-2])
        day2_small = day2_body < day1_body * 0.3
        
        # Day 3: Long bearish candle that closes into day1 body
        day3_bearish = closes[-1] < opens[-1]
        day3_closes_into_day1 = closes[-1] < (opens[-3] + closes[-3]) / 2
        
        return day1_bullish and day2_small and day3_bearish and day3_closes_into_day1
    
    def _is_piercing_line(self, opens, highs, lows, closes):
        """Check for Piercing Line pattern"""
        if len(closes) < 2:
            return False
        
        day1_open, day1_close = opens[-2], closes[-2]
        day2_open, day2_close = opens[-1], closes[-1]
        
        day1_bearish = day1_close < day1_open
        day2_bullish = day2_close > day2_open
        
        day2_closes_above_midpoint = day2_close > (day1_open + day1_close) / 2
        day2_opens_below_low = day2_open < day1_close
        
        return day1_bearish and day2_bullish and day2_closes_above_midpoint and day2_opens_below_low
    
    def _is_dark_cloud_cover(self, opens, highs, lows, closes):
        """Check for Dark Cloud Cover pattern"""
        if len(closes) < 2:
            return False
        
        day1_open, day1_close = opens[-2], closes[-2]
        day2_open, day2_close = opens[-1], closes[-1]
        
        day1_bullish = day1_close > day1_open
        day2_bearish = day2_close < day2_open
        
        day2_opens_above_high = day2_open > day1_close
        day2_closes_below_midpoint = day2_close < (day1_open + day1_close) / 2
        
        return day1_bullish and day2_bearish and day2_opens_above_high and day2_closes_below_midpoint
    
    def _check_stochastic_divergence(self, closes, k_values):
        """Check for Stochastic divergence"""
        if len(closes) < 10 or len(k_values) < 10:
            return "NO_DIVERGENCE"
        
        # Check for bearish divergence (price higher highs, stochastic lower highs)
        if (max(closes[-5:]) == closes[-1] and  # Price making higher high
            max(k_values[-5:]) != k_values[-1]):  # Stochastic not confirming
            return "BEARISH_DIVERGENCE"
        
        # Check for bullish divergence (price lower lows, stochastic higher lows)
        if (min(closes[-5:]) == closes[-1] and  # Price making lower low
            min(k_values[-5:]) != k_values[-1]):  # Stochastic not confirming
            return "BULLISH_DIVERGENCE"
        
        return "NO_DIVERGENCE"
    
    # ==================== TREND ANALYSIS ====================
    
    def analyze_trend(self, prices: List[float], 
                     short_period: int = 20,
                     medium_period: int = 50,
                     long_period: int = 200) -> Dict:
        """
        Comprehensive trend analysis with multiple timeframes
        """
        if len(prices) < long_period:
            return {"trend": "NEUTRAL", "strength": 0, "multi_timeframe": "NEUTRAL"}
        
        # Calculate moving averages
        prices_series = pd.Series(prices)
        
        sma_short = prices_series.rolling(window=short_period).mean().iloc[-1]
        sma_medium = prices_series.rolling(window=medium_period).mean().iloc[-1]
        sma_long = prices_series.rolling(window=long_period).mean().iloc[-1]
        
        current_price = prices[-1]
        
        # Determine trend alignment
        bullish_alignment = current_price > sma_short > sma_medium > sma_long
        bearish_alignment = current_price < sma_short < sma_medium < sma_long
        
        # Calculate trend strength using ADX-like logic
        trend_strength = self._calculate_trend_strength(prices, period=14)
        
        # Multi-timeframe analysis
        if bullish_alignment:
            trend = "STRONG_UPTREND"
            multi_tf = "BULLISH_ALIGNMENT"
        elif bearish_alignment:
            trend = "STRONG_DOWNTREND"
            multi_tf = "BEARISH_ALIGNMENT"
        elif current_price > sma_short > sma_medium:
            trend = "UPTREND"
            multi_tf = "SHORT_MEDIUM_BULLISH"
        elif current_price < sma_short < sma_medium:
            trend = "DOWNTREND"
            multi_tf = "SHORT_MEDIUM_BEARISH"
        else:
            trend = "SIDEWAYS"
            multi_tf = "MIXED_SIGNALS"
        
        # Distance from moving averages
        dist_short = ((current_price - sma_short) / sma_short * 100) if sma_short != 0 else 0
        dist_medium = ((current_price - sma_medium) / sma_medium * 100) if sma_medium != 0 else 0
        dist_long = ((current_price - sma_long) / sma_long * 100) if sma_long != 0 else 0
        
        return {
            "trend": trend,
            "strength": round(trend_strength, 3),
            "multi_timeframe": multi_tf,
            "sma_short": round(sma_short, 2),
            "sma_medium": round(sma_medium, 2),
            "sma_long": round(sma_long, 2),
            "distance_short": round(dist_short, 2),
            "distance_medium": round(dist_medium, 2),
            "distance_long": round(dist_long, 2),
            "price_vs_sma": "ABOVE_ALL" if current_price > sma_short > sma_medium > sma_long else 
                          "BELOW_ALL" if current_price < sma_short < sma_medium < sma_long else "MIXED"
        }
    
    def _calculate_trend_strength(self, prices, period=14):
        """Calculate trend strength similar to ADX"""
        if len(prices) < period * 2:
            return 0.5
        
        # Calculate Directional Movement
        up_moves = []
        down_moves = []
        
        for i in range(1, len(prices)):
            up_move = prices[i] - prices[i-1] if prices[i] > prices[i-1] else 0
            down_move = prices[i-1] - prices[i] if prices[i] < prices[i-1] else 0
            
            up_moves.append(up_move)
            down_moves.append(down_move)
        
        # Smooth the moves
        up_smooth = pd.Series(up_moves).rolling(window=period).mean().iloc[-1]
        down_smooth = pd.Series(down_moves).rolling(window=period).mean().iloc[-1]
        
        if up_smooth + down_smooth == 0:
            return 0.5
        
        dx = abs(up_smooth - down_smooth) / (up_smooth + down_smooth)
        strength = dx * 100  # Convert to 0-100 scale
        
        return min(100, max(0, strength)) / 100  # Normalize to 0-1
    
    # ==================== VOLUME ANALYSIS ====================
    
    def analyze_volume(self, prices: List[float], 
                      volumes: List[float],
                      volume_period: int = 20) -> Dict:
        """
        Advanced volume analysis with price confirmation
        """
        if len(prices) < 2 or len(volumes) < 2:
            return {"volume_trend": "NEUTRAL", "confirmation": "NEUTRAL", "score": 0.5}
        
        # Volume trends
        current_volume = volumes[-1]
        avg_volume = np.mean(volumes[-volume_period:]) if len(volumes) >= volume_period else current_volume
        
        volume_ratio = current_volume / avg_volume if avg_volume != 0 else 1
        
        if volume_ratio > 1.5:
            volume_trend = "VERY_HIGH"
            volume_score = 0.9
        elif volume_ratio > 1.2:
            volume_trend = "HIGH"
            volume_score = 0.7
        elif volume_ratio > 0.8:
            volume_trend = "NORMAL"
            volume_score = 0.5
        elif volume_ratio > 0.5:
            volume_trend = "LOW"
            volume_score = 0.3
        else:
            volume_trend = "VERY_LOW"
            volume_score = 0.1
        
        # Price-Volume correlation
        price_change = ((prices[-1] - prices[-2]) / prices[-2] * 100) if prices[-2] != 0 else 0
        volume_change = ((volumes[-1] - volumes[-2]) / volumes[-2] * 100) if volumes[-2] != 0 else 0
        
        # Volume confirmation
        if (price_change > 0 and volume_change > 0) or (price_change < 0 and volume_change < 0):
            confirmation = "STRONG_CONFIRMATION"
            confirmation_score = 0.8
        elif (price_change > 0 and volume_change < 0) or (price_change < 0 and volume_change > 0):
            confirmation = "DIVERGENCE"
            confirmation_score = 0.3
        else:
            confirmation = "NEUTRAL"
            confirmation_score = 0.5
        
        # Volume climax detection
        volume_climax = self._detect_volume_climax(volumes, prices)
        
        # Overall score
        overall_score = (volume_score * 0.4 + confirmation_score * 0.6)
        
        return {
            "volume_trend": volume_trend,
            "volume_ratio": round(volume_ratio, 2),
            "confirmation": confirmation,
            "price_change": round(price_change, 2),
            "volume_change": round(volume_change, 2),
            "volume_climax": volume_climax,
            "score": round(overall_score, 3),
            "volume_sma": round(avg_volume, 2),
            "current_volume": current_volume
        }
    
    def _detect_volume_climax(self, volumes, prices):
        """Detect volume climax (potential reversal points)"""
        if len(volumes) < 10:
            return "NO_CLIMAX"
        
        recent_volumes = volumes[-10:]
        avg_volume = np.mean(recent_volumes)
        std_volume = np.std(recent_volumes)
        
        current_volume = volumes[-1]
        
        if current_volume > avg_volume + (2 * std_volume):
            # Check if price is at extreme
            recent_prices = prices[-10:]
            current_price = prices[-1]
            
            if current_price == max(recent_prices):
                return "DISTRIBUTION_CLIMAX"  # High volume at high price
            elif current_price == min(recent_prices):
                return "ACCUMULATION_CLIMAX"  # High volume at low price
            else:
                return "HIGH_VOLUME"
        
        return "NO_CLIMAX"
    
    # ==================== SUPPORT & RESISTANCE ====================
    
    def calculate_support_resistance(self, prices: List[float], 
                                   lookback: int = 100,
                                   sensitivity: float = 0.02) -> Dict:
        """
        Calculate dynamic support and resistance levels
        """
        if len(prices) < lookback:
            return {"supports": [], "resistances": [], "primary_support": 0, "primary_resistance": 0}
        
        recent_prices = prices[-lookback:]
        
        # Find local minima (supports) and maxima (resistances)
        supports = []
        resistances = []
        
        for i in range(1, len(recent_prices) - 1):
            # Local minimum (support)
            if recent_prices[i] < recent_prices[i-1] and recent_prices[i] < recent_prices[i+1]:
                supports.append(recent_prices[i])
            
            # Local maximum (resistance)
            if recent_prices[i] > recent_prices[i-1] and recent_prices[i] > recent_prices[i+1]:
                resistances.append(recent_prices[i])
        
        # Cluster similar levels
        clustered_supports = self._cluster_levels(supports, sensitivity)
        clustered_resistances = self._cluster_levels(resistances, sensitivity)
        
        # Find strongest levels (most touches)
        primary_support = max(clustered_supports, key=lambda x: x['count'])['price'] if clustered_supports else 0
        primary_resistance = max(clustered_resistances, key=lambda x: x['count'])['price'] if clustered_resistances else 0
        
        current_price = prices[-1]
        
        # Determine nearest levels
        nearest_support = self._find_nearest_level(current_price, [s['price'] for s in clustered_supports])
        nearest_resistance = self._find_nearest_level(current_price, [r['price'] for r in clustered_resistances])
        
        # Calculate distance to levels
        support_distance = ((current_price - nearest_support) / current_price * 100) if nearest_support != 0 else 0
        resistance_distance = ((nearest_resistance - current_price) / current_price * 100) if nearest_resistance != 0 else 0
        
        return {
            "supports": clustered_supports,
            "resistances": clustered_resistances,
            "primary_support": round(primary_support, 2),
            "primary_resistance": round(primary_resistance, 2),
            "nearest_support": round(nearest_support, 2),
            "nearest_resistance": round(nearest_resistance, 2),
            "support_distance": round(support_distance, 2),
            "resistance_distance": round(resistance_distance, 2),
            "in_range": "SUPPORT_ZONE" if support_distance < 2 else 
                       "RESISTANCE_ZONE" if resistance_distance < 2 else "MID_RANGE"
        }
    
    def _cluster_levels(self, levels, sensitivity):
        """Cluster similar price levels together"""
        if not levels:
            return []
        
        levels.sort()
        clusters = []
        current_cluster = [levels[0]]
        
        for price in levels[1:]:
            if abs(price - current_cluster[-1]) / current_cluster[-1] <= sensitivity:
                current_cluster.append(price)
            else:
                cluster_price = np.mean(current_cluster)
                clusters.append({
                    'price': round(cluster_price, 2),
                    'count': len(current_cluster),
                    'min': round(min(current_cluster), 2),
                    'max': round(max(current_cluster), 2)
                })
                current_cluster = [price]
        
        # Add last cluster
        if current_cluster:
            cluster_price = np.mean(current_cluster)
            clusters.append({
                'price': round(cluster_price, 2),
                'count': len(current_cluster),
                'min': round(min(current_cluster), 2),
                'max': round(max(current_cluster), 2)
            })
        
        return clusters
    
    def _find_nearest_level(self, price, levels):
        """Find nearest support/resistance level to current price"""
        if not levels:
            return 0
        
        # Filter levels that are relevant (support below, resistance above)
        supports_below = [l for l in levels if l < price]
        resistances_above = [l for l in levels if l > price]
        
        nearest_support = max(supports_below) if supports_below else min(levels)
        nearest_resistance = min(resistances_above) if resistances_above else max(levels)
        
        # Return the closer one
        dist_to_support = price - nearest_support
        dist_to_resistance = nearest_resistance - price
        
        return nearest_support if dist_to_support < dist_to_resistance else nearest_resistance
    
    # ==================== MARKET REGIME ====================
    
    def detect_market_regime(self, prices: List[float], 
                            lookback: int = 50) -> Dict:
        """
        Detect current market regime with probability scores
        """
        if len(prices) < lookback:
            return {"regime": "NEUTRAL", "confidence": 0.5, "volatility": 0}
        
        recent_prices = prices[-lookback:]
        returns = np.diff(recent_prices) / recent_prices[:-1]
        
        # Calculate statistics
        volatility = np.std(returns) * np.sqrt(252) * 100  # Annualized volatility %
        mean_return = np.mean(returns) * 252 * 100  # Annualized return %
        
        # Skewness and Kurtosis
        skewness = pd.Series(returns).skew()
        kurtosis = pd.Series(returns).kurtosis()
        
        # Trend detection
        x = np.arange(len(recent_prices))
        y = np.array(recent_prices)
        A = np.vstack([x, np.ones(len(x))]).T
        m, c = np.linalg.lstsq(A, y, rcond=None)[0]
        
        y_pred = m * x + c
        ss_res = np.sum((y - y_pred) ** 2)
        ss_tot = np.sum((y - np.mean(y)) ** 2)
        r_squared = 1 - (ss_res / ss_tot) if ss_tot != 0 else 0
        
        # Determine regime with probabilities
        regimes = []
        
        # High Volatility Regime
        if volatility > 25:
            regimes.append(("HIGH_VOLATILITY", 0.9))
        elif volatility > 15:
            regimes.append(("MODERATE_VOLATILITY", 0.7))
        else:
            regimes.append(("LOW_VOLATILITY", 0.8))
        
        # Trending vs Ranging
        if abs(m) > 0.5 and r_squared > 0.5:
            regimes.append(("STRONG_TREND", 0.85))
        elif abs(m) > 0.2 and r_squared > 0.3:
            regimes.append(("MILD_TREND", 0.65))
        else:
            regimes.append(("RANGING", 0.75))
        
        # Mean Reverting vs Momentum
        if abs(mean_return) < 5 and volatility > 15:
            regimes.append(("MEAN_REVERTING", 0.7))
        elif abs(mean_return) > 10:
            regimes.append(("MOMENTUM", 0.8))
        
        # Distribution characteristics
        if kurtosis > 3:
            regimes.append(("FAT_TAILS", 0.6))
        if abs(skewness) > 0.5:
            regimes.append(("SKEWED", 0.6))
        
        # Combine to final regime
        primary_regime = "NEUTRAL"
        confidence = 0.5
        
        if volatility > 20 and r_squared > 0.4:
            primary_regime = "TRENDING_VOLATILE"
            confidence = 0.8
        elif volatility > 20:
            primary_regime = "HIGH_VOLATILITY_RANGE"
            confidence = 0.7
        elif r_squared > 0.5:
            primary_regime = "STRONG_TREND"
            confidence = 0.85
        elif r_squared > 0.3:
            primary_regime = "MILD_TREND"
            confidence = 0.65
        elif volatility < 15:
            primary_regime = "LOW_VOLATILITY_RANGE"
            confidence = 0.75
        else:
            primary_regime = "NEUTRAL"
            confidence = 0.5
        
        return {
            "regime": primary_regime,
            "confidence": round(confidence, 3),
            "volatility_percent": round(volatility, 2),
            "expected_return_percent": round(mean_return, 2),
            "trend_strength": round(r_squared, 3),
            "slope": round(m, 4),
            "skewness": round(skewness, 3),
            "kurtosis": round(kurtosis, 3),
            "all_regimes": regimes,
            "risk_level": "HIGH" if volatility > 25 else "MEDIUM" if volatility > 15 else "LOW"
        }
    
    # ==================== COMPREHENSIVE ANALYSIS ====================
    
    def comprehensive_analysis(self, opens: List[float], 
                              highs: List[float],
                              lows: List[float], 
                              closes: List[float],
                              volumes: Optional[List[float]] = None) -> Dict:
        """
        Complete market analysis with all indicators
        Returns unified trading signals
        """
        if len(closes) < 50:
            return {"error": "Insufficient data", "recommendation": "HOLD"}
        
        # Calculate all indicators
        rsi = self.calculate_rsi(closes)
        macd = self.calculate_macd(closes)
        bb = self.calculate_bollinger_bands(closes)
        stochastic = self.calculate_stochastic(highs, lows, closes)
        ichimoku = self.calculate_ichimoku(highs, lows, closes)
        patterns = self.detect_candlestick_patterns(opens, highs, lows, closes)
        trend = self.analyze_trend(closes)
        regime = self.detect_market_regime(closes)
        
        # Volume analysis if available
        volume_analysis = {}
        if volumes and len(volumes) > 0:
            volume_analysis = self.analyze_volume(closes, volumes)
        
        # Support & Resistance
        sr = self.calculate_support_resistance(closes)
        
        # Generate unified signal
        signal = self._generate_unified_signal(
            rsi, macd, bb, stochastic, ichimoku, patterns, trend, regime, volume_analysis
        )
        
        # Risk assessment
        risk = self._assess_risk(regime, volatility=bb.get('bandwidth', 0))
        
        # Position sizing suggestion
        position_size = self._suggest_position_size(signal, risk)
        
        return {
            "timestamp": datetime.now().isoformat(),
            "price": round(closes[-1], 2),
            "signal": signal,
            "risk": risk,
            "position_size": position_size,
            
            # Technical Indicators
            "rsi": rsi,
            "macd": macd,
            "bollinger_bands": bb,
            "stochastic": stochastic,
            "ichimoku": ichimoku,
            
            # Patterns & Trends
            "patterns": patterns,
            "trend": trend,
            "regime": regime,
            
            # Volume & Levels
            "volume": volume_analysis,
            "support_resistance": sr,
            
            # Summary
            "summary": self._generate_summary(signal, risk, position_size),
            "confidence": self._calculate_confidence(rsi, macd, patterns, trend),
            "version": self.version
        }
    
    def _generate_unified_signal(self, rsi, macd, bb, stochastic, ichimoku, patterns, trend, regime, volume):
        """Generate unified trading signal from all indicators"""
        
        signals = []
        weights = []
        
        # RSI Signal
        if rsi < 30:
            signals.append("BUY")
            weights.append(0.15)
        elif rsi > 70:
            signals.append("SELL")
            weights.append(0.15)
        
        # MACD Signal
        if macd['signal_type'] == "STRONG_BULLISH":
            signals.append("BUY")
            weights.append(0.20)
        elif macd['signal_type'] == "STRONG_BEARISH":
            signals.append("SELL")
            weights.append(0.20)
        elif "BULLISH" in macd['signal_type']:
            signals.append("BUY")
            weights.append(0.10)
        elif "BEARISH" in macd['signal_type']:
            signals.append("SELL")
            weights.append(0.10)
        
        # Bollinger Bands
        if bb['position'] == "BELOW_LOWER_BAND":
            signals.append("BUY")
            weights.append(0.15)
        elif bb['position'] == "ABOVE_UPPER_BAND":
            signals.append("SELL")
            weights.append(0.15)
        
        # Stochastic
        if stochastic['signal'] == "OVERSOLD":
            signals.append("BUY")
            weights.append(0.10)
        elif stochastic['signal'] == "OVERBOUGHT":
            signals.append("SELL")
            weights.append(0.10)
        
        # Ichimoku
        if ichimoku['cloud_status'] == "ABOVE_CLOUD" and ichimoku['tk_cross'] == "BULLISH":
            signals.append("BUY")
            weights.append(0.15)
        elif ichimoku['cloud_status'] == "BELOW_CLOUD" and ichimoku['tk_cross'] == "BEARISH":
            signals.append("SELL")
            weights.append(0.15)
        
        # Patterns
        if patterns['primary_pattern'] in ["BULLISH_ENGULFING", "HAMMER", "MORNING_STAR"]:
            signals.append("BUY")
            weights.append(0.20 * patterns['confidence'])
        elif patterns['primary_pattern'] in ["BEARISH_ENGULFING", "SHOOTING_STAR", "EVENING_STAR"]:
            signals.append("SELL")
            weights.append(0.20 * patterns['confidence'])
        
        # Trend
        if trend['trend'] in ["STRONG_UPTREND", "UPTREND"]:
            signals.append("BUY")
            weights.append(0.10)
        elif trend['trend'] in ["STRONG_DOWNTREND", "DOWNTREND"]:
            signals.append("SELL")
            weights.append(0.10)
        
        # Regime adjustment
        if regime['regime'] == "HIGH_VOLATILITY":
            # Reduce weight in high volatility
            weights = [w * 0.7 for w in weights]
        
        # Count signals
        buy_count = signals.count("BUY")
        sell_count = signals.count("SELL")
        
        if not signals:
            return "HOLD"
        
        # Calculate weighted score
        buy_score = sum(w for s, w in zip(signals, weights) if s == "BUY")
        sell_score = sum(w for s, w in zip(signals, weights) if s == "SELL")
        
        # Determine final signal
        if buy_score > sell_score and buy_score > 0.4:
            if buy_score > 0.7:
                return "STRONG_BUY"
            else:
                return "BUY"
        elif sell_score > buy_score and sell_score > 0.4:
            if sell_score > 0.7:
                return "STRONG_SELL"
            else:
                return "SELL"
        else:
            return "HOLD"
    
    def _assess_risk(self, regime, volatility):
        """Assess market risk level"""
        if regime['volatility_percent'] > 25:
            risk_level = "HIGH"
            position_size = "SMALL"
            stop_loss = "WIDE (3-5%)"
        elif regime['volatility_percent'] > 15:
            risk_level = "MEDIUM"
            position_size = "MEDIUM"
            stop_loss = "NORMAL (2-3%)"
        else:
            risk_level = "LOW"
            position_size = "LARGE"
            stop_loss = "TIGHT (1-2%)"
        
        return {
            "risk_level": risk_level,
            "volatility_percent": regime['volatility_percent'],
            "recommended_position_size": position_size,
            "stop_loss_suggestion": stop_loss,
            "max_capital_allocation": "2%" if risk_level == "HIGH" else "5%" if risk_level == "MEDIUM" else "10%"
        }
    
    def _suggest_position_size(self, signal, risk):
        """Suggest position size based on signal and risk"""
        base_sizes = {
            "STRONG_BUY": {"percentage": 10, "leverage": 1.5},
            "BUY": {"percentage": 7, "leverage": 1.2},
            "HOLD": {"percentage": 0, "leverage": 1.0},
            "SELL": {"percentage": 5, "leverage": 1.0},
            "STRONG_SELL": {"percentage": 8, "leverage": 1.0}
        }
        
        base = base_sizes.get(signal, {"percentage": 0, "leverage": 1.0})
        
        # Adjust for risk
        risk_adjustment = {
            "HIGH": 0.5,
            "MEDIUM": 0.75,
            "LOW": 1.0
        }
        
        adj = risk_adjustment.get(risk['risk_level'], 0.75)
        
        final_percentage = base['percentage'] * adj
        final_leverage = min(2.0, base['leverage'])
        
        return {
            "capital_percentage": round(final_percentage, 1),
            "max_leverage": final_leverage,
            "risk_adjustment": adj,
            "recommendation": f"Use {final_percentage}% of capital with max {final_leverage}x leverage"
        }
    
    def _calculate_confidence(self, rsi, macd, patterns, trend):
        """Calculate overall confidence score"""
        scores = []
        
        # RSI confidence
        if rsi < 30 or rsi > 70:
            scores.append(0.8)
        elif 40 < rsi < 60:
            scores.append(0.4)
        else:
            scores.append(0.6)
        
        # MACD confidence
        if "STRONG" in macd['signal_type']:
            scores.append(0.9)
        elif "NEUTRAL" in macd['signal_type']:
            scores.append(0.5)
        else:
            scores.append(0.7)
        
        # Patterns confidence
        scores.append(patterns['confidence'])
        
        # Trend confidence
        scores.append(trend['strength'])
        
        return round(np.mean(scores), 3)
    
    def _generate_summary(self, signal, risk, position_size):
        """Generate human-readable summary"""
        summaries = {
            "STRONG_BUY": "🎯 STRONG BUY SIGNAL: Multiple indicators align for bullish move",
            "BUY": "📈 BUY SIGNAL: Favorable conditions for long position",
            "HOLD": "⏸️ HOLD: Market conditions unclear or mixed signals",
            "SELL": "📉 SELL SIGNAL: Consider short position or exit longs",
            "STRONG_SELL": "⚠️ STRONG SELL SIGNAL: Strong bearish alignment across indicators"
        }
        
        base = summaries.get(signal, "Monitor market for clearer signals")
        
        risk_msg = f"\n📊 Risk Level: {risk['risk_level']} (Volatility: {risk['volatility_percent']}%)"
        position_msg = f"\n💰 Position: {position_size['capital_percentage']}% of capital"
        leverage_msg = f"\n⚖️ Max Leverage: {position_size['max_leverage']}x"
        
        return base + risk_msg + position_msg + leverage_msg


class DeepSeekRiskManager:
    """
    Advanced Risk Management Algorithms
    Portfolio optimization and position sizing
    """
    
    def __init__(self):
        self.version = "DEEPSEEK_RISK_v2.0"
    
    def calculate_position_size(self, account_size: float, 
                               risk_per_trade: float,
                               entry_price: float, 
                               stop_loss: float,
                               volatility: float = 0.2,
                               win_rate: float = 0.55,
                               avg_win_loss_ratio: float = 2.0) -> Dict:
        """
        Calculate optimal position size using multiple methods
        """
        # 1. Basic Risk-based Position Sizing
        risk_amount = account_size * (risk_per_trade / 100)
        risk_per_unit = abs(entry_price - stop_loss)
        
        if risk_per_unit == 0:
            return {"error": "Stop loss too close to entry price"}
        
        basic_shares = int(risk_amount / risk_per_unit)
        basic_value = basic_shares * entry_price
        
        # 2. Kelly Criterion
        kelly_fraction = win_rate - ((1 - win_rate) / avg_win_loss_ratio)
        half_kelly = kelly_fraction / 2  # Conservative approach
        
        kelly_position = account_size * half_kelly
        kelly_shares = int(kelly_position / entry_price)
        
        # 3. Volatility-adjusted Position Sizing
        volatility_multiplier = 1.0 / (1 + volatility)  # Reduce size in high volatility
        vol_adjusted_position = basic_value * volatility_multiplier
        vol_shares = int(vol_adjusted_position / entry_price)
        
        # 4. Maximum position limits
        max_position_percent = 5.0  # Never risk more than 5% in one trade
        max_position_value = account_size * (max_position_percent / 100)
        
        # Final position (minimum of all constraints)
        final_value = min(basic_value, kelly_position, vol_adjusted_position, max_position_value)
        final_shares = int(final_value / entry_price)
        
        # Calculate metrics
        actual_risk_amount = final_shares * risk_per_unit
        actual_risk_percent = (actual_risk_amount / account_size) * 100
        
        # Reward:Risk ratio
        avg_target = entry_price * (1 + (volatility * avg_win_loss_ratio))
        reward_per_share = avg_target - entry_price
        reward_risk_ratio = reward_per_share / risk_per_unit if risk_per_unit != 0 else 0
        
        return {
            "shares": final_shares,
            "position_value": round(final_shares * entry_price, 2),
            "risk_amount": round(actual_risk_amount, 2),
            "risk_percentage": round(actual_risk_percent, 2),
            "requested_risk": risk_per_trade,
            "kelly_percentage": round(half_kelly * 100, 2),
            "volatility_adjustment": round(volatility_multiplier, 3),
            "max_position_percent": max_position_percent,
            "stop_loss_distance": round(risk_per_unit, 2),
            "reward_risk_ratio": round(reward_risk_ratio, 2),
            "sizing_method": "CONSERVATIVE_MULTI_METHOD",
            "recommendation": f"Buy {final_shares} shares (₹{final_shares * entry_price:,.2f}), Risk: {actual_risk_percent:.1f}%"
        }
    
    def calculate_var(self, returns: List[float], 
                     confidence_level: float = 0.95,
                     time_horizon: int = 1) -> Dict:
        """
        Calculate Value at Risk using multiple methods
        """
        if not returns:
            return {"error": "No returns data"}
        
        returns_array = np.array(returns)
        
        # 1. Historical VaR
        var_historical = np.percentile(returns_array, (1 - confidence_level) * 100)
        
        # 2. Parametric VaR (assuming normal distribution)
        mean_return = np.mean(returns_array)
        std_return = np.std(returns_array)
        z_score = self._get_z_score(confidence_level)
        var_parametric = mean_return - (z_score * std_return)
        
        # 3. Conditional VaR (Expected Shortfall)
        cvar = returns_array[returns_array <= var_historical].mean()
        
        # 4. Adjust for time horizon
        var_historical_adj = var_historical * np.sqrt(time_horizon)
        var_parametric_adj = var_parametric * np.sqrt(time_horizon)
        
        # 5. Worst-case scenario
        max_drawdown = self._calculate_max_drawdown_from_returns(returns_array)
        
        return {
            "var_historical": round(var_historical * 100, 3),  # as percentage
            "var_parametric": round(var_parametric * 100, 3),
            "cvar": round(cvar * 100, 3) if not np.isnan(cvar) else 0,
            "var_historical_adjusted": round(var_historical_adj * 100, 3),
            "var_parametric_adjusted": round(var_parametric_adj * 100, 3),
            "confidence_level": confidence_level,
            "time_horizon_days": time_horizon,
            "max_drawdown": round(max_drawdown * 100, 3),
            "worst_case": round(min(returns_array) * 100, 3),
            "interpretation": f"With {confidence_level*100}% confidence, you won't lose more than {abs(round(var_historical_adj * 100, 2))}% in {time_horizon} day(s)"
        }
    
    def portfolio_optimization(self, assets_returns: Dict[str, List[float]],
                             risk_free_rate: float = 0.05,
                             num_portfolios: int = 10000) -> Dict:
        """
        Modern Portfolio Theory optimization
        """
        if len(assets_returns) < 2:
            return {"error": "Need at least 2 assets for optimization"}
        
        # Prepare returns matrix
        asset_names = []
        returns_matrix = []
        
        for asset, returns in assets_returns.items():
            if len(returns) > 1:
                asset_names.append(asset)
                returns_matrix.append(returns)
        
        if len(returns_matrix) < 2:
            return {"error": "Insufficient returns data"}
        
        returns_matrix = np.array(returns_matrix)
        
        # Calculate statistics
        mean_returns = np.mean(returns_matrix, axis=1)
        cov_matrix = np.cov(returns_matrix)
        
        # Monte Carlo simulation
        results = np.zeros((4, num_portfolios))
        weights_record = []
        
        for i in range(num_portfolios):
            # Generate random weights
            weights = np.random.random(len(asset_names))
            weights /= np.sum(weights)
            weights_record.append(weights)
            
            # Portfolio statistics
            portfolio_return = np.sum(mean_returns * weights)
            portfolio_std = np.sqrt(np.dot(weights.T, np.dot(cov_matrix, weights)))
            
            # Sharpe Ratio
            if portfolio_std > 0:
                sharpe = (portfolio_return - risk_free_rate/252) / portfolio_std * np.sqrt(252)
            else:
                sharpe = 0
            
            results[0, i] = portfolio_return
            results[1, i] = portfolio_std
            results[2, i] = sharpe
            results[3, i] = self._portfolio_diversification_score(weights)
        
        # Find optimal portfolios
        max_sharpe_idx = np.argmax(results[2])
        min_vol_idx = np.argmin(results[1])
        
        optimal_weights_sharpe = weights_record[max_sharpe_idx]
        optimal_weights_vol = weights_record[min_vol_idx]
        
        # Equal weight portfolio for comparison
        equal_weights = np.ones(len(asset_names)) / len(asset_names)
        equal_return = np.sum(mean_returns * equal_weights)
        equal_std = np.sqrt(np.dot(equal_weights.T, np.dot(cov_matrix, equal_weights)))
        
        return {
            "max_sharpe_portfolio": {
                "sharpe_ratio": round(results[2, max_sharpe_idx], 3),
                "expected_return": round(results[0, max_sharpe_idx] * 252 * 100, 2),
                "volatility": round(results[1, max_sharpe_idx] * np.sqrt(252) * 100, 2),
                "allocation": {asset: round(w * 100, 2) for asset, w in zip(asset_names, optimal_weights_sharpe)},
                "diversification_score": round(results[3, max_sharpe_idx], 3)
            },
            "min_volatility_portfolio": {
                "sharpe_ratio": round(results[2, min_vol_idx], 3),
                "expected_return": round(results[0, min_vol_idx] * 252 * 100, 2),
                "volatility": round(results[1, min_vol_idx] * np.sqrt(252) * 100, 2),
                "allocation": {asset: round(w * 100, 2) for asset, w in zip(asset_names, optimal_weights_vol)},
                "diversification_score": round(results[3, min_vol_idx], 3)
            },
            "equal_weight_portfolio": {
                "expected_return": round(equal_return * 252 * 100, 2),
                "volatility": round(equal_std * np.sqrt(252) * 100, 2),
                "allocation": {asset: round(100/len(asset_names), 2) for asset in asset_names}
            },
            "efficient_frontier": {
                "min_return": round(np.min(results[0]) * 252 * 100, 2),
                "max_return": round(np.max(results[0]) * 252 * 100, 2),
                "min_volatility": round(np.min(results[1]) * np.sqrt(252) * 100, 2),
                "max_volatility": round(np.max(results[1]) * np.sqrt(252) * 100, 2)
            },
            "recommendation": "Use Max Sharpe portfolio for growth, Min Volatility for capital preservation"
        }
    
    def calculate_max_drawdown(self, prices: List[float]) -> Dict:
        """
        Calculate Maximum Drawdown and related metrics
        """
        if len(prices) < 2:
            return {"max_drawdown": 0, "duration": 0, "recovery": 0}
        
        peak = prices[0]
        max_dd = 0
        max_dd_start = 0
        max_dd_end = 0
        current_dd_start = 0
        
        for i in range(1, len(prices)):
            if prices[i] > peak:
                peak = prices[i]
                current_dd_start = i
            else:
                dd = (peak - prices[i]) / peak
                if dd > max_dd:
                    max_dd = dd
                    max_dd_start = current_dd_start
                    max_dd_end = i
        
        # Calculate recovery metrics
        if max_dd_end < len(prices) - 1:
            recovery_price = prices[-1]
            recovery_from_trough = (recovery_price - prices[max_dd_end]) / prices[max_dd_end]
            recovery_percentage = recovery_from_trough * 100
        else:
            recovery_percentage = 0
        
        # Time to recover
        if max_dd_end < len(prices) - 1:
            for i in range(max_dd_end + 1, len(prices)):
                if prices[i] >= prices[max_dd_start]:
                    recovery_time = i - max_dd_end
                    break
            else:
                recovery_time = len(prices) - max_dd_end - 1
        else:
            recovery_time = 0
        
        # Calculate Calmar Ratio (if enough data)
        if len(prices) > 252:  # 1 year of data
            annual_return = (prices[-1] / prices[0]) ** (252/len(prices)) - 1
            calmar_ratio = annual_return / max_dd if max_dd > 0 else 0
        else:
            calmar_ratio = 0
        
        return {
            "max_drawdown_percent": round(max_dd * 100, 2),
            "drawdown_duration": max_dd_end - max_dd_start,
            "recovery_time": recovery_time,
            "peak_price": round(prices[max_dd_start], 2),
            "trough_price": round(prices[max_dd_end], 2),
            "recovery_percentage": round(recovery_percentage, 2),
            "calmar_ratio": round(calmar_ratio, 3),
            "current_drawdown": round(((peak - prices[-1]) / peak * 100), 2) if peak > 0 else 0,
            "interpretation": f"Worst loss: {round(max_dd * 100, 1)}% over {max_dd_end - max_dd_start} periods"
        }
    
    def calculate_correlation_matrix(self, assets_data: Dict[str, List[float]]) -> Dict:
        """
        Calculate correlation matrix and diversification insights
        """
        if len(assets_data) < 2:
            return {"error": "Need at least 2 assets"}
        
        # Align data lengths
        min_length = min(len(data) for data in assets_data.values())
        aligned_data = {}
        
        for asset, data in assets_data.items():
            if len(data) >= min_length:
                aligned_data[asset] = data[-min_length:]
        
        if len(aligned_data) < 2:
            return {"error": "Could not align data"}
        
        # Calculate returns
        returns_data = {}
        for asset, prices in aligned_data.items():
            returns = np.diff(prices) / prices[:-1]
            returns_data[asset] = returns
        
        # Create correlation matrix
        assets = list(returns_data.keys())
        n_assets = len(assets)
        corr_matrix = np.ones((n_assets, n_assets))
        
        for i in range(n_assets):
            for j in range(i+1, n_assets):
                corr = np.corrcoef(returns_data[assets[i]], returns_data[assets[j]])[0, 1]
                corr_matrix[i, j] = corr
                corr_matrix[j, i] = corr
        
        # Find highly correlated pairs
        high_corr_pairs = []
        low_corr_pairs = []
        
        for i in range(n_assets):
            for j in range(i+1, n_assets):
                corr = corr_matrix[i, j]
                if corr > 0.7:
                    high_corr_pairs.append({
                        "pair": f"{assets[i]}-{assets[j]}",
                        "correlation": round(corr, 3),
                        "interpretation": "High correlation - Low diversification benefit"
                    })
                elif corr < 0.3:
                    low_corr_pairs.append({
                        "pair": f"{assets[i]}-{assets[j]}",
                        "correlation": round(corr, 3),
                        "interpretation": "Low correlation - Good for diversification"
                    })
        
        # Calculate average correlation
        upper_triangular = corr_matrix[np.triu_indices(n_assets, k=1)]
        avg_correlation = np.mean(upper_triangular)
        
        # Diversification score (1 - average correlation)
        diversification_score = 1 - abs(avg_correlation)
        
        return {
            "assets": assets,
            "correlation_matrix": corr_matrix.tolist(),
            "average_correlation": round(avg_correlation, 3),
            "diversification_score": round(diversification_score, 3),
            "highly_correlated_pairs": high_corr_pairs[:5],  # Top 5
            "low_correlated_pairs": low_corr_pairs[:5],  # Top 5
            "recommendation": self._get_diversification_recommendation(diversification_score, avg_correlation)
        }
    
    def _get_z_score(self, confidence_level):
        """Get Z-score for given confidence level"""
        z_scores = {
            0.90: 1.282,
            0.95: 1.645,
            0.975: 1.960,
            0.99: 2.326,
            0.995: 2.576,
            0.999: 3.090
        }
        return z_scores.get(confidence_level, 1.645)  # Default 95% confidence
    
    def _calculate_max_drawdown_from_returns(self, returns):
        """Calculate max drawdown from returns series"""
        cumulative = np.cumprod(1 + returns)
        peak = np.maximum.accumulate(cumulative)
        drawdown = (peak - cumulative) / peak
        return np.max(drawdown)
    
    def _portfolio_diversification_score(self, weights):
        """Calculate diversification score (1 - sum of squared weights)"""
        return 1 - np.sum(np.square(weights))
    
    def _get_diversification_recommendation(self, score, avg_corr):
        """Get diversification recommendation based on score"""
        if score > 0.7:
            return "Excellent diversification - Portfolio is well balanced"
        elif score > 0.5:
            return "Good diversification - Consider adding more uncorrelated assets"
        elif score > 0.3:
            return "Moderate diversification - High correlation between assets"
        else:
            return "Poor diversification - Assets move together, high risk concentration"


class DeepSeekMarketIntelligence:
    """
    Market Intelligence and Sentiment Analysis
    """
    
    def __init__(self):
        self.version = "DEEPSEEK_INTELLIGENCE_v2.0"
    
    def analyze_market_sentiment(self, technical_indicators: Dict,
                                price_action: Dict,
                                volume_analysis: Dict,
                                market_breadth: Optional[Dict] = None) -> Dict:
        """
        Analyze overall market sentiment from multiple factors
        """
        sentiment_scores = []
        factors = []
        
        # 1. Technical Indicators Sentiment
        tech_sentiment = self._analyze_technical_sentiment(technical_indicators)
        sentiment_scores.append(tech_sentiment['score'])
        factors.append(tech_sentiment['summary'])
        
        # 2. Price Action Sentiment
        price_sentiment = self._analyze_price_action_sentiment(price_action)
        sentiment_scores.append(price_sentiment['score'])
        factors.append(price_sentiment['summary'])
        
        # 3. Volume Sentiment
        volume_sentiment = self._analyze_volume_sentiment(volume_analysis)
        sentiment_scores.append(volume_sentiment['score'])
        factors.append(volume_sentiment['summary'])
        
        # 4. Market Breadth (if available)
        if market_breadth:
            breadth_sentiment = self._analyze_market_breadth(market_breadth)
            sentiment_scores.append(breadth_sentiment['score'])
            factors.append(breadth_sentiment['summary'])
        
        # Calculate overall sentiment
        avg_score = np.mean(sentiment_scores)
        
        if avg_score > 0.7:
            sentiment = "STRONGLY_BULLISH"
            color = "GREEN"
        elif avg_score > 0.55:
            sentiment = "BULLISH"
            color = "LIGHT_GREEN"
        elif avg_score > 0.45:
            sentiment = "NEUTRAL"
            color = "YELLOW"
        elif avg_score > 0.3:
            sentiment = "BEARISH"
            color = "LIGHT_RED"
        else:
            sentiment = "STRONGLY_BEARISH"
            color = "RED"
        
        # Confidence based on agreement
        score_std = np.std(sentiment_scores)
        confidence = 1 - min(score_std, 0.5)  # Higher confidence when scores agree
        
        return {
            "overall_sentiment": sentiment,
            "sentiment_score": round(avg_score, 3),
            "sentiment_color": color,
            "confidence": round(confidence, 3),
            "factors": factors,
            "technical_score": tech_sentiment['score'],
            "price_action_score": price_sentiment['score'],
            "volume_score": volume_sentiment['score'],
            "market_phase": self._determine_market_phase(avg_score, confidence),
            "trading_bias": self._get_trading_bias(sentiment, confidence),
            "risk_appetite": "AGGRESSIVE" if sentiment == "STRONGLY_BULLISH" and confidence > 0.7 else
                           "MODERATE" if sentiment in ["BULLISH", "NEUTRAL"] else "DEFENSIVE"
        }
    
    def _analyze_technical_sentiment(self, indicators):
        """Analyze sentiment from technical indicators"""
        score = 0.5
        factors = []
        
        # RSI
        if 'rsi' in indicators:
            rsi = indicators['rsi']
            if rsi > 70:
                score -= 0.2
                factors.append("RSI Overbought")
            elif rsi < 30:
                score += 0.2
                factors.append("RSI Oversold")
            elif 50 < rsi < 60:
                score += 0.1
                factors.append("RSI Bullish")
        
        # MACD
        if 'macd_signal' in indicators:
            signal = indicators['macd_signal']
            if "BULLISH" in signal:
                score += 0.15
                factors.append("MACD Bullish")
            elif "BEARISH" in signal:
                score -= 0.15
                factors.append("MACD Bearish")
        
        # Trend
        if 'trend' in indicators:
            trend = indicators['trend']
            if "UPTREND" in trend:
                score += 0.2
                factors.append("Uptrend")
            elif "DOWNTREND" in trend:
                score -= 0.2
                factors.append("Downtrend")
        
        return {
            "score": max(0, min(1, score)),
            "summary": " | ".join(factors) if factors else "Neutral Technicals"
        }
    
    def _analyze_price_action_sentiment(self, price_action):
        """Analyze sentiment from price action"""
        score = 0.5
        factors = []
        
        # Higher highs and higher lows
        if price_action.get('making_higher_highs', False):
            score += 0.15
            factors.append("Higher Highs")
        
        if price_action.get('making_higher_lows', False):
            score += 0.15
            factors.append("Higher Lows")
        
        # Breakouts
        if price_action.get('breakout_above_resistance', False):
            score += 0.2
            factors.append("Breakout Above Resistance")
        
        if price_action.get('breakdown_below_support', False):
            score -= 0.2
            factors.append("Breakdown Below Support")
        
        # Candlestick patterns
        patterns = price_action.get('bullish_patterns', [])
        if patterns:
            score += 0.1 * len(patterns)
            factors.append(f"{len(patterns)} Bullish Patterns")
        
        patterns = price_action.get('bearish_patterns', [])
        if patterns:
            score -= 0.1 * len(patterns)
            factors.append(f"{len(patterns)} Bearish Patterns")
        
        return {
            "score": max(0, min(1, score)),
            "summary": " | ".join(factors) if factors else "Neutral Price Action"
        }
    
    def _analyze_volume_sentiment(self, volume):
        """Analyze sentiment from volume analysis"""
        score = 0.5
        factors = []
        
        # Volume confirmation
        if volume.get('confirmation') == "STRONG_CONFIRMATION":
            score += 0.2
            factors.append("Volume Confirmation")
        elif volume.get('confirmation') == "DIVERGENCE":
            score -= 0.2
            factors.append("Volume Divergence")
        
        # Volume trend
        if volume.get('volume_trend') == "VERY_HIGH":
            score += 0.15
            factors.append("High Volume")
        elif volume.get('volume_trend') == "VERY_LOW":
            score -= 0.1
            factors.append("Low Volume")
        
        # Volume climax
        climax = volume.get('volume_climax', '')
        if "ACCUMULATION" in climax:
            score += 0.25
            factors.append("Accumulation Volume")
        elif "DISTRIBUTION" in climax:
            score -= 0.25
            factors.append("Distribution Volume")
        
        return {
            "score": max(0, min(1, score)),
            "summary": " | ".join(factors) if factors else "Neutral Volume"
        }
    
    def _analyze_market_breadth(self, breadth):
        """Analyze market breadth sentiment"""
        score = 0.5
        factors = []
        
        # Advance-Decline
        if breadth.get('advance_decline_ratio', 1) > 1.5:
            score += 0.2
            factors.append("Strong Advance-Decline")
        elif breadth.get('advance_decline_ratio', 1) < 0.67:
            score -= 0.2
            factors.append("Weak Advance-Decline")
        
        # New Highs vs New Lows
        if breadth.get('new_highs_new_lows_ratio', 1) > 2:
            score += 0.15
            factors.append("Many New Highs")
        elif breadth.get('new_highs_new_lows_ratio', 1) < 0.5:
            score -= 0.15
            factors.append("Many New Lows")
        
        return {
            "score": max(0, min(1, score)),
            "summary": " | ".join(factors) if factors else "Neutral Breadth"
        }
    
    def _determine_market_phase(self, sentiment_score, confidence):
        """Determine current market phase"""
        if sentiment_score > 0.7 and confidence > 0.7:
            return "BULL_MARKET"
        elif sentiment_score < 0.3 and confidence > 0.7:
            return "BEAR_MARKET"
        elif 0.4 < sentiment_score < 0.6 and confidence > 0.6:
            return "CONSOLIDATION"
        elif confidence < 0.5:
            return "UNCERTAIN_TRANSITION"
        else:
            return "CORRECTION_PHASE"
    
    def _get_trading_bias(self, sentiment, confidence):
        """Get trading bias recommendation"""
        if sentiment == "STRONGLY_BULLISH" and confidence > 0.7:
            return "AGGRESSIVE_LONG"
        elif sentiment == "BULLISH":
            return "MODERATE_LONG"
        elif sentiment == "NEUTRAL":
            return "NEUTRAL_SWING"
        elif sentiment == "BEARISH":
            return "MODERATE_SHORT"
        elif sentiment == "STRONGLY_BEARISH" and confidence > 0.7:
            return "AGGRESSIVE_SHORT"
        else:
            return "DEFENSIVE_HEDGED"


# ==================== QUANTUM TRADING ENGINE ====================

class QuantumTradingEngine:
    """
    Quantum AI Trading Engine - Integrates all algorithms
    """
    
    def __init__(self):
        self.technical = DeepSeekTechnicalAnalyzer()
        self.risk = DeepSeekRiskManager()
        self.intelligence = DeepSeekMarketIntelligence()
        self.version = "QUANTUM_TRADING_ENGINE_v4.0"
    
    def generate_trade_signals(self, market_data: Dict) -> Dict:
        """
        Generate complete trading signals with risk management
        """
        # Extract data
        opens = market_data.get('opens', [])
        highs = market_data.get('highs', [])
        lows = market_data.get('lows', [])
        closes = market_data.get('closes', [])
        volumes = market_data.get('volumes', [])
        
        if len(closes) < 50:
            return {"error": "Insufficient data", "recommendation": "WAIT"}
        
        # Comprehensive analysis
        analysis = self.technical.comprehensive_analysis(opens, highs, lows, closes, volumes)
        
        if "error" in analysis:
            return analysis
        
        # Market sentiment
        sentiment = self.intelligence.analyze_market_sentiment(
            technical_indicators={
                'rsi': analysis['rsi'],
                'macd_signal': analysis['macd']['signal_type'],
                'trend': analysis['trend']['trend']
            },
            price_action={
                'making_higher_highs': analysis['trend']['trend'] in ["UPTREND", "STRONG_UPTREND"],
                'making_higher_lows': analysis['trend']['slope'] > 0,
                'bullish_patterns': analysis['patterns']['patterns'],
                'bearish_patterns': []
            },
            volume_analysis=analysis.get('volume', {}),
            market_breadth=None
        )
        
        # Position sizing
        current_price = closes[-1]
        
        # Determine stop loss based on volatility
        volatility = analysis['bollinger_bands']['bandwidth']
        if volatility > 0.3:
            stop_loss_pct = 0.03  # 3%
        elif volatility > 0.2:
            stop_loss_pct = 0.025  # 2.5%
        elif volatility > 0.1:
            stop_loss_pct = 0.02  # 2%
        else:
            stop_loss_pct = 0.015  # 1.5%
        
        stop_loss = current_price * (1 - stop_loss_pct) if analysis['signal'] in ["BUY", "STRONG_BUY"] else current_price * (1 + stop_loss_pct)
        
        # Calculate position size
        position = self.risk.calculate_position_size(
            account_size=1000000,  # Example: 10 lakh account
            risk_per_trade=2.0,  # 2% risk per trade
            entry_price=current_price,
            stop_loss=stop_loss,
            volatility=volatility
        )
        
        # Entry and exit levels
        entry_exit = self._calculate_entry_exit_levels(
            current_price, 
            analysis['signal'],
            analysis['support_resistance'],
            volatility
        )
        
        # Trade management rules
        trade_rules = self._generate_trade_rules(
            analysis['signal'],
            sentiment['overall_sentiment'],
            analysis['regime']['regime']
        )
        
        return {
            "timestamp": datetime.now().isoformat(),
            "signal": analysis['signal'],
            "confidence": analysis['confidence'],
            "price": current_price,
            
            # Analysis
            "technical_analysis": analysis,
            "market_sentiment": sentiment,
            
            # Trade Setup
            "entry_price": current_price,
            "stop_loss": round(stop_loss, 2),
            "take_profit": entry_exit['take_profit'],
            "position_size": position,
            "entry_exit_levels": entry_exit,
            
            # Risk Management
            "risk_assessment": analysis['risk'],
            "maximum_loss": position['risk_amount'],
            "reward_risk_ratio": position['reward_risk_ratio'],
            
            # Trade Rules
            "trade_rules": trade_rules,
            "holding_period": trade_rules['holding_period'],
            "exit_strategy": trade_rules['exit_strategy'],
            
            # Summary
            "summary": f"{analysis['signal']} at ₹{current_price:.2f} | SL: ₹{stop_loss:.2f} | RR: {position['reward_risk_ratio']:.2f}",
            "recommendation": self._get_trade_recommendation(analysis['signal'], analysis['confidence']),
            "engine_version": self.version
        }
    
    def _calculate_entry_exit_levels(self, current_price, signal, sr_levels, volatility):
        """Calculate entry and exit price levels"""
        
        if signal in ["BUY", "STRONG_BUY"]:
            # For buy signals
            entry = current_price * 0.995  # Slight dip for better entry
            stop_loss = entry * 0.98  # 2% stop loss
            
            # Multiple profit targets
            targets = [
                entry * (1 + volatility * 1),   # Target 1
                entry * (1 + volatility * 2),   # Target 2
                entry * (1 + volatility * 3)    # Target 3
            ]
            
            # Adjust based on nearest resistance
            nearest_resistance = sr_levels.get('nearest_resistance', entry * 1.05)
            if nearest_resistance > entry:
                targets[0] = min(targets[0], nearest_resistance * 0.98)
            
        elif signal in ["SELL", "STRONG_SELL"]:
            # For sell signals
            entry = current_price * 1.005  # Slight bounce for better entry
            stop_loss = entry * 1.02  # 2% stop loss
            
            # Multiple profit targets
            targets = [
                entry * (1 - volatility * 1),   # Target 1
                entry * (1 - volatility * 2),   # Target 2
                entry * (1 - volatility * 3)    # Target 3
            ]
            
            # Adjust based on nearest support
            nearest_support = sr_levels.get('nearest_support', entry * 0.95)
            if nearest_support < entry:
                targets[0] = max(targets[0], nearest_support * 1.02)
        
        else:  # HOLD
            entry = current_price
            stop_loss = current_price * 0.99
            targets = [current_price]
        
        return {
            "entry": round(entry, 2),
            "stop_loss": round(stop_loss, 2),
            "take_profit": [round(t, 2) for t in targets],
            "risk_per_trade": round(abs(entry - stop_loss), 2),
            "target_1_reward": round((targets[0] - entry) / abs(entry - stop_loss), 2) if signal in ["BUY", "STRONG_BUY"] else 
                              round((entry - targets[0]) / abs(entry - stop_loss), 2),
            "partial_exits": [
                {"price": round(targets[0], 2), "percentage": 40},
                {"price": round(targets[1], 2), "percentage": 30} if len(targets) > 1 else None,
                {"price": round(targets[2], 2), "percentage": 30} if len(targets) > 2 else None
            ]
        }
    
    def _generate_trade_rules(self, signal, sentiment, regime):
        """Generate trade management rules"""
        
        base_rules = {
            "STRONG_BUY": {
                "holding_period": "3-10 days",
                "exit_strategy": "Scale out at targets",
                "add_to_position": "On pullback to support",
                "max_position_size": "10% of capital",
                "trailing_stop": "Start at 2%, move to breakeven at 1R"
            },
            "BUY": {
                "holding_period": "2-7 days",
                "exit_strategy": "Take partial profits",
                "add_to_position": "Only if strong confirmation",
                "max_position_size": "7% of capital",
                "trailing_stop": "Start at 2.5%"
            },
            "HOLD": {
                "holding_period": "Wait for signal",
                "exit_strategy": "No position",
                "add_to_position": "No",
                "max_position_size": "0%",
                "trailing_stop": "N/A"
            },
            "SELL": {
                "holding_period": "2-7 days",
                "exit_strategy": "Take partial profits",
                "add_to_position": "Only if strong confirmation",
                "max_position_size": "7% of capital",
                "trailing_stop": "Start at 2.5%"
            },
            "STRONG_SELL": {
                "holding_period": "3-10 days",
                "exit_strategy": "Scale out at targets",
                "add_to_position": "On bounce to resistance",
                "max_position_size": "10% of capital",
                "trailing_stop": "Start at 2%, move to breakeven at 1R"
            }
        }
        
        rules = base_rules.get(signal, base_rules["HOLD"])
        
        # Adjust for market regime
        if "HIGH_VOLATILITY" in regime:
            rules['holding_period'] = "1-5 days"
            rules['max_position_size'] = str(float(rules['max_position_size'].replace('%', '')) * 0.7) + "%"
        
        # Adjust for sentiment
        if sentiment in ["STRONGLY_BULLISH", "STRONGLY_BEARISH"]:
            if "STRONG" not in signal:
                rules['max_position_size'] = str(float(rules['max_position_size'].replace('%', '')) * 1.2) + "%"
        
        return rules
    
    def _get_trade_recommendation(self, signal, confidence):
        """Generate trade recommendation message"""
        recommendations = {
            "STRONG_BUY": f"🎯 HIGH CONVICTION LONG (Confidence: {confidence:.0%}) - Enter on slight dip",
            "BUY": f"📈 MODERATE LONG (Confidence: {confidence:.0%}) - Enter with smaller size",
            "HOLD": f"⏸️ NO CLEAR EDGE (Confidence: {confidence:.0%}) - Wait for better setup",
            "SELL": f"📉 MODERATE SHORT (Confidence: {confidence:.0%}) - Enter with smaller size",
            "STRONG_SELL": f"⚠️ HIGH CONVICTION SHORT (Confidence: {confidence:.0%}) - Enter on bounce"
        }
        return recommendations.get(signal, "Monitor market conditions")


# ==================== EXAMPLE USAGE ====================

def example_usage():
    """Example of using the DeepSeek Algorithms"""
    print("🤖 DEEPSEEK INTELLIGENT ALGORITHMS - DEMO")
    print("="*60)
    
    # Create sample data
    np.random.seed(42)
    n_points = 100
    
    # Generate realistic price data
    base_price = 100
    prices = [base_price]
    for i in range(1, n_points):
        change = np.random.normal(0.001, 0.02)  # 0.1% mean, 2% std
        prices.append(prices[-1] * (1 + change))
    
    highs = [p * (1 + abs(np.random.normal(0, 0.01))) for p in prices]
    lows = [p * (1 - abs(np.random.normal(0, 0.01))) for p in prices]
    opens = [prices[i-1] if i > 0 else prices[0] for i in range(n_points)]
    volumes = [np.random.randint(1000, 10000) for _ in range(n_points)]
    
    # Initialize engines
    technical = DeepSeekTechnicalAnalyzer()
    risk = DeepSeekRiskManager()
    engine = QuantumTradingEngine()
    
    print("\n1. TECHNICAL ANALYSIS DEMO:")
    print("-"*40)
    
    # RSI
    rsi = technical.calculate_rsi(prices)
    print(f"📊 RSI: {rsi} ({'Oversold' if rsi < 30 else 'Overbought' if rsi > 70 else 'Neutral'})")
    
    # MACD
    macd = technical.calculate_macd(prices)
    print(f"📈 MACD: {macd['signal_type']} (Line: {macd['macd']:.4f})")
    
    # Bollinger Bands
    bb = technical.calculate_bollinger_bands(prices)
    print(f"📉 Bollinger Bands: {bb['position']} (Bandwidth: {bb['bandwidth']:.4f})")
    
    # Trend Analysis
    trend = technical.analyze_trend(prices)
    print(f"🔄 Trend: {trend['trend']} (Strength: {trend['strength']:.2f})")
    
    print("\n2. RISK MANAGEMENT DEMO:")
    print("-"*40)
    
    # Position Sizing
    position = risk.calculate_position_size(
        account_size=1000000,  # 10 lakh
        risk_per_trade=2.0,    # 2%
        entry_price=prices[-1],
        stop_loss=prices[-1] * 0.97,  # 3% stop loss
        volatility=0.2
    )
    print(f"💰 Position Size: {position['shares']} shares")
    print(f"📉 Risk Amount: ₹{position['risk_amount']:,.2f}")
    print(f"⚖️ Reward:Risk Ratio: {position['reward_risk_ratio']:.2f}")
    
    # Value at Risk
    returns = np.diff(prices) / prices[:-1]
    var = risk.calculate_var(returns.tolist(), confidence_level=0.95)
    print(f"🎯 95% VaR: {abs(var['var_historical']):.2f}% (1-day)")
    
    print("\n3. QUANTUM TRADING ENGINE DEMO:")
    print("-"*40)
    
    # Generate trade signal
    market_data = {
        'opens': opens[-50:],
        'highs': highs[-50:],
        'lows': lows[-50:],
        'closes': prices[-50:],
        'volumes': volumes[-50:]
    }
    
    signal = engine.generate_trade_signals(market_data)
    print(f"🚀 Signal: {signal['signal']}")
    print(f"💡 Recommendation: {signal['recommendation']}")
    print(f"📊 Confidence: {signal['confidence']:.0%}")
    
    print("\n" + "="*60)
    print("✅ DEEPSEEK ALGORITHMS DEMO COMPLETE!")
    print("="*60)


if __name__ == "__main__":
    example_usage()
def predict(self, x):
        """
        Run prediction using LSTM model.
        """
        self.eval()
        import torch
        with torch.no_grad():
            return self.model(x)

def calculate_risk(self, capital, exposure):
        """
        Adaptive risk calculation.
        """
        import numpy as np
        base_risk = 0.02 * capital
        return round(base_risk * (1 + np.tanh(exposure / 100)), 2)
class DeepSeekAlgorithms:
    def __init__(self):
        self.market = DeepSeekMarketIntelligence()
        self.risk = DeepSeekRiskManager()
        self.technical = DeepSeekTechnicalAnalyzer()
        self.engine = QuantumTradingEngine()
