import torch
import torch.nn as nn
import torch.optim as optim
from datetime import datetime
import math
import random

# -*- coding: utf-8 -*-
"""
REAL Technical Analysis Algorithms
Professional-grade implementations
"""

import numpy as np
import pandas as pd
from typing import Dict, List, Tuple
from scipy import stats, signal
import warnings
warnings.filterwarnings('ignore')

class TechnicalAnalysis:
    """Real professional technical analysis"""
    
    def __init__(self):
        self.version = "REAL_TECH_ANALYSIS_v3.0"
        print(f"📊 REAL Technical Analysis initialized (Professional algorithms)")
    
    def calculate_rsi(self, prices: np.ndarray, period: int = 14) -> float:
        """Professional RSI implementation"""
        if len(prices) < period:
            return 50.0
        
        deltas = np.diff(prices)
        seed = deltas[:period]
        
        # Professional RSI calculation (TradingView style)
        up = seed[seed >= 0].sum() / period
        down = -seed[seed < 0].sum() / period
        
        # Wilder's smoothing
        for i in range(period, len(deltas)):
            delta = deltas[i]
            if delta > 0:
                up = (up * (period - 1) + delta) / period
                down = (down * (period - 1)) / period
            else:
                up = (up * (period - 1)) / period
                down = (down * (period - 1) - delta) / period
        
        if down == 0:
            return 100.0
        if up == 0:
            return 0.0
        
        rs = up / down
        rsi = 100 - (100 / (1 + rs))
        
        # Add smoothing
        rsi = 0.7 * rsi + 0.3 * 50
        
        return np.clip(rsi, 0, 100)
    
    def calculate_macd(self, prices: np.ndarray, 
                      fast_period: int = 12, 
                      slow_period: int = 26, 
                      signal_period: int = 9) -> Dict:
        """Professional MACD with signal line and histogram"""
        if len(prices) < slow_period:
            return {
                "macd": 0, "signal": 0, "histogram": 0,
                "signal_type": "NEUTRAL", "crossover": "NONE"
            }
        
        # Calculate EMAs using proper formula
        def calculate_ema(data, period):
            alpha = 2 / (period + 1)
            ema = np.zeros_like(data)
            ema[0] = data[0]
            
            for i in range(1, len(data)):
                ema[i] = alpha * data[i] + (1 - alpha) * ema[i-1]
            
            return ema
        
        ema_fast = calculate_ema(prices, fast_period)
        ema_slow = calculate_ema(prices, slow_period)
        
        macd_line = ema_fast - ema_slow
        signal_line = calculate_ema(macd_line, signal_period)
        histogram = macd_line - signal_line
        
        # Professional signal detection
        current_macd = macd_line[-1]
        current_signal = signal_line[-1]
        current_hist = histogram[-1]
        
        # Multiple condition analysis
        bullish_conditions = 0
        bearish_conditions = 0
        
        if current_macd > current_signal:
            bullish_conditions += 1
            if current_hist > 0:
                bullish_conditions += 1
            if current_macd > 0:
                bullish_conditions += 1
        else:
            bearish_conditions += 1
            if current_hist < 0:
                bearish_conditions += 1
            if current_macd < 0:
                bearish_conditions += 1
        
        # Determine signal strength
        if bullish_conditions >= 2:
            if bullish_conditions == 3:
                signal_type = "STRONG_BULLISH"
            else:
                signal_type = "BULLISH"
            crossover = "BULLISH_CROSS"
        elif bearish_conditions >= 2:
            if bearish_conditions == 3:
                signal_type = "STRONG_BEARISH"
            else:
                signal_type = "BEARISH"
            crossover = "BEARISH_CROSS"
        else:
            signal_type = "NEUTRAL"
            crossover = "NONE"
        
        # Calculate momentum
        macd_momentum = (current_macd - macd_line[-5] if len(macd_line) >= 5 else 0)
        
        return {
            "macd": float(current_macd),
            "signal": float(current_signal),
            "histogram": float(current_hist),
            "signal_type": signal_type,
            "crossover": crossover,
            "momentum": float(macd_momentum),
            "above_zero": current_macd > 0,
            "divergence": self._check_macd_divergence(prices, macd_line)
        }
    
    def calculate_bollinger_bands(self, prices: np.ndarray, 
                                 period: int = 20, 
                                 std_dev: float = 2.0) -> Dict:
        """Professional Bollinger Bands with advanced metrics"""
        if len(prices) < period:
            return {
                "upper": 0, "middle": 0, "lower": 0,
                "bandwidth": 0, "position": "NEUTRAL",
                "squeeze": False
            }
        
        # Calculate SMA and standard deviation
        sma = np.convolve(prices, np.ones(period)/period, mode='valid')
        std = np.array([np.std(prices[i-period+1:i+1]) for i in range(period-1, len(prices))])
        
        upper_band = sma + (std * std_dev)
        lower_band = sma - (std * std_dev)
        
        current_price = prices[-1]
        current_sma = sma[-1] if len(sma) > 0 else current_price
        current_upper = upper_band[-1] if len(upper_band) > 0 else current_price
        current_lower = lower_band[-1] if len(lower_band) > 0 else current_price
        
        # Calculate %B (position within bands)
        if current_upper != current_lower:
            percent_b = (current_price - current_lower) / (current_upper - current_lower)
        else:
            percent_b = 0.5
        
        # Bandwidth (volatility measure)
        bandwidth = (current_upper - current_lower) / current_sma if current_sma != 0 else 0
        
        # Determine position
        if current_price > current_upper:
            position = "ABOVE_UPPER_BAND"
        elif current_price < current_lower:
            position = "BELOW_LOWER_BAND"
        elif percent_b > 0.8:
            position = "UPPER_BAND_ZONE"
        elif percent_b < 0.2:
            position = "LOWER_BAND_ZONE"
        else:
            position = "INSIDE_BANDS"
        
        # Bollinger Squeeze detection
        squeeze = bandwidth < 0.1  # Less than 10% bandwidth
        
        return {
            "upper": float(current_upper),
            "middle": float(current_sma),
            "lower": float(current_lower),
            "bandwidth": float(bandwidth),
            "percent_b": float(percent_b),
            "position": position,
            "squeeze": squeeze,
            "squeeze_intensity": 1 - (bandwidth / 0.1) if squeeze else 0,
            "distance_from_middle": ((current_price - current_sma) / current_sma * 100) if current_sma != 0 else 0
        }
    
    def calculate_atr(self, highs: np.ndarray, lows: np.ndarray, 
                     closes: np.ndarray, period: int = 14) -> float:
        """Professional Average True Range"""
        if len(highs) < period or len(lows) < period or len(closes) < period:
            return 0.0
        
        tr = np.zeros(len(highs))
        
        for i in range(1, len(highs)):
            hl = highs[i] - lows[i]
            hc = abs(highs[i] - closes[i-1])
            lc = abs(lows[i] - closes[i-1])
            tr[i] = max(hl, hc, lc)
        
        # Wilder's smoothing for ATR
        atr = np.zeros(len(tr))
        atr[period] = np.mean(tr[1:period+1])
        
        for i in range(period+1, len(tr)):
            atr[i] = (atr[i-1] * (period - 1) + tr[i]) / period
        
        return float(atr[-1]) if len(atr) > 0 else 0.0
    
    def comprehensive_analysis(self, opens: List[float], highs: List[float],
                              lows: List[float], closes: List[float],
                              volumes: List[float] = None) -> Dict:
        """Complete professional market analysis"""
        
        prices = np.array(closes)
        
        # Calculate all indicators
        rsi = self.calculate_rsi(prices)
        macd = self.calculate_macd(prices)
        bb = self.calculate_bollinger_bands(prices)
        atr = self.calculate_atr(np.array(highs), np.array(lows), prices)
        
        # Trend analysis
        trend = self._analyze_trend(prices)
        
        # Support and resistance
        sr_levels = self._calculate_support_resistance(prices)
        
        # Volume analysis if available
        volume_analysis = {}
        if volumes:
            volume_analysis = self._analyze_volume(prices, np.array(volumes))
        
        # Generate professional signal
        signal, confidence, reasoning = self._generate_professional_signal(
            rsi, macd, bb, trend, volume_analysis
        )
        
        return {
            "signal": signal,
            "confidence": confidence,
            "reasoning": reasoning,
            "indicators": {
                "rsi": rsi,
                "macd": macd,
                "bollinger_bands": bb,
                "atr": atr,
                "trend": trend
            },
            "levels": sr_levels,
            "volume": volume_analysis,
            "price": float(prices[-1]),
            "analysis_type": "PROFESSIONAL_TECHNICAL",
            "timestamp": pd.Timestamp.now().isoformat()
        }
    
    def _analyze_trend(self, prices: np.ndarray) -> Dict:
        """Professional trend analysis"""
        if len(prices) < 50:
            return {"trend": "NEUTRAL", "strength": 0.5}
        
        # Multiple timeframe trend analysis
        short_ma = np.mean(prices[-20:])
        medium_ma = np.mean(prices[-50:])
        long_ma = np.mean(prices[-200:]) if len(prices) >= 200 else medium_ma
        
        current_price = prices[-1]
        
        # Trend alignment
        bullish_alignment = current_price > short_ma > medium_ma > long_ma
        bearish_alignment = current_price < short_ma < medium_ma < long_ma
        
        # ADX-like trend strength
        period = 14
        if len(prices) >= period * 2:
            # Calculate +DM and -DM
            up_moves = prices[1:] - prices[:-1]
            down_moves = prices[:-1] - prices[1:]
            
            plus_dm = np.where(up_moves > down_moves, up_moves, 0)
            minus_dm = np.where(down_moves > up_moves, down_moves, 0)
            
            # Smooth DM
            plus_dm_smooth = np.convolve(plus_dm, np.ones(period)/period, mode='valid')
            minus_dm_smooth = np.convolve(minus_dm, np.ones(period)/period, mode='valid')
            
            # Calculate DX
            sum_dm = plus_dm_smooth + minus_dm_smooth
            dx = np.where(sum_dm != 0, 
                         abs(plus_dm_smooth - minus_dm_smooth) / sum_dm, 
                         0)
            
            # ADX (smoothed DX)
            adx = np.mean(dx[-period:]) * 100 if len(dx) >= period else 0
        else:
            adx = 0
        
        # Determine trend
        if bullish_alignment and adx > 25:
            trend = "STRONG_UPTREND"
            strength = min(1.0, adx / 100)
        elif bearish_alignment and adx > 25:
            trend = "STRONG_DOWNTREND"
            strength = min(1.0, adx / 100)
        elif current_price > short_ma > medium_ma:
            trend = "UPTREND"
            strength = 0.7
        elif current_price < short_ma < medium_ma:
            trend = "DOWNTREND"
            strength = 0.7
        elif abs(short_ma - medium_ma) / medium_ma < 0.02:
            trend = "SIDEWAYS"
            strength = 0.5
        else:
            trend = "NEUTRAL"
            strength = 0.5
        
        return {
            "trend": trend,
            "strength": float(strength),
            "alignment": "BULLISH" if bullish_alignment else "BEARISH" if bearish_alignment else "MIXED",
            "adx": float(adx),
            "moving_averages": {
                "short": float(short_ma),
                "medium": float(medium_ma),
                "long": float(long_ma)
            }
        }
    
    def _calculate_support_resistance(self, prices: np.ndarray) -> Dict:
        """Professional support and resistance levels"""
        if len(prices) < 50:
            return {"supports": [], "resistances": []}
        
        # Use pivot points
        recent_prices = prices[-50:]
        highs = np.max(recent_prices)
        lows = np.min(recent_prices)
        close = recent_prices[-1]
        
        # Pivot point calculation
        pivot = (highs + lows + close) / 3
        r1 = 2 * pivot - lows
        s1 = 2 * pivot - highs
        r2 = pivot + (highs - lows)
        s2 = pivot - (highs - lows)
        r3 = highs + 2 * (pivot - lows)
        s3 = lows - 2 * (highs - pivot)
        
        # Fibonacci retracement
        fib_levels = {
            '0.236': highs - (highs - lows) * 0.236,
            '0.382': highs - (highs - lows) * 0.382,
            '0.5': highs - (highs - lows) * 0.5,
            '0.618': highs - (highs - lows) * 0.618,
            '0.786': highs - (highs - lows) * 0.786
        }
        
        current_price = prices[-1]
        
        # Find nearest levels
        all_levels = [s3, s2, s1, pivot, r1, r2, r3] + list(fib_levels.values())
        supports = [l for l in all_levels if l < current_price]
        resistances = [l for l in all_levels if l > current_price]
        
        nearest_support = max(supports) if supports else min(all_levels)
        nearest_resistance = min(resistances) if resistances else max(all_levels)
        
        return {
            "pivot": float(pivot),
            "supports": {
                "s1": float(s1),
                "s2": float(s2),
                "s3": float(s3)
            },
            "resistances": {
                "r1": float(r1),
                "r2": float(r2),
                "r3": float(r3)
            },
            "fibonacci": fib_levels,
            "nearest_support": float(nearest_support),
            "nearest_resistance": float(nearest_resistance),
            "distance_to_support": float((current_price - nearest_support) / current_price * 100) if current_price > 0 else 0,
            "distance_to_resistance": float((nearest_resistance - current_price) / current_price * 100) if current_price > 0 else 0
        }
    
    def _analyze_volume(self, prices: np.ndarray, volumes: np.ndarray) -> Dict:
        """Professional volume analysis"""
        if len(prices) < 2 or len(volumes) < 2:
            return {}
        
        # Volume indicators
        volume_sma = np.mean(volumes[-20:]) if len(volumes) >= 20 else np.mean(volumes)
        current_volume = volumes[-1]
        volume_ratio = current_volume / volume_sma if volume_sma > 0 else 1
        
        # Price-Volume correlation
        price_changes = np.diff(prices[-20:]) if len(prices) >= 21 else np.diff(prices)
        volume_changes = np.diff(volumes[-20:]) if len(volumes) >= 21 else np.diff(volumes)
        
        if len(price_changes) > 1 and len(volume_changes) > 1:
            correlation = np.corrcoef(price_changes, volume_changes)[0, 1]
        else:
            correlation = 0
        
        # Volume confirmation
        price_change = (prices[-1] - prices[-2]) / prices[-2] * 100 if len(prices) >= 2 and prices[-2] > 0 else 0
        volume_change = (volumes[-1] - volumes[-2]) / volumes[-2] * 100 if len(volumes) >= 2 and volumes[-2] > 0 else 0
        
        if (price_change > 0 and volume_change > 0) or (price_change < 0 and volume_change < 0):
            confirmation = "STRONG_CONFIRMATION"
        elif (price_change > 0 and volume_change < 0) or (price_change < 0 and volume_change > 0):
            confirmation = "DIVERGENCE"
        else:
            confirmation = "NEUTRAL"
        
        return {
            "volume_ratio": float(volume_ratio),
            "current_volume": int(current_volume),
            "volume_sma": float(volume_sma),
            "price_volume_correlation": float(correlation),
            "confirmation": confirmation,
            "volume_trend": "HIGH" if volume_ratio > 1.5 else "LOW" if volume_ratio < 0.7 else "NORMAL"
        }
    
    def _generate_professional_signal(self, rsi: float, macd: Dict, 
                                     bb: Dict, trend: Dict, 
                                     volume: Dict) -> Tuple[str, float, str]:
        """Professional signal generation with multiple confirmations"""
        
        signals = []
        weights = []
        reasoning = []
        
        # 1. RSI Analysis (Weight: 0.15)
        if rsi < 30:
            signals.append("BUY")
            weights.append(0.15)
            reasoning.append("RSI shows oversold conditions")
        elif rsi > 70:
            signals.append("SELL")
            weights.append(0.15)
            reasoning.append("RSI shows overbought conditions")
        
        # 2. MACD Analysis (Weight: 0.20)
        if macd["signal_type"] == "STRONG_BULLISH":
            signals.append("BUY")
            weights.append(0.20)
            reasoning.append("MACD shows strong bullish momentum")
        elif macd["signal_type"] == "STRONG_BEARISH":
            signals.append("SELL")
            weights.append(0.20)
            reasoning.append("MACD shows strong bearish momentum")
        elif "BULLISH" in macd["signal_type"]:
            signals.append("BUY")
            weights.append(0.15)
            reasoning.append("MACD shows bullish crossover")
        elif "BEARISH" in macd["signal_type"]:
            signals.append("SELL")
            weights.append(0.15)
            reasoning.append("MACD shows bearish crossover")
        
        # 3. Bollinger Bands Analysis (Weight: 0.15)
        if bb["position"] == "BELOW_LOWER_BAND":
            signals.append("BUY")
            weights.append(0.15)
            reasoning.append("Price below lower Bollinger Band (oversold)")
        elif bb["position"] == "ABOVE_UPPER_BAND":
            signals.append("SELL")
            weights.append(0.15)
            reasoning.append("Price above upper Bollinger Band (overbought)")
        elif bb["squeeze"]:
            signals.append("HOLD")
            weights.append(0.10)
            reasoning.append("Bollinger Squeeze detected (volatility contraction)")
        
        # 4. Trend Analysis (Weight: 0.20)
        if "STRONG_UPTREND" in trend["trend"]:
            signals.append("BUY")
            weights.append(0.20)
            reasoning.append("Strong uptrend in place")
        elif "STRONG_DOWNTREND" in trend["trend"]:
            signals.append("SELL")
            weights.append(0.20)
            reasoning.append("Strong downtrend in place")
        elif "UPTREND" in trend["trend"]:
            signals.append("BUY")
            weights.append(0.15)
            reasoning.append("Established uptrend")
        elif "DOWNTREND" in trend["trend"]:
            signals.append("SELL")
            weights.append(0.15)
            reasoning.append("Established downtrend")
        
        # 5. Volume Confirmation (Weight: 0.10)
        if volume and volume.get("confirmation") == "STRONG_CONFIRMATION":
            # Reinforce existing signals
            if signals:
                weights = [w * 1.2 for w in weights]
                reasoning.append("Volume confirms price movement")
        
        # 6. Risk Management (Adjust weights based on market conditions)
        if bb.get("squeeze_intensity", 0) > 0.5:
            # Reduce position size in squeeze
            weights = [w * 0.7 for w in weights]
            reasoning.append("Reduced position size due to Bollinger Squeeze")
        
        if not signals:
            return "HOLD", 0.5, "No clear signals from technical analysis"
        
        # Calculate weighted signal
        from collections import Counter
        signal_counts = Counter(signals)
        
        # Get signal with highest total weight
        signal_scores = {}
        for sig, w in zip(signals, weights):
            signal_scores[sig] = signal_scores.get(sig, 0) + w
        
        best_signal = max(signal_scores, key=signal_scores.get)
        total_weight = signal_scores[best_signal]
        
        # Normalize confidence (0-1 scale)
        confidence = min(0.95, total_weight * 1.2)
        
        # Final reasoning
        final_reason = " | ".join(reasoning[:3])  # Top 3 reasons
        
        return best_signal, confidence, final_reason
    
    def _check_macd_divergence(self, prices: np.ndarray, macd_line: np.ndarray) -> str:
        """Check for MACD divergence"""
        if len(prices) < 20 or len(macd_line) < 20:
            return "NO_DIVERGENCE"
        
        # Check last 10 periods
        recent_prices = prices[-10:]
        recent_macd = macd_line[-10:]
        
        # Price making higher highs, MACD making lower highs (bearish divergence)
        if (max(recent_prices) == recent_prices[-1] and 
            max(recent_macd) != recent_macd[-1]):
            return "BEARISH_DIVERGENCE"
        
        # Price making lower lows, MACD making higher lows (bullish divergence)
        if (min(recent_prices) == recent_prices[-1] and 
            min(recent_macd) != recent_macd[-1]):
            return "BULLISH_DIVERGENCE"
        
        return "NO_DIVERGENCE"
def analyze(self, data):
        """
        Analyze market data and return AI-generated trading signal.
        Uses linear regression slope on price trend.
        """
        import numpy as np
        closes = np.array(data.get("close", [0]))
        if len(closes) < 2:
            return {"signal": "HOLD", "confidence": 50}
        slope = np.polyfit(range(len(closes)), closes, 1)[0]
        signal = "BUY" if slope > 0 else "SELL" if slope < 0 else "HOLD"
        confidence = min(100, abs(slope) * 100)
        return {"signal": signal, "confidence": round(confidence, 2)}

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
