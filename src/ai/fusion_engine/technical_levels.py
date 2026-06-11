"""
Technical Levels Calculator for Trading Decisions
Pure Technical Analysis without ML dependencies
"""

import numpy as np
import pandas as pd
from typing import Dict, List, Any, Optional, Tuple
from scipy.signal import argrelextrema
from datetime import datetime
import logging

logger = logging.getLogger(__name__)


class TechnicalLevelsCalculator:
    """Calculate technical levels for trading decisions"""
    
    def __init__(self, window_size: int = 20):
        self.window_size = window_size
        self.support_levels = {}
        self.resistance_levels = {}
    
    # ==========================================================
    # ✅ FIXED METHOD - Returns dict instead of tuple
    # ==========================================================
    def calculate_levels(self, price_df) -> Dict[str, Any]:
        """
        Calculate simple support and resistance levels
        
        Args:
            price_df: DataFrame with OHLC data
            
        Returns:
            Dictionary with support, resistance, and other technical levels
        """
        if price_df is None or price_df.empty:
            return {
                "nearest_support": None,
                "nearest_resistance": None,
                "trend_bias": "NEUTRAL",
                "all_support_levels": [],
                "all_resistance_levels": []
            }
        
        try:
            # Extract price columns
            if isinstance(price_df, pd.DataFrame):
                if 'low' in price_df.columns:
                    support = float(price_df['low'].min())
                else:
                    support = float(price_df.iloc[:, 1].min())
                
                if 'high' in price_df.columns:
                    resistance = float(price_df['high'].max())
                else:
                    resistance = float(price_df.iloc[:, 2].max())
                
                if 'close' in price_df.columns:
                    current_price = float(price_df['close'].iloc[-1])
                else:
                    current_price = float(price_df.iloc[-1, -1])
            else:
                # Handle if it's a Series or array
                support = float(np.min(price_df))
                resistance = float(np.max(price_df))
                current_price = float(price_df[-1])
            
            # Determine trend bias
            mid_point = (support + resistance) / 2
            if current_price > mid_point * 1.05:
                trend_bias = "BULLISH"
            elif current_price < mid_point * 0.95:
                trend_bias = "BEARISH"
            else:
                trend_bias = "NEUTRAL"
            
            # Return proper dictionary format expected by FusionContextManager
            return {
                "nearest_support": support,
                "nearest_resistance": resistance,
                "trend_bias": trend_bias,
                "current_price": current_price,
                "all_support_levels": [support],
                "all_resistance_levels": [resistance],
                "price_range": resistance - support,
                "mid_point": mid_point
            }
            
        except Exception as e:
            logger.error(f"Error in calculate_levels: {e}")
            return {
                "nearest_support": None,
                "nearest_resistance": None,
                "trend_bias": "NEUTRAL",
                "all_support_levels": [],
                "all_resistance_levels": []
            }
    
    def calculate_support_resistance(self, df: pd.DataFrame, 
                                   symbol: str) -> Dict[str, List[float]]:
        """
        Calculate dynamic support and resistance levels
        
        Args:
            df: OHLCV DataFrame
            symbol: Stock symbol
            
        Returns:
            Dictionary with support and resistance levels
        """
        if len(df) < 50:
            return {'support': [], 'resistance': []}
        
        closes = df['close'].values
        highs = df['high'].values
        lows = df['low'].values
        
        # Method 1: Pivot Points
        pivot_levels = self._calculate_pivot_points(df)
        
        # Method 2: Swing Highs/Lows
        swing_levels = self._calculate_swing_levels(df)
        
        # Method 3: Moving Average based levels
        ma_levels = self._calculate_ma_levels(df)
        
        # Method 4: Fibonacci levels
        fib_levels = self._calculate_fibonacci_levels(df)
        
        # Combine all methods
        support_levels = self._combine_levels(
            pivot_levels['support'],
            swing_levels['support'],
            ma_levels['support'],
            fib_levels['support']
        )
        
        resistance_levels = self._combine_levels(
            pivot_levels['resistance'],
            swing_levels['resistance'],
            ma_levels['resistance'],
            fib_levels['resistance']
        )
        
        # Sort and deduplicate
        support_levels = sorted(list(set(support_levels)))
        resistance_levels = sorted(list(set(resistance_levels)))
        
        # Store for future reference
        self.support_levels[symbol] = support_levels
        self.resistance_levels[symbol] = resistance_levels
        
        return {
            'support': support_levels,
            'resistance': resistance_levels,
            'current_price': float(df['close'].iloc[-1]),
            'timestamp': df.index[-1]
        }
    
    def _calculate_pivot_points(self, df: pd.DataFrame) -> Dict[str, List[float]]:
        """Calculate classic pivot points"""
        if len(df) < 2:
            return {'support': [], 'resistance': []}
        
        # Use previous day's data for daily pivots
        prev_high = df['high'].iloc[-2]
        prev_low = df['low'].iloc[-2]
        prev_close = df['close'].iloc[-2]
        
        # Calculate pivot point
        pivot = (prev_high + prev_low + prev_close) / 3
        
        # Calculate support and resistance levels
        r1 = 2 * pivot - prev_low
        s1 = 2 * pivot - prev_high
        r2 = pivot + (prev_high - prev_low)
        s2 = pivot - (prev_high - prev_low)
        r3 = prev_high + 2 * (pivot - prev_low)
        s3 = prev_low - 2 * (prev_high - pivot)
        
        return {
            'support': [float(s1), float(s2), float(s3)],
            'resistance': [float(r1), float(r2), float(r3)],
            'pivot': float(pivot)
        }
    
    def _calculate_swing_levels(self, df: pd.DataFrame, 
                               order: int = 5) -> Dict[str, List[float]]:
        """Calculate swing highs and lows"""
        highs = df['high'].values
        lows = df['low'].values
        
        # Find local maxima (swing highs)
        swing_high_indices = argrelextrema(highs, np.greater, order=order)[0]
        swing_highs = highs[swing_high_indices].tolist()
        
        # Find local minima (swing lows)
        swing_low_indices = argrelextrema(lows, np.less, order=order)[0]
        swing_lows = lows[swing_low_indices].tolist()
        
        return {
            'support': swing_lows[-5:],  # Last 5 swing lows
            'resistance': swing_highs[-5:]  # Last 5 swing highs
        }
    
    def _calculate_ma_levels(self, df: pd.DataFrame) -> Dict[str, List[float]]:
        """Calculate moving average based levels"""
        closes = df['close']
        
        # Calculate various MAs
        ma_20 = closes.rolling(window=20).mean().iloc[-1]
        ma_50 = closes.rolling(window=50).mean().iloc[-1]
        ma_100 = closes.rolling(window=100).mean().iloc[-1]
        ma_200 = closes.rolling(window=200).mean().iloc[-1]
        
        # Use MAs as dynamic support/resistance
        current_price = closes.iloc[-1]
        
        # Determine which MAs are below/above current price
        support_levels = []
        resistance_levels = []
        
        for ma_value, ma_name in [(ma_20, 'MA20'), (ma_50, 'MA50'), 
                                 (ma_100, 'MA100'), (ma_200, 'MA200')]:
            if ma_value < current_price:
                support_levels.append(float(ma_value))
            else:
                resistance_levels.append(float(ma_value))
        
        return {
            'support': support_levels,
            'resistance': resistance_levels
        }
    
    def _calculate_fibonacci_levels(self, df: pd.DataFrame) -> Dict[str, List[float]]:
        """Calculate Fibonacci retracement levels"""
        if len(df) < 60:  # Need enough data for swing detection
            return {'support': [], 'resistance': []}
        
        # Find recent swing high and low
        highs = df['high'].values[-60:]
        lows = df['low'].values[-60:]
        
        swing_high = np.max(highs)
        swing_low = np.min(lows)
        
        # Fibonacci levels
        diff = swing_high - swing_low
        
        fib_levels = {
            0.236: swing_high - diff * 0.236,
            0.382: swing_high - diff * 0.382,
            0.5: swing_high - diff * 0.5,
            0.618: swing_high - diff * 0.618,
            0.786: swing_high - diff * 0.786
        }
        
        current_price = df['close'].iloc[-1]
        
        # Classify as support or resistance
        support = []
        resistance = []
        
        for level, price in fib_levels.items():
            if price < current_price:
                support.append(float(price))
            else:
                resistance.append(float(price))
        
        return {
            'support': support,
            'resistance': resistance,
            'swing_high': float(swing_high),
            'swing_low': float(swing_low)
        }
    
    def _combine_levels(self, *level_lists) -> List[float]:
        """Combine and filter levels from different methods"""
        all_levels = []
        for levels in level_lists:
            all_levels.extend(levels)
        
        # Remove duplicates and sort
        unique_levels = sorted(list(set(all_levels)))
        
        # Filter levels that are too close to each other (within 0.5%)
        filtered_levels = []
        for level in unique_levels:
            if not filtered_levels:
                filtered_levels.append(level)
            else:
                # Check if level is too close to previous level
                last_level = filtered_levels[-1]
                if abs(level - last_level) / last_level > 0.005:  # 0.5% threshold
                    filtered_levels.append(level)
        
        return filtered_levels
    
    def identify_key_levels(self, df: pd.DataFrame, 
                          symbol: str) -> Dict[str, Any]:
        """Identify key support and resistance levels"""
        levels = self.calculate_support_resistance(df, symbol)
        
        current_price = df['close'].iloc[-1]
        
        # Find nearest support and resistance
        nearest_support = None
        nearest_resistance = None
        
        for support in levels['support']:
            if support < current_price:
                if nearest_support is None or support > nearest_support:
                    nearest_support = support
        
        for resistance in levels['resistance']:
            if resistance > current_price:
                if nearest_resistance is None or resistance < nearest_resistance:
                    nearest_resistance = resistance
        
        # Calculate distance to nearest levels
        support_distance = None
        resistance_distance = None
        
        if nearest_support:
            support_distance = ((current_price - nearest_support) / current_price) * 100
        
        if nearest_resistance:
            resistance_distance = ((nearest_resistance - current_price) / current_price) * 100
        
        # Classify price location
        price_location = self.classify_price_location({
            'current_price': current_price,
            'nearest_support': nearest_support,
            'nearest_resistance': nearest_resistance
        })
        
        return {
            'current_price': current_price,
            'nearest_support': nearest_support,
            'nearest_resistance': nearest_resistance,
            'support_distance_pct': support_distance,
            'resistance_distance_pct': resistance_distance,
            'price_location': price_location,
            'all_support_levels': levels['support'],
            'all_resistance_levels': levels['resistance'],
            'timestamp': datetime.now()
        }
    
    def calculate_pivot_strength(self, df: pd.DataFrame, 
                               level: float, 
                               level_type: str) -> float:
        """Calculate strength of a support/resistance level"""
        
        # Count touches
        if level_type == 'support':
            touches = np.sum(df['low'] <= level * 1.005)  # Within 0.5%
            bounces = np.sum((df['low'] <= level * 1.005) & 
                           (df['close'] > df['open']))  # Bullish bounce
        else:  # resistance
            touches = np.sum(df['high'] >= level * 0.995)  # Within 0.5%
            bounces = np.sum((df['high'] >= level * 0.995) & 
                           (df['close'] < df['open']))  # Bearish bounce
        
        # Calculate time since last touch
        if level_type == 'support':
            last_touch_idx = np.where(df['low'] <= level * 1.005)[0]
        else:
            last_touch_idx = np.where(df['high'] >= level * 0.995)[0]
        
        if len(last_touch_idx) > 0:
            periods_since_touch = len(df) - last_touch_idx[-1]
        else:
            periods_since_touch = len(df)
        
        # Calculate strength score (0-1)
        touch_score = min(touches / 10, 1.0)  # Max 10 touches
        bounce_score = min(bounces / max(touches, 1), 1.0)
        recency_score = 1.0 - min(periods_since_touch / 50, 1.0)  # Decay over 50 periods
        
        strength = 0.4 * touch_score + 0.4 * bounce_score + 0.2 * recency_score
        
        return min(max(strength, 0), 1)
    
    def classify_price_location(self, price, support=None, resistance=None):
        """Classify price location relative to support/resistance"""
        if support is None or resistance is None:
            return "MID_RANGE"
        if price <= support:
            return "AT_SUPPORT"
        if price >= resistance:
            return "AT_RESISTANCE"
        return "MID_RANGE"
    
    def get_trading_recommendation(self, df: pd.DataFrame, symbol: str) -> Dict[str, Any]:
        """
        Generate trading recommendation based on technical levels
        
        Returns:
            Dictionary with recommendation and confidence
        """
        key_levels = self.identify_key_levels(df, symbol)
        
        price_location = key_levels.get('price_location', 'UNKNOWN')
        current_price = key_levels.get('current_price')
        nearest_support = key_levels.get('nearest_support')
        nearest_resistance = key_levels.get('nearest_resistance')
        
        recommendation = "HOLD"
        confidence = 50
        reasoning = []
        
        if price_location == "AT_SUPPORT":
            if nearest_support and current_price:
                support_strength = self.calculate_pivot_strength(df, nearest_support, 'support')
                if support_strength > 0.7:
                    recommendation = "BUY"
                    confidence = int(support_strength * 85)
                    reasoning.append(f"Strong support at {nearest_support:.2f}")
                else:
                    recommendation = "WATCH"
                    confidence = 60
                    reasoning.append(f"Weak support, watch for breakdown")
        
        elif price_location == "AT_RESISTANCE":
            if nearest_resistance and current_price:
                resistance_strength = self.calculate_pivot_strength(df, nearest_resistance, 'resistance')
                if resistance_strength > 0.7:
                    recommendation = "SELL"
                    confidence = int(resistance_strength * 85)
                    reasoning.append(f"Strong resistance at {nearest_resistance:.2f}")
                else:
                    recommendation = "WATCH"
                    confidence = 60
                    reasoning.append(f"Weak resistance, watch for breakout")
        
        elif price_location == "MID_RANGE":
            recommendation = "RANGE_TRADE"
            confidence = 65
            reasoning.append(f"Price in range: {nearest_support:.2f} - {nearest_resistance:.2f}")
        
        elif price_location == "BREAKOUT_ZONE":
            recommendation = "BREAKOUT_WATCH"
            confidence = 55
            reasoning.append(f"Price in breakout zone, watch for direction")
        
        return {
            'recommendation': recommendation,
            'confidence': confidence,
            'reasoning': reasoning,
            'price_location': price_location,
            'current_price': current_price,
            'nearest_support': nearest_support,
            'nearest_resistance': nearest_resistance,
            'timestamp': datetime.now()
        }