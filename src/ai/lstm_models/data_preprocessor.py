import torch
import torch.nn as nn
import torch.optim as optim
import math
import random

# -*- coding: utf-8 -*-
"""
Smart data preprocessing and feature engineering for LSTM models.
"""

import numpy as np
import pandas as pd
from typing import Dict, List, Tuple, Optional, Union
from datetime import datetime, timedelta
import talib
from sklearn.preprocessing import StandardScaler, MinMaxScaler, RobustScaler
from sklearn.impute import SimpleImputer
import warnings
warnings.filterwarnings('ignore')

class SmartDataPreprocessor:
    """
    Intelligent data preprocessing with automatic feature engineering.
    """
    
    def __init__(self, config: Dict = None):
        self.config = config or self._default_config()
        self.scalers = {}
        self.imputers = {}
        self.feature_stats = {}
        
    def _default_config(self) -> Dict:
        """Default preprocessing configuration."""
        return {
            'scaling_method': 'standard',  # standard, minmax, robust
            'handle_missing': 'forward_fill',  # forward_fill, interpolation, drop
            'outlier_handling': 'clip',  # clip, remove, ignore
            'outlier_threshold': 3.0,  # Z-score threshold
            'feature_selection': True,
            'feature_importance_threshold': 0.01,
            'create_lag_features': True,
            'max_lags': 10,
            'create_rolling_features': True,
            'rolling_windows': [5, 10, 20, 50],
            'create_technical_indicators': True,
            'technical_indicators': [
                'sma', 'ema', 'rsi', 'macd', 'bollinger', 'stochastic',
                'atr', 'obv', 'adx', 'cci', 'mfi', 'williams_r'
            ],
            'create_calendar_features': True,
            'calendar_features': ['day_of_week', 'month', 'quarter', 'is_month_end'],
            'create_interaction_features': True,
            'create_polynomial_features': False,
            'polynomial_degree': 2,
            'target_transformation': None,  # log, boxcox, differencing
            'test_size': 0.2,
            'validation_size': 0.1,
            'random_state': 42
        }
    
    def preprocess_equity_data(
        self,
        price_data: pd.DataFrame,
        volume_data: pd.Series,
        fundamental_data: Optional[pd.DataFrame] = None
    ) -> Dict[str, np.ndarray]:
        """
        Preprocess equity data with feature engineering.
        """
        # 1. Handle missing values
        df_clean = self._handle_missing_values(price_data)
        
        # 2. Create base features
        features = self._create_base_features(df_clean, volume_data)
        
        # 3. Technical indicators
        if self.config['create_technical_indicators']:
            tech_features = self._create_technical_indicators(df_clean, volume_data)
            features = pd.concat([features, tech_features], axis=1)
        
        # 4. Calendar features
        if self.config['create_calendar_features']:
            calendar_features = self._create_calendar_features(df_clean.index)
            features = pd.concat([features, calendar_features], axis=1)
        
        # 5. Fundamental features if available
        if fundamental_data is not None:
            fund_features = self._process_fundamental_data(fundamental_data, df_clean.index)
            features = pd.concat([features, fund_features], axis=1)
        
        # 6. Lag features
        if self.config['create_lag_features']:
            lag_features = self._create_lag_features(features)
            features = pd.concat([features, lag_features], axis=1)
        
        # 7. Rolling features
        if self.config['create_rolling_features']:
            rolling_features = self._create_rolling_features(features)
            features = pd.concat([features, rolling_features], axis=1)
        
        # 8. Handle outliers
        features_clean = self._handle_outliers(features)
        
        # 9. Feature scaling
        features_scaled = self._scale_features(features_clean, 'equity')
        
        # 10. Feature selection
        if self.config['feature_selection']:
            features_selected = self._select_features(features_scaled, df_clean['close'])
        else:
            features_selected = features_scaled
        
        # 11. Create sequences for LSTM
        X, y = self._create_sequences(
            features_selected.values,
            df_clean['close'].values,
            sequence_length=60
        )
        
        # 12. Train-test split
        X_train, X_test, y_train, y_test = self._train_test_split(X, y)
        
        return {
            'X_train': X_train,
            'X_test': X_test,
            'y_train': y_train,
            'y_test': y_test,
            'feature_names': list(features_selected.columns),
            'scaler': self.scalers.get('equity'),
            'feature_importance': self.feature_stats.get('equity_importance', {})
        }
    
    def preprocess_options_data(
        self,
        underlying_price: pd.DataFrame,
        iv_surface: pd.DataFrame,
        greeks_data: pd.DataFrame,
        options_chain: pd.DataFrame
    ) -> Dict[str, np.ndarray]:
        """
        Preprocess options data with specialized features.
        """
        # 1. Combine all options data
        df_combined = self._combine_options_data(
            underlying_price, iv_surface, greeks_data, options_chain
        )
        
        # 2. Options-specific features
        features = self._create_options_features(df_combined)
        
        # 3. Time decay features
        time_features = self._create_time_decay_features(df_combined)
        features = pd.concat([features, time_features], axis=1)
        
        # 4. Volatility features
        vol_features = self._create_volatility_features(df_combined)
        features = pd.concat([features, vol_features], axis=1)
        
        # 5. Greeks-based features
        greeks_features = self._create_greeks_features(df_combined)
        features = pd.concat([features, greeks_features], axis=1)
        
        # 6. Skew and term structure
        skew_features = self._create_skew_features(df_combined)
        features = pd.concat([features, skew_features], axis=1)
        
        # 7. Clean and scale
        features_clean = self._handle_outliers(features)
        features_scaled = self._scale_features(features_clean, 'options')
        
        # 8. Multiple targets (IV, Greeks, Price)
        targets = self._create_options_targets(df_combined)
        
        # 9. Create sequences
        X, y_dict = self._create_multi_output_sequences(
            features_scaled.values,
            targets,
            sequence_length=20  # Shorter for options (more frequent data)
        )
        
        # 10. Split data
        splits = {}
        for target_name, y in y_dict.items():
            X_train, X_test, y_train, y_test = self._train_test_split(X, y)
            splits[target_name] = {
                'X_train': X_train, 'X_test': X_test,
                'y_train': y_train, 'y_test': y_test
            }
        
        return {
            'splits': splits,
            'feature_names': list(features_scaled.columns),
            'target_names': list(y_dict.keys()),
            'scaler': self.scalers.get('options'),
            'feature_importance': self.feature_stats.get('options_importance', {})
        }
    
    def preprocess_commodity_data(
        self,
        price_data: pd.DataFrame,
        volume_data: pd.Series,
        seasonal_data: pd.DataFrame,
        inventory_data: Optional[pd.DataFrame] = None
    ) -> Dict[str, np.ndarray]:
        """
        Preprocess commodity data with seasonality features.
        """
        # 1. Handle missing values
        df_clean = self._handle_missing_values(price_data)
        
        # 2. Base features
        features = self._create_base_features(df_clean, volume_data)
        
        # 3. Seasonality features
        seasonal_features = self._create_seasonality_features(
            seasonal_data, df_clean.index
        )
        features = pd.concat([features, seasonal_features], axis=1)
        
        # 4. Inventory features if available
        if inventory_data is not None:
            inventory_features = self._process_inventory_data(
                inventory_data, df_clean.index
            )
            features = pd.concat([features, inventory_features], axis=1)
        
        # 5. Spread features (for commodities)
        spread_features = self._create_spread_features(df_clean)
        features = pd.concat([features, spread_features], axis=1)
        
        # 6. Global correlation features
        global_features = self._create_global_features(df_clean)
        features = pd.concat([features, global_features], axis=1)
        
        # 7. Technical indicators
        tech_features = self._create_technical_indicators(df_clean, volume_data)
        features = pd.concat([features, tech_features], axis=1)
        
        # 8. Clean and scale
        features_clean = self._handle_outliers(features)
        features_scaled = self._scale_features(features_clean, 'commodity')
        
        # 9. Create sequences
        X, y = self._create_sequences(
            features_scaled.values,
            df_clean['close'].values,
            sequence_length=40
        )
        
        # 10. Split data
        X_train, X_test, y_train, y_test = self._train_test_split(X, y)
        
        return {
            'X_train': X_train,
            'X_test': X_test,
            'y_train': y_train,
            'y_test': y_test,
            'feature_names': list(features_scaled.columns),
            'scaler': self.scalers.get('commodity'),
            'feature_importance': self.feature_stats.get('commodity_importance', {}),
            'seasonality_strength': self._calculate_seasonality_strength(seasonal_features)
        }
    
    def _create_base_features(self, price_data: pd.DataFrame, volume_data: pd.Series) -> pd.DataFrame:
        """Create base price and volume features."""
        features = pd.DataFrame(index=price_data.index)
        
        # Price features
        features['open'] = price_data['open']
        features['high'] = price_data['high']
        features['low'] = price_data['low']
        features['close'] = price_data['close']
        
        # Returns
        features['returns'] = price_data['close'].pct_change()
        features['log_returns'] = np.log(price_data['close'] / price_data['close'].shift(1))
        
        # Price ratios
        features['high_low_ratio'] = price_data['high'] / price_data['low']
        features['close_open_ratio'] = price_data['close'] / price_data['open']
        
        # Volume features
        if volume_data is not None:
            features['volume'] = volume_data
            features['volume_ratio'] = volume_data / volume_data.rolling(20).mean()
            features['price_volume_correlation'] = (
                price_data['close'].rolling(20).corr(volume_data)
            )
        
        # Volatility
        features['daily_range'] = (price_data['high'] - price_data['low']) / price_data['close']
        features['true_range'] = self._calculate_true_range(price_data)
        features['volatility_20d'] = features['returns'].rolling(20).std()
        
        return features.dropna()
    
    def _create_technical_indicators(self, price_data: pd.DataFrame, volume_data: pd.Series) -> pd.DataFrame:
        """Create technical indicators."""
        features = pd.DataFrame(index=price_data.index)
        
        close = price_data['close'].values
        high = price_data['high'].values
        low = price_data['low'].values
        
        # Trend indicators
        features['sma_20'] = talib.SMA(close, timeperiod=20)
        features['sma_50'] = talib.SMA(close, timeperiod=50)
        features['sma_200'] = talib.SMA(close, timeperiod=200)
        features['ema_12'] = talib.EMA(close, timeperiod=12)
        features['ema_26'] = talib.EMA(close, timeperiod=26)
        
        # Momentum indicators
        features['rsi'] = talib.RSI(close, timeperiod=14)
        macd, macd_signal, macd_hist = talib.MACD(close)
        features['macd'] = macd
        features['macd_signal'] = macd_signal
        features['macd_hist'] = macd_hist
        
        # Volatility indicators
        upper, middle, lower = talib.BBANDS(close, timeperiod=20, nbdevup=2, nbdevdn=2)
        features['bb_upper'] = upper
        features['bb_middle'] = middle
        features['bb_lower'] = lower
        features['bb_width'] = (upper - lower) / middle
        
        features['atr'] = talib.ATR(high, low, close, timeperiod=14)
        
        # Volume indicators
        if volume_data is not None:
            volume = volume_data.values
            features['obv'] = talib.OBV(close, volume)
            features['mfi'] = talib.MFI(high, low, close, volume, timeperiod=14)
        
        # Other indicators
        features['adx'] = talib.ADX(high, low, close, timeperiod=14)
        features['cci'] = talib.CCI(high, low, close, timeperiod=14)
        features['williams_r'] = talib.WILLR(high, low, close, timeperiod=14)
        
        slowk, slowd = talib.STOCH(high, low, close)
        features['stochastic_k'] = slowk
        features['stochastic_d'] = slowd
        
        return features
    
    def _create_calendar_features(self, dates: pd.DatetimeIndex) -> pd.DataFrame:
        """Create calendar-based features."""
        features = pd.DataFrame(index=dates)
        
        features['day_of_week'] = dates.dayofweek
        features['day_of_month'] = dates.day
        features['week_of_year'] = dates.isocalendar().week
        features['month'] = dates.month
        features['quarter'] = dates.quarter
        features['year'] = dates.year
        
        # Special days
        features['is_month_start'] = dates.is_month_start.astype(int)
        features['is_month_end'] = dates.is_month_end.astype(int)
        features['is_quarter_start'] = dates.is_quarter_start.astype(int)
        features['is_quarter_end'] = dates.is_quarter_end.astype(int)
        features['is_year_start'] = dates.is_year_start.astype(int)
        features['is_year_end'] = dates.is_year_end.astype(int)
        
        # Indian market holidays would be added here
        # features['days_to_holiday'] = ...
        
        return features
    
    def _create_options_features(self, options_data: pd.DataFrame) -> pd.DataFrame:
        """Create options-specific features."""
        features = pd.DataFrame(index=options_data.index)
        
        # Moneyness
        if 'strike' in options_data.columns and 'underlying_price' in options_data.columns:
            features['moneyness'] = options_data['strike'] / options_data['underlying_price']
            features['abs_moneyness'] = abs(features['moneyness'] - 1)
        
        # Time decay
        if 'dte' in options_data.columns:
            features['dte'] = options_data['dte']
            features['sqrt_dte'] = np.sqrt(options_data['dte'])
            features['dte_reciprocal'] = 1 / (options_data['dte'] + 1e-6)
        
        # IV features
        if 'iv' in options_data.columns:
            features['iv'] = options_data['iv']
            features['iv_rank'] = self._calculate_iv_rank(options_data['iv'])
            features['iv_percentile'] = self._calculate_iv_percentile(options_data['iv'])
        
        # Greeks
        for greek in ['delta', 'gamma', 'theta', 'vega', 'rho']:
            if greek in options_data.columns:
                features[greek] = options_data[greek]
        
        # Volume and OI
        for col in ['volume', 'oi', 'oi_change', 'volume_oi_ratio']:
            if col in options_data.columns:
                features[col] = options_data[col]
        
        return features
    
    def _create_time_decay_features(self, options_data: pd.DataFrame) -> pd.DataFrame:
        """Create time decay features for options."""
        features = pd.DataFrame(index=options_data.index)
        
        if 'dte' in options_data.columns and 'iv' in options_data.columns:
            dte = options_data['dte']
            iv = options_data['iv']
            
            # Black-Scholes theta approximation
            features['theta_approx'] = (iv * options_data.get('underlying_price', 100)) / (16 * np.sqrt(dte/365))
            
            # Time decay acceleration
            features['theta_acceleration'] = self._calculate_theta_acceleration(dte)
            
            # Days to critical points
            features['days_to_7_dte'] = np.maximum(dte - 7, 0)
            features['days_to_3_dte'] = np.maximum(dte - 3, 0)
            features['days_to_1_dte'] = np.maximum(dte - 1, 0)
            
            # Weekend effect (Friday for weekly options)
            if 'day_of_week' in options_data.columns:
                features['weekend_effect'] = (options_data['day_of_week'] >= 4).astype(float)
        
        return features
    
    def _create_volatility_features(self, options_data: pd.DataFrame) -> pd.DataFrame:
        """Create volatility features."""
        features = pd.DataFrame(index=options_data.index)
        
        if 'iv' in options_data.columns:
            iv = options_data['iv']
            
            # IV statistics
            features['iv_mean_20'] = iv.rolling(20).mean()
            features['iv_std_20'] = iv.rolling(20).std()
            features['iv_zscore'] = (iv - features['iv_mean_20']) / (features['iv_std_20'] + 1e-6)
            
            # IV changes
            features['iv_change'] = iv.pct_change()
            features['iv_change_abs'] = iv.diff().abs()
            
            # IV regime
            features['iv_regime'] = pd.cut(
                iv,
                bins=[0, 0.2, 0.3, 0.5, 1.0],
                labels=['VERY_LOW', 'LOW', 'MEDIUM', 'HIGH']
            ).cat.codes
        
        # Historical volatility if available
        if 'hv_20' in options_data.columns:
            features['hv_20'] = options_data['hv_20']
            features['iv_hv_spread'] = options_data.get('iv', 0) - options_data['hv_20']
        
        return features
    
    def _create_seasonality_features(self, seasonal_data: pd.DataFrame, dates: pd.DatetimeIndex) -> pd.DataFrame:
        """Create seasonality features for commodities."""
        features = pd.DataFrame(index=dates)
        
        # Month-based seasonality
        features['month_sin'] = np.sin(2 * np.pi * dates.month / 12)
        features['month_cos'] = np.cos(2 * np.pi * dates.month / 12)
        
        # Day of year seasonality
        features['day_of_year_sin'] = np.sin(2 * np.pi * dates.dayofyear / 365)
        features['day_of_year_cos'] = np.cos(2 * np.pi * dates.dayofyear / 365)
        
        # Quarter effects
        features['quarter'] = dates.quarter
        
        # Add specific seasonal data if provided
        if seasonal_data is not None:
            for col in seasonal_data.columns:
                if col not in features.columns:
                    # Align seasonal data with dates
                    aligned = seasonal_data.reindex(dates, method='ffill')
                    features[col] = aligned[col]
        
        return features
    
    def _handle_missing_values(self, df: pd.DataFrame) -> pd.DataFrame:
        """Handle missing values based on configuration."""
        method = self.config['handle_missing']
        
        if method == 'forward_fill':
            return df.ffill().bfill()  # Forward fill, then backward fill
        elif method == 'interpolation':
            return df.interpolate(method='linear')
        elif method == 'drop':
            return df.dropna()
        else:
            # Use imputer
            if 'numeric' not in self.imputers:
                self.imputers['numeric'] = SimpleImputer(strategy='mean')
            
            numeric_cols = df.select_dtypes(include=[np.number]).columns
            if len(numeric_cols) > 0:
                df[numeric_cols] = self.imputers['numeric'].fit_transform(df[numeric_cols])
            
            return df
    
    def _handle_outliers(self, df: pd.DataFrame) -> pd.DataFrame:
        """Handle outliers based on configuration."""
        method = self.config['outlier_handling']
        threshold = self.config['outlier_threshold']
        
        if method == 'ignore':
            return df
        
        numeric_cols = df.select_dtypes(include=[np.number]).columns
        
        for col in numeric_cols:
            if method == 'clip':
                # Clip outliers to threshold
                z_scores = np.abs((df[col] - df[col].mean()) / (df[col].std() + 1e-6))
                df[col] = df[col].where(z_scores <= threshold, np.nan)
                df[col] = df[col].interpolate()  # Interpolate clipped values
            elif method == 'remove':
                # Remove rows with outliers
                z_scores = np.abs((df[col] - df[col].mean()) / (df[col].std() + 1e-6))
                df = df[z_scores <= threshold]
        
        return df
    
    def _scale_features(self, df: pd.DataFrame, asset_type: str) -> pd.DataFrame:
        """Scale features based on configuration."""
        method = self.config['scaling_method']
        numeric_cols = df.select_dtypes(include=[np.number]).columns
        
        if len(numeric_cols) == 0:
            return df
        
        # Initialize scaler if not exists
        if asset_type not in self.scalers:
            if method == 'standard':
                self.scalers[asset_type] = StandardScaler()
            elif method == 'minmax':
                self.scalers[asset_type] = MinMaxScaler()
            elif method == 'robust':
                self.scalers[asset_type] = RobustScaler()
            else:
                self.scalers[asset_type] = StandardScaler()
        
        # Scale features
        df_scaled = df.copy()
        df_scaled[numeric_cols] = self.scalers[asset_type].fit_transform(df[numeric_cols])
        
        return df_scaled
    
    def _select_features(self, X: pd.DataFrame, y: pd.Series) -> pd.DataFrame:
        """Select important features."""
        from sklearn.ensemble import RandomForestRegressor
        
        # Train Random Forest for feature importance
        rf = RandomForestRegressor(n_estimators=100, random_state=self.config['random_state'])
        rf.fit(X, y)
        
        # Get feature importances
        importances = rf.feature_importances_
        feature_importance = dict(zip(X.columns, importances))
        
        # Store for later use
        self.feature_stats['feature_importance'] = feature_importance
        
        # Select features above threshold
        threshold = self.config['feature_importance_threshold']
        selected_features = [
            feature for feature, importance in feature_importance.items()
            if importance >= threshold
        ]
        
        if len(selected_features) == 0:
            # If no features above threshold, take top 10
            selected_features = list(
                dict(sorted(feature_importance.items(), key=lambda x: x[1], reverse=True)[:10]).keys()
            )
        
        return X[selected_features]
    
    def _create_sequences(self, X: np.ndarray, y: np.ndarray, sequence_length: int) -> Tuple[np.ndarray, np.ndarray]:
        """Create sequences for LSTM."""
        X_seq, y_seq = [], []
        
        for i in range(len(X) - sequence_length):
            X_seq.append(X[i:i+sequence_length])
            y_seq.append(y[i+sequence_length])
        
        return np.array(X_seq), np.array(y_seq)
    
    def _create_multi_output_sequences(self, X: np.ndarray, y_dict: Dict[str, np.ndarray], sequence_length: int) -> Tuple[np.ndarray, Dict[str, np.ndarray]]:
        """Create sequences for multi-output LSTM."""
        X_seq = []
        y_seqs = {target_name: [] for target_name in y_dict.keys()}
        
        for i in range(len(X) - sequence_length):
            X_seq.append(X[i:i+sequence_length])
            
            for target_name, y in y_dict.items():
                y_seqs[target_name].append(y[i+sequence_length])
        
        # Convert to arrays
        X_seq_array = np.array(X_seq)
        y_arrays = {target_name: np.array(y_list) for target_name, y_list in y_seqs.items()}
        
        return X_seq_array, y_arrays
    
    def _train_test_split(self, X: np.ndarray, y: np.ndarray) -> Tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
        """Split data into train and test sets."""
        test_size = self.config['test_size']
        val_size = self.config['validation_size']
        random_state = self.config['random_state']
        
        # Calculate split indices
        total_size = len(X)
        test_split = int(total_size * (1 - test_size))
        val_split = int(test_split * (1 - val_size))
        
        # Shuffle indices
        indices = np.arange(total_size)
        np.random.seed(random_state)
        np.random.shuffle(indices)
        
        # Split
        train_indices = indices[:val_split]
        val_indices = indices[val_split:test_split]
        test_indices = indices[test_split:]
        
        return (
            X[train_indices], X[test_indices],
            y[train_indices], y[test_indices]
        )
    
    def _calculate_true_range(self, price_data: pd.DataFrame) -> pd.Series:
        """Calculate True Range."""
        high = price_data['high']
        low = price_data['low']
        close = price_data['close'].shift(1)
        
        tr1 = high - low
        tr2 = abs(high - close)
        tr3 = abs(low - close)
        
        true_range = pd.concat([tr1, tr2, tr3], axis=1).max(axis=1)
        return true_range
    
    def _calculate_iv_rank(self, iv_series: pd.Series) -> pd.Series:
        """Calculate IV Rank (0-100)."""
        rolling_window = 252  # 1 year of trading days
        
        iv_min = iv_series.rolling(rolling_window).min()
        iv_max = iv_series.rolling(rolling_window).max()
        
        iv_rank = (iv_series - iv_min) / (iv_max - iv_min + 1e-6) * 100
        return iv_rank.clip(0, 100)
    
    def _calculate_iv_percentile(self, iv_series: pd.Series) -> pd.Series:
        """Calculate IV Percentile."""
        rolling_window = 252
        
        iv_percentile = iv_series.rolling(rolling_window).apply(
            lambda x: (x.iloc[-1] > x).mean() * 100,
            raw=False
        )
        
        return iv_percentile
    
    def _calculate_theta_acceleration(self, dte: pd.Series) -> pd.Series:
        """Calculate theta decay acceleration."""
        # Theta accelerates as expiry approaches
        acceleration = np.where(
            dte <= 7, 1.5,
            np.where(dte <= 14, 1.2,
            np.where(dte <= 21, 1.1, 1.0))
        )
        
        return pd.Series(acceleration, index=dte.index)
    
    def _calculate_seasonality_strength(self, seasonal_features: pd.DataFrame) -> float:
        """Calculate overall seasonality strength."""
        if 'month_sin' in seasonal_features.columns and 'month_cos' in seasonal_features.columns:
            # Calculate amplitude of seasonal pattern
            amplitude = np.sqrt(
                seasonal_features['month_sin']**2 + seasonal_features['month_cos']**2
            ).mean()
            
            return float(amplitude)
        
        return 0.0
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
