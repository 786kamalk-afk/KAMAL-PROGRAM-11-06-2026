import torch
import torch.nn as nn
import torch.optim as optim
import numpy as np
import pandas as pd
from datetime import datetime
import math
import random

# -*- coding: utf-8 -*-
# 📁 src/ai/lstm_models/market_regime_detector.py

class MarketRegimeDetector:
    """
    Real-time market regime detection for LSTM context switching.
    """
    
    REGIMES = {
        'BULL_TREND': {
            'characteristics': 'Higher highs, higher lows',
            'lstm_adjustment': '+15% long bias',
            'options_strategy': 'Buy calls, sell puts',
            'risk_level': 'Medium'
        },
        'BEAR_TREND': {
            'characteristics': 'Lower highs, lower lows',
            'lstm_adjustment': '+15% short bias', 
            'options_strategy': 'Buy puts, sell calls',
            'risk_level': 'High'
        },
        'SIDEWAYS': {
            'characteristics': 'Range-bound, support/resistance',
            'lstm_adjustment': 'Mean reversion bias',
            'options_strategy': 'Straddles/Strangles',
            'risk_level': 'Low'
        },
        'HIGH_VOLATILITY': {
            'characteristics': 'VIX > 25, large daily ranges',
            'lstm_adjustment': 'Increase stop losses',
            'options_strategy': 'Credit spreads',
            'risk_level': 'Very High'
        },
        'LOW_VOLATILITY': {
            'characteristics': 'VIX < 15, small ranges',
            'lstm_adjustment': 'Reduce position size',
            'options_strategy': 'Debit spreads',
            'risk_level': 'Medium'
        }
    }
    
    def detect_regime(self, price_data, volume_data, vix, adv_dec_ratio):
        """
        Detect current market regime using multiple indicators.
        """
        regime_scores = {}
        
        # 1. Trend detection (50/200 EMA)
        ema_50 = price_data.ewm(span=50).mean().iloc[-1]
        ema_200 = price_data.ewm(span=200).mean().iloc[-1]
        
        if price_data.iloc[-1] > ema_50 > ema_200:
            regime_scores['BULL_TREND'] = 0.8
        elif price_data.iloc[-1] < ema_50 < ema_200:
            regime_scores['BEAR_TREND'] = 0.8
        
        # 2. Volatility regime
        daily_range = (price_data.max() - price_data.min()) / price_data.mean()
        if daily_range > 0.03:  # >3% daily range
            regime_scores['HIGH_VOLATILITY'] = 0.7
        elif daily_range < 0.01:  # <1% daily range
            regime_scores['LOW_VOLATILITY'] = 0.6
        
        # 3. Sideways detection (ADX < 25)
        from pandas_ta import adx
        adx_value = adx(price_data.high, price_data.low, price_data.close).iloc[-1, 0]
        if adx_value < 25:
            regime_scores['SIDEWAYS'] = 0.75
        
        # Determine dominant regime
        if regime_scores:
            dominant_regime = max(regime_scores, key=regime_scores.get)
            confidence = regime_scores[dominant_regime]
        else:
            dominant_regime = 'NEUTRAL'
            confidence = 0.5
        
        return {
            'regime': dominant_regime,
            'confidence': confidence,
            'all_scores': regime_scores,
            'lstm_adjustment_factor': self.REGIMES.get(dominant_regime, {}).get('lstm_adjustment', '1.0'),
            'recommended_strategy': self.REGIMES.get(dominant_regime, {}).get('options_strategy', 'Neutral')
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
