import torch
import torch.nn as nn
import torch.optim as optim
import math
import random

# -*- coding: utf-8 -*-
"""
Data validation and quality control
"""
import pandas as pd
import numpy as np
from typing import Dict, List, Any, Tuple
from datetime import datetime, timedelta
import logging
from scipy import stats
import warnings

logger = logging.getLogger(__name__)

class DataValidator:
    """Comprehensive data validation system"""
    
    def __init__(self):
        self.validation_rules = self._load_validation_rules()
        self.anomaly_detector = AnomalyDetector()
    
    def _load_validation_rules(self) -> Dict:
        """Load validation rules from config"""
        return {
            'price_rules': {
                'max_price_change': 0.5,  # 50% max change
                'min_price': 0.01,
                'max_price': 1000000,
                'allow_zero_volume': False,
                'max_volume_spike': 100,  # 100x average
            },
            'time_rules': {
                'max_gap_hours': 72,
                'min_records_per_day': 10,
                'allow_weekend_data': False,
            },
            'statistical_rules': {
                'zscore_threshold': 3.5,
                'iqr_multiplier': 1.5,
                'min_autocorrelation': 0.1,
            }
        }
    
    def validate_ohlcv(self, df: pd.DataFrame, symbol: str) -> Dict[str, Any]:
        """Validate OHLCV data"""
        report = {
            'symbol': symbol,
            'timestamp': datetime.now(),
            'total_records': len(df),
            'is_valid': True,
            'issues': [],
            'warnings': [],
            'suggestions': [],
            'quality_score': 1.0
        }
        
        if df.empty:
            report['is_valid'] = False
            report['issues'].append('Empty dataframe')
            report['quality_score'] = 0.0
            return report
        
        # Check required columns
        required_cols = ['open', 'high', 'low', 'close']
        missing_cols = [col for col in required_cols if col not in df.columns]
        if missing_cols:
            report['is_valid'] = False
            report['issues'].append(f'Missing columns: {missing_cols}')
            report['quality_score'] -= 0.3
        
        # Price validation
        price_issues = self._validate_prices(df)
        if price_issues:
            report['issues'].extend(price_issues)
            report['quality_score'] -= 0.2
        
        # Volume validation
        if 'volume' in df.columns:
            volume_issues = self._validate_volume(df)
            if volume_issues:
                report['warnings'].extend(volume_issues)
                report['quality_score'] -= 0.1
        
        # Time series validation
        time_issues = self._validate_time_series(df.index)
        if time_issues:
            report['issues'].extend(time_issues)
            report['quality_score'] -= 0.2
        
        # Statistical validation
        stat_issues = self._validate_statistics(df)
        if stat_issues:
            report['warnings'].extend(stat_issues)
            report['quality_score'] -= 0.1
        
        # Anomaly detection
        anomalies = self.anomaly_detector.detect(df)
        if anomalies:
            report['warnings'].append(f'Detected {len(anomalies)} anomalies')
            report['quality_score'] -= 0.1
        
        # Check for data sufficiency
        if len(df) < 20:
            report['warnings'].append('Insufficient data points for reliable analysis')
            report['quality_score'] -= 0.1
        
        # Final quality score
        report['quality_score'] = max(0.0, min(1.0, report['quality_score']))
        
        # Generate suggestions
        report['suggestions'] = self._generate_suggestions(df, report['issues'])
        
        return report
    
    def _validate_prices(self, df: pd.DataFrame) -> List[str]:
        """Validate price data"""
        issues = []
        rules = self.validation_rules['price_rules']
        
        # Check for negative prices
        for col in ['open', 'high', 'low', 'close']:
            if col in df.columns:
                negative_count = (df[col] <= 0).sum()
                if negative_count > 0:
                    issues.append(f'{col}: {negative_count} non-positive values')
        
        # Check high-low consistency
        if all(col in df.columns for col in ['high', 'low']):
            invalid_hl = (df['low'] > df['high']).sum()
            if invalid_hl > 0:
                issues.append(f'{invalid_hl} records with low > high')
        
        # Check close within range
        if all(col in df.columns for col in ['close', 'high', 'low']):
            outside_range = ((df['close'] < df['low']) | (df['close'] > df['high'])).sum()
            if outside_range > 0:
                issues.append(f'{outside_range} closes outside daily range')
        
        # Check price jumps
        if 'close' in df.columns:
            returns = df['close'].pct_change().abs()
            big_jumps = (returns > rules['max_price_change']).sum()
            if big_jumps > 0:
                issues.append(f'{big_jumps} price jumps > {rules["max_price_change"]*100}%')
        
        return issues
    
    def _validate_volume(self, df: pd.DataFrame) -> List[str]:
        """Validate volume data"""
        issues = []
        rules = self.validation_rules['price_rules']
        
        if 'volume' in df.columns:
            # Check for zero volume
            zero_volume = (df['volume'] == 0).sum()
            if zero_volume > 0 and not rules['allow_zero_volume']:
                issues.append(f'{zero_volume} zero volume records')
            
            # Check volume spikes
            volume_mean = df['volume'].mean()
            if volume_mean > 0:
                volume_spikes = (df['volume'] > volume_mean * rules['max_volume_spike']).sum()
                if volume_spikes > 0:
                    issues.append(f'{volume_spikes} extreme volume spikes')
        
        return issues
    
    def _validate_time_series(self, index: pd.DatetimeIndex) -> List[str]:
        """Validate time series properties"""
        issues = []
        rules = self.validation_rules['time_rules']
        
        if len(index) < 2:
            return ['Insufficient time points']
        
        # Check for duplicates
        duplicates = index.duplicated().sum()
        if duplicates > 0:
            issues.append(f'{duplicates} duplicate timestamps')
        
        # Check time gaps
        time_diffs = pd.Series(index).diff().dt.total_seconds() / 3600
        max_gap = time_diffs.max()
        if max_gap > rules['max_gap_hours']:
            issues.append(f'Time gap of {max_gap:.1f} hours exceeds limit')
        
        # Check for weekend data
        if not rules['allow_weekend_data']:
            weekend_points = index.dayofweek.isin([5, 6]).sum()
            if weekend_points > 0:
                issues.append(f'{weekend_points} weekend data points')
        
        return issues
    
    def _validate_statistics(self, df: pd.DataFrame) -> List[str]:
        """Statistical validation"""
        issues = []
        rules = self.validation_rules['statistical_rules']
        
        if 'close' in df.columns and len(df) > 10:
            # Z-score outliers
            zscores = np.abs(stats.zscore(df['close'].dropna()))
            outliers = (zscores > rules['zscore_threshold']).sum()
            if outliers > 0:
                issues.append(f'{outliers} statistical outliers detected')
            
            # Check autocorrelation
            if len(df) > 30:
                autocorr = df['close'].autocorr()
                if abs(autocorr) < rules['min_autocorrelation']:
                    issues.append(f'Low autocorrelation: {autocorr:.3f}')
        
        return issues
    
    def _generate_suggestions(self, df: pd.DataFrame, issues: List[str]) -> List[str]:
        """Generate data improvement suggestions"""
        suggestions = []
        
        if not issues:
            return ['Data quality is good']
        
        # Handle missing values
        if df.isnull().sum().sum() > 0:
            suggestions.append('Consider filling missing values using forward/backward fill')
        
        # Handle outliers
        if 'close' in df.columns:
            price_std = df['close'].std()
            if price_std == 0:
                suggestions.append('Zero price volatility detected - check data source')
        
        # Time series gaps
        if len(df) > 1:
            time_diffs = pd.Series(df.index).diff().dt.total_seconds() / 3600
            if time_diffs.max() > 24:
                suggestions.append('Large time gaps detected - consider resampling')
        
        return suggestions
    
    def fix_common_issues(self, df: pd.DataFrame) -> pd.DataFrame:
        """Fix common data issues automatically"""
        df_fixed = df.copy()
        
        # Remove duplicates
        df_fixed = df_fixed[~df_fixed.index.duplicated(keep='first')]
        
        # Sort by index
        df_fixed = df_fixed.sort_index()
        
        # Fix price inconsistencies
        if all(col in df_fixed.columns for col in ['high', 'low']):
            # Ensure high >= low
            mask = df_fixed['high'] < df_fixed['low']
            df_fixed.loc[mask, ['high', 'low']] = df_fixed.loc[mask, ['low', 'high']].values
        
        # Ensure close within range
        if all(col in df_fixed.columns for col in ['close', 'high', 'low']):
            # Clip close to high/low range
            df_fixed['close'] = df_fixed['close'].clip(
                lower=df_fixed['low'],
                upper=df_fixed['high']
            )
        
        # Fix volume
        if 'volume' in df_fixed.columns:
            # Replace negative volume with 0
            df_fixed['volume'] = df_fixed['volume'].clip(lower=0)
        
        # Forward fill small gaps
        df_fixed = df_fixed.ffill().bfill()
        
        return df_fixed

class AnomalyDetector:
    """Detect anomalies in market data"""
    
    def __init__(self):
        self.methods = ['zscore', 'iqr', 'rolling_std']
    
    def detect(self, df: pd.DataFrame, column: str = 'close') -> List[int]:
        """Detect anomalies in specified column"""
        if column not in df.columns or len(df) < 20:
            return []
        
        data = df[column].values
        anomalies = set()
        
        # Method 1: Z-score
        zscore_anomalies = self._zscore_detection(data)
        anomalies.update(zscore_anomalies)
        
        # Method 2: IQR
        iqr_anomalies = self._iqr_detection(data)
        anomalies.update(iqr_anomalies)
        
        # Method 3: Rolling standard deviation
        rolling_anomalies = self._rolling_std_detection(data)
        anomalies.update(rolling_anomalies)
        
        return sorted(list(anomalies))
    
    def _zscore_detection(self, data: np.ndarray, threshold: float = 3.5) -> List[int]:
        """Detect anomalies using Z-score"""
        from scipy import stats
        zscores = np.abs(stats.zscore(data))
        return np.where(zscores > threshold)[0].tolist()
    
    def _iqr_detection(self, data: np.ndarray, multiplier: float = 1.5) -> List[int]:
        """Detect anomalies using IQR method"""
        q1 = np.percentile(data, 25)
        q3 = np.percentile(data, 75)
        iqr = q3 - q1
        lower_bound = q1 - multiplier * iqr
        upper_bound = q3 + multiplier * iqr
        return np.where((data < lower_bound) | (data > upper_bound))[0].tolist()
    
    def _rolling_std_detection(self, data: np.ndarray, window: int = 20, 
                               std_multiplier: float = 3) -> List[int]:
        """Detect anomalies using rolling standard deviation"""
        if len(data) < window * 2:
            return []
        
        rolling_mean = pd.Series(data).rolling(window=window, center=True).mean()
        rolling_std = pd.Series(data).rolling(window=window, center=True).std()
        
        upper_band = rolling_mean + (rolling_std * std_multiplier)
        lower_band = rolling_mean - (rolling_std * std_multiplier)
        
        anomalies = []
        for i in range(len(data)):
            if i >= window and i < len(data) - window:
                if data[i] > upper_band.iloc[i] or data[i] < lower_band.iloc[i]:
                    anomalies.append(i)
        
        return anomalies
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
