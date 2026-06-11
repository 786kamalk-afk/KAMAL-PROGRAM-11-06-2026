import torch
import torch.nn as nn
import torch.optim as optim
import numpy as np
import random

# -*- coding: utf-8 -*-
"""
Utility functions for time intelligence calculations.
"""

from datetime import datetime, timedelta
from typing import Dict, Optional
import pandas as pd
import json
import os

class TimeUtils:
    """
    Utility class for time-related calculations.
    """
    
    def __init__(self, config_dir: str = "config"):
        self.config_dir = config_dir
        
        # Load configuration files
        self.holidays = self.load_holidays()
        self.expiry_calendar = self.load_expiry_calendar()
        self.seasonality_patterns = self.load_seasonality_patterns()
    
    def load_holidays(self) -> pd.DataFrame:
        """Load market holidays."""
        holiday_path = os.path.join(self.config_dir, "holidays.json")
        
        if os.path.exists(holiday_path):
            with open(holiday_path, 'r') as f:
                holidays_data = json.load(f)
            
            holidays = []
            for year, dates in holidays_data.items():
                if year.isdigit():
                    for date_str in dates:
                        holidays.append({
                            'date': datetime.strptime(f"{date_str} {year}", '%d %b %Y').date(),
                            'description': date_str
                        })
            
            return pd.DataFrame(holidays)
        
        # Default holidays if file doesn't exist
        default_holidays = [
            {'date': datetime(2024, 1, 26).date(), 'description': 'Republic Day'},
            {'date': datetime(2024, 3, 25).date(), 'description': 'Holi'},
            {'date': datetime(2024, 10, 2).date(), 'description': 'Gandhi Jayanti'},
            {'date': datetime(2024, 12, 25).date(), 'description': 'Christmas'}
        ]
        
        return pd.DataFrame(default_holidays)
    
    def load_expiry_calendar(self) -> Dict:
        """Load options expiry calendar."""
        expiry_path = os.path.join(self.config_dir, "expiry_calendar.json")
        
        if os.path.exists(expiry_path):
            with open(expiry_path, 'r') as f:
                return json.load(f)
        
        # Default expiry schedule
        return {
            'NIFTY': {
                'weekly': 'Thursday',
                'monthly': 'Last Thursday',
                'schedule': 'weekly'
            },
            'BANKNIFTY': {
                'weekly': 'Wednesday',
                'monthly': 'Last Thursday',
                'schedule': 'weekly'
            },
            'FINNIFTY': {
                'weekly': 'Tuesday',
                'monthly': 'Last Thursday',
                'schedule': 'weekly'
            }
        }
    
    def load_seasonality_patterns(self) -> Dict:
        """Load commodity seasonality patterns."""
        seasonality_path = os.path.join(self.config_dir, "seasonality_patterns.json")
        
        if os.path.exists(seasonality_path):
            with open(seasonality_path, 'r') as f:
                return json.load(f)
        
        return {}
    
    def get_dte(self, symbol: str, current_date: datetime = None) -> int:
        """
        Calculate Days to Expiry for options.
        """
        if current_date is None:
            current_date = datetime.now()
        
        current_date = current_date.date()
        
        # Get expiry schedule for symbol
        symbol_key = symbol.upper()
        if 'NIFTY' in symbol_key:
            base_symbol = 'NIFTY'
        elif 'BANKNIFTY' in symbol_key:
            base_symbol = 'BANKNIFTY'
        elif 'FINNIFTY' in symbol_key:
            base_symbol = 'FINNIFTY'
        else:
            base_symbol = 'NIFTY'  # Default
        
        schedule = self.expiry_calendar.get(base_symbol, {})
        expiry_day = schedule.get('weekly', 'Thursday')
        
        # Map day string to weekday number
        day_map = {
            'Monday': 0, 'Tuesday': 1, 'Wednesday': 2,
            'Thursday': 3, 'Friday': 4, 'Saturday': 5, 'Sunday': 6
        }
        
        target_weekday = day_map.get(expiry_day, 3)  # Default to Thursday
        
        # Find next expiry
        days_ahead = target_weekday - current_date.weekday()
        if days_ahead <= 0:  # Target day already happened this week
            days_ahead += 7
        
        next_expiry = current_date + timedelta(days=days_ahead)
        
        # Check if it's a holiday
        while self.is_holiday(next_expiry):
            next_expiry += timedelta(days=1)
        
        dte = (next_expiry - current_date).days
        
        return dte
    
    def get_days_to_holiday(self, current_date: datetime = None) -> int:
        """
        Calculate days to next market holiday.
        """
        if current_date is None:
            current_date = datetime.now()
        
        current_date = current_date.date()
        
        # Find next holiday
        future_holidays = self.holidays[self.holidays['date'] >= current_date]
        
        if not future_holidays.empty:
            next_holiday = future_holidays.iloc[0]['date']
            days_to_holiday = (next_holiday - current_date).days
            return days_to_holiday
        
        return 365  # No holidays in next year
    
    def is_holiday(self, date: datetime.date) -> bool:
        """Check if date is a market holiday."""
        return date in self.holidays['date'].values
    
    def get_expiry_phase(self, current_time: datetime = None) -> str:
        """
        Get current expiry day phase.
        """
        if current_time is None:
            current_time = datetime.now()
        
        time_str = current_time.strftime('%H:%M')
        
        expiry_phases = {
            'pre_open': ('00:00', '09:15'),
            'opening_range': ('09:15', '09:45'),
            'mid_session': ('09:45', '14:30'),
            'final_90_minutes': ('14:30', '15:30'),
            'last_30_minutes': ('15:00', '15:30'),
            'last_15_minutes': ('15:15', '15:30'),
            'last_5_minutes': ('15:25', '15:30')
        }
        
        for phase, (start, end) in expiry_phases.items():
            if start <= time_str < end:
                return phase
        
        return 'market_closed'
    
    def get_seasonal_features(
        self, 
        symbol: str, 
        current_date: datetime = None
    ) -> Dict:
        """
        Extract seasonal features for commodity.
        """
        if current_date is None:
            current_date = datetime.now()
        
        month = current_date.month
        day_of_year = current_date.timetuple().tm_yday
        quarter = (month - 1) // 3 + 1
        
        # Get seasonality pattern for symbol
        pattern = self.seasonality_patterns.get(symbol.upper(), {})
        monthly_score = pattern.get(str(month), 50)
        
        features = {
            'month': month,
            'day_of_year': day_of_year,
            'quarter': quarter,
            'monthly_score': monthly_score,
            'seasonal_strength': 'STRONG' if monthly_score >= 70 else 
                                 'MODERATE' if monthly_score >= 60 else 
                                 'WEAK'
        }
        
        # Add festival flags for precious metals
        if symbol.upper() in ['GOLD', 'SILVER']:
            festivals = {
                'diwali': (10, 15, 31),  # October
                'akshaya_tritiya': (4, 20, 30),  # April
                'dhanteras': (10, 10, 20),  # October
                'raksha_bandhan': (8, 10, 20)  # August
            }
            
            for festival, (fest_month, start_day, end_day) in festivals.items():
                if month == fest_month and start_day <= current_date.day <= end_day:
                    features[f'festival_{festival}'] = True
                    features['festival_impact'] = 0.05  # 5% festival premium
        
        return features
    
    def get_time_features(
        self, 
        symbol: str, 
        current_time: datetime = None
    ) -> Dict:
        """
        Extract time features for options.
        """
        if current_time is None:
            current_time = datetime.now()
        
        dte = self.get_dte(symbol, current_time)
        days_to_holiday = self.get_days_to_holiday(current_time)
        expiry_phase = self.get_expiry_phase(current_time)
        
        # Time of day (normalized 0-1)
        market_start = datetime.strptime('09:15', '%H:%M').time()
        market_end = datetime.strptime('15:30', '%H:%M').time()
        current_time_only = current_time.time()
        
        if market_start <= current_time_only <= market_end:
            total_minutes = 375  # 9:15 to 15:30 = 6.25 hours = 375 minutes
            elapsed_minutes = (current_time_only.hour * 60 + current_time_only.minute) - \
                             (market_start.hour * 60 + market_start.minute)
            time_of_day = elapsed_minutes / total_minutes
        else:
            time_of_day = 0
        
        # Day of week (0=Monday, 6=Sunday)
        day_of_week = current_time.weekday()
        
        # Week of month
        week_of_month = (current_time.day - 1) // 7 + 1
        
        # Month
        month = current_time.month
        
        features = {
            'dte': dte,
            'days_to_holiday': days_to_holiday,
            'expiry_phase': expiry_phase,
            'time_of_day': time_of_day,
            'day_of_week': day_of_week,
            'week_of_month': week_of_month,
            'month': month,
            'is_expiry_week': dte <= 5,
            'is_holiday_eve': days_to_holiday <= 1,
            'is_month_end': current_time.day >= 25,
            'is_quarter_end': month in [3, 6, 9, 12] and current_time.day >= 25
        }
        
        return features
    
    def calculate_theta_decay(self, dte: int, iv: float, spot: float) -> float:
        """
        Calculate theta decay for options.
        """
        if dte <= 0:
            return 0
        
        import math
        
        # Black-Scholes theta approximation
        time_factor = dte / 365.0
        base_theta = (iv * spot) / (16 * math.sqrt(time_factor))
        
        # Empirical adjustments
        if dte <= 1:
            return base_theta * 2.0
        elif dte <= 3:
            return base_theta * 1.5
        elif dte <= 7:
            return base_theta * 1.2
        elif dte <= 14:
            return base_theta * 1.1
        else:
            return base_theta
    
    def get_market_hours(self) -> Dict:
        """
        Get market trading hours.
        """
        return {
            'equity': {
                'open': '09:15',
                'close': '15:30',
                'pre_open': '09:00-09:15',
                'post_close': '15:30-15:40'
            },
            'commodity': {
                'open': '09:00',
                'close': '23:30',
                'session1': '09:00-17:00',
                'session2': '17:00-23:30'
            }
        }

# Global utility functions
def get_dte(symbol: str, current_date: datetime = None) -> int:
    """Get Days to Expiry."""
    utils = TimeUtils()
    return utils.get_dte(symbol, current_date)

def get_days_to_holiday(current_date: datetime = None) -> int:
    """Get days to next holiday."""
    utils = TimeUtils()
    return utils.get_days_to_holiday(current_date)

def get_expiry_phase(current_time: datetime = None) -> str:
    """Get expiry day phase."""
    utils = TimeUtils()
    return utils.get_expiry_phase(current_time)

def get_seasonal_features(symbol: str, current_date: datetime = None) -> Dict:
    """Get seasonal features."""
    utils = TimeUtils()
    return utils.get_seasonal_features(symbol, current_date)

def get_time_features(symbol: str, current_time: datetime = None) -> Dict:
    """Get time features."""
    utils = TimeUtils()
    return utils.get_time_features(symbol, current_time)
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
