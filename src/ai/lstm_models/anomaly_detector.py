import torch
import torch.nn as nn
import torch.optim as optim
import numpy as np
import pandas as pd
from datetime import datetime
import math
import random

# -*- coding: utf-8 -*-
# 📁 src/ai/lstm_models/anomaly_detector.py

class LSTMANOMALYDetector:
    """
    Anomaly detection and breakout prediction for LSTM.
    """
    
    def __init__(self, lstm_model, threshold_std=3.0):
        self.lstm_model = lstm_model
        self.threshold_std = threshold_std
        self.prediction_errors = []
        self.max_error_history = 1000
        
        # Pattern database for anomalies
        self.anomaly_patterns = {
            'FLASH_CRASH': {
                'characteristics': 'Rapid drop >5% in minutes',
                'recovery_pattern': 'V-shaped if fundamental strong',
                'trading_action': 'Buy puts immediately, exit in 15 mins'
            },
            'SHORT_SQUEEZE': {
                'characteristics': 'Rapid rise on high volume, high OI',
                'trigger': 'Positive news + high short interest',
                'trading_action': 'Buy calls, ride momentum'
            },
            'GAP_OPENING': {
                'characteristics': 'Price jumps from previous close',
                'types': ['Breakaway', 'Runaway', 'Exhaustion'],
                'trading_action': 'Trade in gap direction with stop'
            },
            'VOLATILITY_EXPANSION': {
                'characteristics': 'IV spikes >50% in single day',
                'causes': ['Earnings', 'Fed', 'Geopolitical'],
                'trading_action': 'Sell volatility after event'
            }
        }
    
    def detect_anomaly(self, current_prediction, actual_price, historical_prices):
        """
        Detect if current move is anomalous.
        """
        # Calculate prediction error
        error = abs(current_prediction - actual_price) / actual_price
        self.prediction_errors.append(error)
        
        # Maintain history size
        if len(self.prediction_errors) > self.max_error_history:
            self.prediction_errors.pop(0)
        
        # Calculate if error is anomalous
        if len(self.prediction_errors) >= 20:
            error_mean = np.mean(self.prediction_errors[-20:])
            error_std = np.std(self.prediction_errors[-20:])
            
            z_score = (error - error_mean) / error_std if error_std > 0 else 0
            
            # Check for anomaly
            is_anomaly = abs(z_score) > self.threshold_std
            
            # Determine anomaly type
            anomaly_type = self._classify_anomaly(
                current_prediction, actual_price, historical_prices, z_score
            )
            
            return {
                'is_anomaly': is_anomaly,
                'z_score': z_score,
                'anomaly_type': anomaly_type,
                'error_magnitude': error,
                'suggested_action': self._get_anomaly_action(anomaly_type),
                'confidence': min(1.0, abs(z_score) / self.threshold_std)
            }
        
        return {'is_anomaly': False, 'z_score': 0}
    
    def _classify_anomaly(self, prediction, actual, historical, z_score):
        """
        Classify the type of anomaly.
        """
        # Calculate recent volatility
        recent_prices = historical[-20:]
        volatility = np.std(np.diff(recent_prices) / recent_prices[:-1])
        
        # Price movement characteristics
        price_move = actual - historical[-1]
        move_percent = abs(price_move) / historical[-1]
        
        # Volume spike (would need volume data)
        # volume_ratio = current_volume / avg_volume
        
        # Classification logic
        if z_score > 3.0:
            if price_move < 0 and move_percent > 0.03:  # >3% drop
                return 'FLASH_CRASH'
            elif price_move > 0 and move_percent > 0.03:  # >3% rise
                return 'SHORT_SQUEEZE'
            elif move_percent > 0.05:  # >5% move
                return 'MAJOR_BREAKOUT'
            else:
                return 'VOLATILITY_SPIKE'
        
        return 'MINOR_ANOMALY'
    
    def predict_breakout(self, price_data, volume_data, options_chain):
        """
        Predict impending breakout.
        """
        # Technical indicators for breakout prediction
        from pandas_ta import bbands, rsi, adx
        
        # Bollinger Band squeeze
        bb = bbands(price_data, length=20, std=2)
        bb_width = (bb['BBU_20_2.0'] - bb['BBL_20_2.0']) / bb['BBM_20_2.0']
        
        # RSI divergence
        rsi_val = rsi(price_data, length=14)
        
        # ADX for trend strength
        adx_val = adx(price_data.high, price_data.low, price_data.close)
        
        # Options chain signals (PCR, Max Pain)
        pcr = options_chain.get('put_call_ratio', 1.0)
        max_pain = options_chain.get('max_pain', 0)
        current_price = price_data.iloc[-1]
        
        # Breakout probability calculation
        breakout_probability = 0.5
        
        # Bollinger squeeze (low volatility precedes big move)
        if bb_width.iloc[-1] < bb_width.quantile(0.2):
            breakout_probability += 0.2
        
        # RSI extreme
        if rsi_val.iloc[-1] < 30:  # Oversold
            breakout_probability += 0.15
        elif rsi_val.iloc[-1] > 70:  # Overbought
            breakout_probability -= 0.1
        
        # Price near max pain (pinning effect)
        if abs(current_price - max_pain) / current_price < 0.01:
            breakout_probability -= 0.1  # Less likely to break from max pain
        
        # High PCR (bearish sentiment)
        if pcr > 1.5:
            breakout_probability += 0.1  # Higher chance of upside breakout
        
        return {
            'breakout_probability': min(0.95, max(0.05, breakout_probability)),
            'expected_direction': 'UP' if pcr > 1.2 else 'DOWN' if pcr < 0.8 else 'UNKNOWN',
            'trigger_levels': self._calculate_breakout_levels(price_data),
            'time_frame': 'IMMINENT' if bb_width.iloc[-1] < bb_width.quantile(0.1) else 'WITHIN_3_DAYS',
            'confidence': adx_val.iloc[-1, 0] / 100  # ADX strength as confidence
        }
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

def calculate_risk(self, capital, exposure):
        """
        Adaptive risk calculation.
        """
        import numpy as np
        base_risk = 0.02 * capital
        return round(base_risk * (1 + np.tanh(exposure / 100)), 2)
