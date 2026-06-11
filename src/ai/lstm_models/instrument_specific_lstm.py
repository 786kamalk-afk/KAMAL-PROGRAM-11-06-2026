import torch
import torch.nn as nn
import torch.optim as optim
import math
import random

# -*- coding: utf-8 -*-
"""
Instrument-specific LSTM model wrappers
"""
import pandas as pd
import numpy as np
from typing import Dict, List, Optional, Any
import logging
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)

class InstrumentSpecificLSTM:
    """Orchestrator for instrument-specific LSTM models"""
    
    def __init__(self):
        # Import all LSTM models
        from src\1 import EquityLSTM
        from src\1 import CommodityLSTM
        from src\1 import OptionsLSTM
        from src\1 import IndexLSTM
        from src\1 import MultiTimeframeLSTM
        
        self.models = {
            'equity': EquityLSTM(),
            'commodity': CommodityLSTM(),
            'options': OptionsLSTM(),
            'index': IndexLSTM(),
            'multi_timeframe': MultiTimeframeLSTM()
        }
        
        # Feature engineering for different instruments
        self.feature_engines = {
            'equity': self._engineer_equity_features,
            'commodity': self._engineer_commodity_features,
            'options': self._engineer_options_features,
            'index': self._engineer_index_features
        }
    
    def predict_for_instrument(self,
                              symbol: str,
                              market_data: pd.DataFrame,
                              instrument_type: str) -> Dict[str, Any]:
        """
        Get prediction from appropriate LSTM model for instrument
        """
        # Engineer instrument-specific features
        features = self.feature_engines.get(instrument_type, 
                                          self._engineer_equity_features)(market_data)
        
        # Select appropriate model
        if instrument_type == 'options':
            model = self.models['options']
        elif instrument_type == 'commodity':
            model = self.models['commodity']
        elif instrument_type == 'index':
            model = self.models['index']
        elif instrument_type == 'multi_timeframe':
            model = self.models['multi_timeframe']
        else:
            model = self.models['equity']
        
        # Get prediction
        prediction = model.predict(features)
        
        # Add instrument-specific metadata
        prediction['instrument_type'] = instrument_type
        prediction['symbol'] = symbol
        
        # Adjust confidence based on instrument characteristics
        prediction['confidence'] = self._adjust_confidence(
            prediction['confidence'], instrument_type, market_data
        )
        
        return prediction
    
    def _engineer_equity_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """Engineer features for equity"""
        features = df.copy()
        
        # Price-based features
        features['returns'] = df['close'].pct_change()
        features['log_returns'] = np.log(df['close'] / df['close'].shift(1))
        
        # Volume features
        features['volume_ratio'] = df['volume'] / df['volume'].rolling(20).mean()
        features['volume_price_trend'] = df['volume'] * df['close'].pct_change()
        
        # Technical indicators
        features['rsi'] = self._calculate_rsi(df['close'])
        features['macd'] = self._calculate_macd(df['close'])
        
        # Moving averages
        for window in [5, 10, 20, 50, 200]:
            features[f'sma_{window}'] = df['close'].rolling(window).mean()
            features[f'ema_{window}'] = df['close'].ewm(span=window).mean()
        
        # Volatility
        features['volatility_20'] = df['close'].pct_change().rolling(20).std()
        
        return features.dropna()
    
    def _engineer_commodity_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """Engineer features for commodities"""
        features = self._engineer_equity_features(df)
        
        # Commodity-specific features
        features['seasonality_factor'] = self._calculate_seasonality(df.index)
        features['inventory_factor'] = self._estimate_inventory_factor(df)
        features['carry_factor'] = self._calculate_carry_factor(df)
        
        # Higher weight on momentum for commodities
        features['momentum_30'] = df['close'] / df['close'].shift(30) - 1
        features['momentum_60'] = df['close'] / df['close'].shift(60) - 1
        
        return features
    
    def _engineer_options_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """Engineer features for options"""
        features = df.copy()
        
        # Implied volatility features
        if 'iv' in df.columns:
            features['iv_rank'] = df['iv'].rank(pct=True)
            features['iv_change'] = df['iv'].pct_change()
            features['iv_smile'] = self._calculate_iv_smile(df)
        
        # Greeks features
        greek_cols = ['delta', 'gamma', 'theta', 'vega', 'rho']
        for col in greek_cols:
            if col in df.columns:
                features[f'{col}_change'] = df[col].pct_change()
        
        # Moneyness feature
        if 'strike' in df.columns and 'underlying_price' in df.columns:
            features['moneyness'] = df['strike'] / df['underlying_price']
            features['distance_to_strike_pct'] = abs(features['moneyness'] - 1) * 100
        
        # Time decay features
        if 'days_to_expiry' in df.columns:
            features['theta_decay'] = 1 / np.sqrt(df['days_to_expiry'])
            features['time_value'] = df['close'] - df.get('intrinsic_value', 0)
        
        return features
    
    def _engineer_index_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """Engineer features for indices"""
        features = self._engineer_equity_features(df)
        
        # Index-specific features
        features['advance_decline'] = self._calculate_advance_decline(df)
        features['market_breadth'] = self._calculate_market_breadth(df)
        features['sector_rotation'] = self._calculate_sector_rotation(df)
        
        # Volatility index relationship (if available)
        if 'vix' in df.columns:
            features['vix_spread'] = df['close'].pct_change() - df['vix'].pct_change()
        
        return features
    
    def _calculate_seasonality(self, dates: pd.DatetimeIndex) -> pd.Series:
        """Calculate seasonality factor based on dates"""
        # Simple monthly seasonality
        month_seasonality = {
            1: 1.02, 2: 1.01, 3: 1.00, 4: 1.01,
            5: 0.99, 6: 0.98, 7: 0.99, 8: 1.00,
            9: 1.01, 10: 1.02, 11: 1.03, 12: 1.02
        }
        
        return pd.Series([month_seasonality[d.month] for d in dates], index=dates)
    
    def _estimate_inventory_factor(self, df: pd.DataFrame) -> pd.Series:
        """Estimate inventory factor for commodities"""
        # Simplified: price vs moving average ratio
        return df['close'] / df['close'].rolling(50).mean()
    
    def _calculate_carry_factor(self, df: pd.DataFrame) -> pd.Series:
        """Calculate carry factor (forward curve)"""
        # Simplified: momentum-based carry estimate
        return df['close'].pct_change(5) - df['close'].pct_change(20)
    
    def _calculate_iv_smile(self, df: pd.DataFrame) -> pd.Series:
        """Calculate IV smile curvature"""
        if 'strike' in df.columns and 'underlying_price' in df.columns:
            moneyness = df['strike'] / df['underlying_price']
            # Simplified smile: higher IV for OTM options
            return np.where(moneyness < 0.95, 1.2, 
                           np.where(moneyness > 1.05, 1.2, 1.0))
        return pd.Series(1.0, index=df.index)
    
    def _calculate_advance_decline(self, df: pd.DataFrame) -> pd.Series:
        """Calculate advance-decline line (simplified)"""
        # For indices, use price action as proxy
        return df['close'].rolling(5).mean() / df['close'].rolling(20).mean()
    
    def _calculate_market_breadth(self, df: pd.DataFrame) -> pd.Series:
        """Calculate market breadth (simplified)"""
        # Use volume distribution as proxy
        return df['volume'] / df['volume'].rolling(20).mean()
    
    def _calculate_sector_rotation(self, df: pd.DataFrame) -> pd.Series:
        """Calculate sector rotation factor"""
        # Momentum difference as proxy
        return df['close'].pct_change(5) - df['close'].pct_change(20)
    
    def _calculate_rsi(self, prices: pd.Series, period: int = 14) -> pd.Series:
        """Calculate RSI"""
        delta = prices.diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
        rs = gain / loss
        return 100 - (100 / (1 + rs))
    
    def _calculate_macd(self, prices: pd.Series) -> pd.Series:
        """Calculate MACD"""
        exp1 = prices.ewm(span=12, adjust=False).mean()
        exp2 = prices.ewm(span=26, adjust=False).mean()
        return exp1 - exp2
    
    def _adjust_confidence(self,
                          base_confidence: float,
                          instrument_type: str,
                          market_data: pd.DataFrame) -> float:
        """Adjust confidence based on instrument characteristics"""
        
        adjustments = {
            'equity': 1.0,
            'commodity': 0.9,    # Lower confidence due to higher volatility
            'options': 0.8,      # Lower due to complexity
            'index': 1.1,        # Higher due to diversification
            'futures': 0.85,
            'currency': 0.95
        }
        
        multiplier = adjustments.get(instrument_type, 1.0)
        
        # Further adjust based on volatility
        volatility = market_data['close'].pct_change().std() * np.sqrt(252)
        if volatility > 0.3:  # High volatility
            multiplier *= 0.9
        elif volatility < 0.15:  # Low volatility
            multiplier *= 1.1
        
        return min(base_confidence * multiplier, 0.95)  # Cap at 95%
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
