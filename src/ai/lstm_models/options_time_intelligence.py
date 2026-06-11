import torch
import torch.nn as nn
import torch.optim as optim
import random

# -*- coding: utf-8 -*-
"""
Complete time intelligence for Indian options trading.
Theta decay, expiry effects, holiday impacts, optimal timing.
"""

import numpy as np
import pandas as pd
from datetime import datetime, timedelta, time
from typing import Dict, List, Tuple, Optional, Any
import math
import json
import os
from dataclasses import dataclass
from enum import Enum

class ExpiryType(Enum):
    WEEKLY = "weekly"
    MONTHLY = "monthly"
    QUARTERLY = "quarterly"

@dataclass
class ExpirySchedule:
    """Indian options expiry schedules with exact timings."""
    
    NIFTY_50 = {
        'symbol': 'NIFTY',
        'weekly_expiry': 'Thursday',
        'monthly_expiry': 'Last Thursday',
        'trading_hours': '9:15-15:30',
        'expiry_close': '15:30',
        'lot_size': 75,
        'point_value': 75,
        'special_expiries': ['Budget day', 'Last Thursday before budget'],
        'exchange': 'NSE',
        'tick_size': 0.05
    }
    
    BANKNIFTY = {
        'symbol': 'BANKNIFTY',
        'weekly_expiry': 'Wednesday',
        'monthly_expiry': 'Last Thursday',
        'trading_hours': '9:15-15:30',
        'expiry_close': '15:30',
        'lot_size': 25,
        'point_value': 25,
        'special_note': 'More volatile, RBI policy impact',
        'exchange': 'NSE',
        'tick_size': 0.05
    }
    
    FINNIFTY = {
        'symbol': 'FINNIFTY',
        'weekly_expiry': 'Tuesday',
        'monthly_expiry': 'Last Thursday',
        'trading_hours': '9:15-15:30',
        'lot_size': 40,
        'point_value': 40,
        'exchange': 'NSE',
        'tick_size': 0.05
    }
    
    MIDCAPNIFTY = {
        'symbol': 'MIDCAPNIFTY',
        'weekly_expiry': 'Monday',
        'trading_hours': '9:15-15:30',
        'lot_size': 75,
        'exchange': 'NSE',
        'tick_size': 0.05
    }
    
    SENSEX = {
        'symbol': 'SENSEX',
        'weekly_expiry': 'Friday',
        'monthly_expiry': 'Last Thursday',
        'exchange': 'BSE',
        'trading_hours': '9:15-15:30',
        'lot_size': 20,
        'tick_size': 0.25
    }
    
    BANKEX = {
        'symbol': 'BANKEX',
        'weekly_expiry': 'Friday',
        'monthly_expiry': 'Last Thursday',
        'exchange': 'BSE',
        'trading_hours': '9:15-15:30',
        'lot_size': 15,
        'tick_size': 0.25
    }

class OptionsTimeIntelligence:
    """
    Complete time decay and expiry analytics for Indian options.
    """
    
    # THETA DECAY CURVE (Empirical data for ATM options)
    THETA_DECAY_CURVE = {
        60: 1.5,    # 60 DTE: ₹1.5/day decay
        45: 2.0,    # 45 DTE: ₹2.0/day
        30: 2.5,    # 30 DTE: ₹2.5/day
        21: 3.0,    # 21 DTE: Acceleration starts
        14: 5.0,    # 14 DTE: Double decay
        10: 7.0,    # 10 DTE: ₹7/day
        7: 10.0,    # 7 DTE: ₹10/day
        5: 15.0,    # 5 DTE: ₹15/day
        3: 25.0,    # 3 DTE: ₹25/day (Super acceleration)
        2: 35.0,    # 2 DTE: ₹35/day
        1: 50.0,    # 1 DTE: ₹50/day
        0: 200.0    # Expiry day: ₹200 last 2 hours
    }
    
    # EXPIRY DAY PHASES (Indian market timings)
    EXPIRY_PHASES = {
        'pre_open': {'start': '00:00', 'end': '09:15', 'description': 'Pre-market'},
        'opening_range': {'start': '09:15', 'end': '09:45', 'description': 'Opening 30 mins'},
        'morning_session': {'start': '09:45', 'end': '12:30', 'description': 'Morning consolidation'},
        'post_lunch': {'start': '12:30', 'end': '14:30', 'description': 'Post-lunch activity'},
        'final_90_minutes': {'start': '14:30', 'end': '15:30', 'description': 'Final hour'},
        'last_60_minutes': {'start': '14:30', 'end': '15:30', 'description': 'Last hour'},
        'last_30_minutes': {'start': '15:00', 'end': '15:30', 'description': 'Last 30 mins - theta accelerates'},
        'last_15_minutes': {'start': '15:15', 'end': '15:30', 'description': 'Last 15 mins - gamma peak'},
        'last_5_minutes': {'start': '15:25', 'end': '15:30', 'description': 'Last 5 mins - extreme moves'},
        'post_close': {'start': '15:30', 'end': '23:59', 'description': 'After expiry settlement'}
    }
    
    def __init__(self, config_dir: str = "config"):
        self.config_dir = config_dir
        self.holidays = self._load_holidays()
        self.expiry_dates = self._load_expiry_dates()
        self.event_calendar = self._load_event_calendar()
        
        # Initialize theta decay interpolator
        self.dte_points = list(self.THETA_DECAY_CURVE.keys())
        self.theta_values = list(self.THETA_DECAY_CURVE.values())
        
    def _load_holidays(self) -> pd.DataFrame:
        """Load Indian market holidays."""
        holidays_2024 = [
            '2024-01-26',  # Republic Day
            '2024-03-25',  # Holi
            '2024-03-29',  # Good Friday
            '2024-04-11',  # Id-Ul-Fitr
            '2024-04-17',  # Ram Navami
            '2024-05-01',  # Maharashtra Day
            '2024-05-23',  # Buddha Purnima
            '2024-06-17',  # Bakri Id
            '2024-07-17',  # Muharram
            '2024-08-15',  # Independence Day
            '2024-08-26',  # Janmashtami
            '2024-09-16',  # Ganesh Chaturthi
            '2024-10-02',  # Gandhi Jayanti
            '2024-10-12',  # Vijayadashami
            '2024-11-01',  # Diwali-Laxmi Pujan*
            '2024-11-15',  # Gurunanak Jayanti
            '2024-12-25',  # Christmas
        ]
        
        holidays_df = pd.DataFrame({
            'date': pd.to_datetime(holidays_2024),
            'description': [
                'Republic Day', 'Holi', 'Good Friday', 'Id-Ul-Fitr',
                'Ram Navami', 'Maharashtra Day', 'Buddha Purnima',
                'Bakri Id', 'Muharram', 'Independence Day', 'Janmashtami',
                'Ganesh Chaturthi', 'Gandhi Jayanti', 'Vijayadashami',
                'Diwali-Laxmi Pujan', 'Gurunanak Jayanti', 'Christmas'
            ]
        })
        
        # Add Diwali Muhurat Trading (special 1-hour session)
        muhurat_date = pd.to_datetime('2024-11-01')
        holidays_df = holidays_df.append({
            'date': muhurat_date,
            'description': 'Diwali Muhurat Trading (18:00-19:00)'
        }, ignore_index=True)
        
        return holidays_df
    
    def _load_expiry_dates(self) -> Dict:
        """Load options expiry dates."""
        # This would load from NSE/BSE API or file
        # For now, generate programmatically
        today = datetime.now().date()
        expiry_dates = {}
        
        # Generate weekly expiries for next 3 months
        for symbol in ['NIFTY', 'BANKNIFTY', 'FINNIFTY', 'SENSEX']:
            symbol_dates = []
            
            schedule = getattr(ExpirySchedule, symbol, ExpirySchedule.NIFTY_50)
            expiry_day = schedule.get('weekly_expiry', 'Thursday')
            
            # Map day name to weekday number
            day_map = {
                'Monday': 0, 'Tuesday': 1, 'Wednesday': 2,
                'Thursday': 3, 'Friday': 4, 'Saturday': 5, 'Sunday': 6
            }
            target_weekday = day_map.get(expiry_day, 3)
            
            # Generate next 12 expiries
            for week in range(12):
                days_ahead = target_weekday - today.weekday() + (week * 7)
                if days_ahead <= 0:
                    days_ahead += 7
                
                expiry_date = today + timedelta(days=days_ahead)
                
                # Skip holidays
                while self.is_holiday(expiry_date):
                    expiry_date += timedelta(days=1)
                
                symbol_dates.append(expiry_date)
            
            expiry_dates[symbol] = symbol_dates
        
        return expiry_dates
    
    def _load_event_calendar(self) -> Dict:
        """Load major events calendar."""
        return {
            'RBI_POLICY': {
                'dates': ['2024-02-08', '2024-04-05', '2024-06-07', '2024-08-09', '2024-10-04', '2024-12-06'],
                'impact': 'Banknifty IV spikes 20-30%',
                'duration': '2 days before to 1 day after'
            },
            'FED_MEETING': {
                'dates': ['2024-01-31', '2024-03-20', '2024-05-01', '2024-06-12', '2024-07-31', '2024-09-18', '2024-11-07', '2024-12-18'],
                'impact': 'Global volatility, INR movement',
                'duration': '1 day before to day of'
            },
            'BUDGET_DAY': {
                'dates': ['2024-02-01'],
                'impact': 'Extreme volatility, IV > 80%',
                'duration': 'Week before to 2 days after'
            },
            'EARNINGS_SEASON': {
                'quarters': ['JAN-MAR', 'APR-JUN', 'JUL-SEP', 'OCT-DEC'],
                'impact': 'Stock option IV spikes',
                'duration': 'Month of earnings'
            }
        }
    
    def calculate_theta_decay(
        self,
        dte: int,
        iv: float,
        spot_price: float,
        strike: float,
        option_type: str = 'call',
        is_atm: bool = None
    ) -> Dict[str, float]:
        """
        Calculate exact theta decay for any option.
        Returns multiple decay estimates.
        """
        if dte <= 0:
            return {
                'daily_theta': 0,
                'hourly_theta': 0,
                'theta_per_minute': 0,
                'total_remaining_theta': 0,
                'decay_acceleration': 1.0
            }
        
        # Determine moneyness
        if is_atm is None:
            moneyness = abs(strike - spot_price) / spot_price
            is_atm = moneyness < 0.02  # Within 2% is ATM
        
        # 1. Black-Scholes theta (model-based)
        time_factor = dte / 365.0
        bs_theta = (iv * spot_price) / (16 * math.sqrt(time_factor))
        
        # Adjust for moneyness
        if not is_atm:
            if dte <= 7:
                bs_theta = bs_theta * 0.8  # OTM decays slower initially
            elif dte <= 3:
                bs_theta = bs_theta * 1.2  # But faster near expiry
        
        # 2. Empirical theta from decay curve
        empirical_theta = self._interpolate_theta_decay(dte)
        
        # 3. Blend model and empirical (70% empirical, 30% model)
        daily_theta = (empirical_theta * 0.7) + (bs_theta * 0.3)
        
        # 4. Option type adjustment
        if option_type == 'put' and dte <= 3:
            daily_theta = daily_theta * 1.1  # Puts decay slightly faster near expiry
        
        # 5. Calculate decay acceleration
        decay_acceleration = self._calculate_decay_acceleration(dte)
        daily_theta = daily_theta * decay_acceleration
        
        # 6. Hourly and minute breakdown
        trading_hours = 6.25  # 9:15 to 15:30 = 6.25 hours
        hourly_theta = daily_theta / trading_hours
        theta_per_minute = hourly_theta / 60
        
        # 7. Total remaining theta
        total_remaining_theta = daily_theta * dte
        
        return {
            'daily_theta': -daily_theta,  # Negative because time decay
            'hourly_theta': -hourly_theta,
            'theta_per_minute': -theta_per_minute,
            'total_remaining_theta': -total_remaining_theta,
            'decay_acceleration': decay_acceleration,
            'theta_as_percent_of_premium': abs(daily_theta) / (spot_price * 0.01) if spot_price > 0 else 0,
            'days_to_breakeven': self._calculate_days_to_breakeven(daily_theta, iv, spot_price)
        }
    
    def _interpolate_theta_decay(self, dte: int) -> float:
        """Interpolate theta decay from curve."""
        if dte >= max(self.dte_points):
            return self.theta_values[-1]
        elif dte <= min(self.dte_points):
            return self.theta_values[0]
        
        # Find surrounding points
        for i in range(len(self.dte_points) - 1):
            if self.dte_points[i] >= dte >= self.dte_points[i + 1]:
                # Linear interpolation
                x0, y0 = self.dte_points[i], self.theta_values[i]
                x1, y1 = self.dte_points[i + 1], self.theta_values[i + 1]
                
                if x0 == x1:
                    return y0
                
                return y0 + (y1 - y0) * ((dte - x0) / (x1 - x0))
        
        return self.theta_values[-1]
    
    def _calculate_decay_acceleration(self, dte: int) -> float:
        """Calculate how much theta decay has accelerated."""
        if dte >= 30:
            return 1.0  # Normal decay
        elif dte >= 21:
            return 1.2  # 20% acceleration
        elif dte >= 14:
            return 1.5  # 50% acceleration
        elif dte >= 7:
            return 2.0  # Double decay
        elif dte >= 3:
            return 3.0  # Triple decay
        elif dte >= 1:
            return 5.0  # 5x acceleration
        else:  # Expiry day
            return 10.0  # 10x acceleration
    
    def _calculate_days_to_breakeven(self, daily_theta: float, iv: float, spot_price: float) -> float:
        """Calculate days needed for theta to cover initial premium."""
        # Approximate ATM option premium
        atm_premium = iv * spot_price * 0.01  # Rough approximation
        
        if daily_theta == 0:
            return float('inf')
        
        days_to_breakeven = atm_premium / abs(daily_theta)
        return days_to_breakeven
    
    def get_expiry_day_phase(self, current_time: datetime = None) -> Dict:
        """
        Get current expiry day phase with detailed information.
        """
        if current_time is None:
            current_time = datetime.now()
        
        current_time_str = current_time.strftime('%H:%M')
        current_date = current_time.date()
        
        # Check if today is expiry day for any index
        is_expiry_day = False
        expiring_symbols = []
        
        for symbol, dates in self.expiry_dates.items():
            if current_date in dates:
                is_expiry_day = True
                expiring_symbols.append(symbol)
        
        # Find current phase
        current_phase = 'market_closed'
        phase_info = {}
        
        for phase_name, phase_times in self.EXPIRY_PHASES.items():
            if phase_times['start'] <= current_time_str < phase_times['end']:
                current_phase = phase_name
                phase_info = {
                    'name': phase_name,
                    'description': phase_times['description'],
                    'start': phase_times['start'],
                    'end': phase_times['end'],
                    'time_remaining_minutes': self._calculate_time_remaining(
                        current_time_str, phase_times['end']
                    )
                }
                break
        
        # Special adjustments for expiry day
        if is_expiry_day and current_phase in ['last_30_minutes', 'last_15_minutes', 'last_5_minutes']:
            phase_info['special_notes'] = [
                'Extreme theta decay',
                'Gamma risk highest',
                'Avoid new positions',
                'Consider closing existing positions'
            ]
            phase_info['risk_level'] = 'VERY_HIGH'
        elif is_expiry_day:
            phase_info['special_notes'] = [
                'Theta decay accelerated',
                'Monitor max pain levels',
                'Be ready for last hour volatility'
            ]
            phase_info['risk_level'] = 'HIGH'
        
        return {
            'current_phase': current_phase,
            'phase_info': phase_info,
            'is_expiry_day': is_expiry_day,
            'expiring_symbols': expiring_symbols,
            'market_status': 'OPEN' if current_phase != 'market_closed' else 'CLOSED',
            'next_phase': self._get_next_phase(current_phase),
            'time_to_next_phase': self._get_time_to_next_phase(current_time, current_phase)
        }
    
    def _calculate_time_remaining(self, current_time: str, end_time: str) -> int:
        """Calculate minutes remaining in current phase."""
        try:
            current = datetime.strptime(current_time, '%H:%M')
            end = datetime.strptime(end_time, '%H:%M')
            
            if end < current:
                end = datetime.strptime('23:59', '%H:%M')
            
            time_diff = end - current
            return int(time_diff.total_seconds() / 60)
        except:
            return 0
    
    def _get_next_phase(self, current_phase: str) -> str:
        """Get next phase after current."""
        phases = list(self.EXPIRY_PHASES.keys())
        if current_phase in phases:
            current_idx = phases.index(current_phase)
            if current_idx < len(phases) - 1:
                return phases[current_idx + 1]
        return 'market_closed'
    
    def _get_time_to_next_phase(self, current_time: datetime, current_phase: str) -> int:
        """Get minutes to next phase."""
        if current_phase == 'market_closed':
            return 0
        
        current_time_str = current_time.strftime('%H:%M')
        current_end = self.EXPIRY_PHASES[current_phase]['end']
        
        return self._calculate_time_remaining(current_time_str, current_end)
    
    def is_holiday(self, date: datetime.date) -> bool:
        """Check if date is a market holiday."""
        return date in self.holidays['date'].values
    
    def get_days_to_next_holiday(self, current_date: datetime = None) -> Dict:
        """Get days to next holiday with details."""
        if current_date is None:
            current_date = datetime.now().date()
        
        future_holidays = self.holidays[self.holidays['date'] > pd.Timestamp(current_date)]
        
        if not future_holidays.empty:
            next_holiday = future_holidays.iloc[0]
            days_to_holiday = (next_holiday['date'].date() - current_date).days
            
            return {
                'days_to_holiday': days_to_holiday,
                'holiday_date': next_holiday['date'].date(),
                'holiday_name': next_holiday['description'],
                'is_long_weekend': self._check_long_weekend(next_holiday['date'].date()),
                'iv_impact_forecast': self._forecast_holiday_iv_impact(days_to_holiday),
                'trading_recommendation': self._get_holiday_trading_recommendation(days_to_holiday)
            }
        
        return {
            'days_to_holiday': 365,
            'holiday_date': None,
            'holiday_name': 'No upcoming holidays',
            'iv_impact_forecast': 0.0,
            'trading_recommendation': 'Normal trading'
        }
    
    def _check_long_weekend(self, holiday_date: datetime.date) -> bool:
        """Check if holiday creates a long weekend."""
        # Check if Friday holiday (or Monday if Thursday is holiday)
        weekday = holiday_date.weekday()
        
        if weekday == 4:  # Friday
            return True
        elif weekday == 0:  # Monday
            # Check if previous Friday was trading day
            previous_friday = holiday_date - timedelta(days=3)
            return not self.is_holiday(previous_friday)
        
        return False
    
    def _forecast_holiday_iv_impact(self, days_to_holiday: int) -> float:
        """Forecast IV impact due to upcoming holiday."""
        if days_to_holiday <= 1:
            return 0.25  # 25% IV expansion
        elif days_to_holiday <= 3:
            return 0.15  # 15% IV expansion
        elif days_to_holiday <= 7:
            return 0.08  # 8% IV expansion
        else:
            return 0.0
    
    def _get_holiday_trading_recommendation(self, days_to_holiday: int) -> str:
        """Get trading recommendation for holiday period."""
        if days_to_holiday <= 1:
            return "Avoid new positions, IV expansion likely"
        elif days_to_holiday <= 3:
            return "Reduce position size, expect volatility"
        elif days_to_holiday <= 7:
            return "Monitor IV levels, consider calendar spreads"
        else:
            return "Normal trading, no holiday impact"
    
    def calculate_optimal_entry_timing(
        self,
        strategy_type: str,
        dte: int,
        iv_percentile: float,
        current_day: str = None,
        market_regime: str = None
    ) -> Dict:
        """
        Calculate optimal entry timing for options strategy.
        """
        if current_day is None:
            current_day = datetime.now().strftime('%A')
        
        entry_score = 0
        reasons = []
        warnings = []
        
        # 1. DTE-based scoring
        dte_score, dte_reason = self._score_by_dte(strategy_type, dte)
        entry_score += dte_score
        reasons.append(dte_reason)
        
        # 2. IV-based scoring
        iv_score, iv_reason = self._score_by_iv(strategy_type, iv_percentile)
        entry_score += iv_score
        reasons.append(iv_reason)
        
        # 3. Day-of-week scoring
        day_score, day_reason = self._score_by_day(current_day, strategy_type)
        entry_score += day_score
        reasons.append(day_reason)
        
        # 4. Market regime adjustment
        if market_regime:
            regime_score, regime_reason = self._score_by_regime(market_regime, strategy_type)
            entry_score += regime_score
            reasons.append(regime_reason)
        
        # 5. Holiday adjustment
        holiday_info = self.get_days_to_next_holiday()
        if holiday_info['days_to_holiday'] <= 3:
            entry_score -= 20
            reasons.append(f"Holiday in {holiday_info['days_to_holiday']} days - reduce exposure")
            warnings.append("⚠️ Holiday approaching - IV may expand")
        
        # 6. Expiry week adjustment
        if dte <= 5:
            entry_score -= 15
            reasons.append("Expiry week - high theta decay")
            warnings.append("⚠️ Expiry week - time decay accelerated")
        
        # Cap score between 0-100
        entry_score = max(0, min(100, entry_score))
        
        # Determine recommendation
        if entry_score >= 75:
            recommendation = "STRONG ENTER"
            action = "Enter position now"
            color = "GREEN"
        elif entry_score >= 60:
            recommendation = "ENTER"
            action = "Good time to enter"
            color = "LIGHT_GREEN"
        elif entry_score >= 50:
            recommendation = "WAIT"
            action = "Wait for better entry"
            color = "YELLOW"
        elif entry_score >= 40:
            recommendation = "CAUTION"
            action = "High risk, small position only"
            color = "ORANGE"
        else:
            recommendation = "AVOID"
            action = "Avoid entering now"
            color = "RED"
        
        return {
            'entry_score': entry_score,
            'recommendation': recommendation,
            'action': action,
            'color': color,
            'reasons': reasons,
            'warnings': warnings,
            'optimal_dte_range': self._get_optimal_dte_range(strategy_type),
            'suggested_day': self._get_best_day_for_strategy(strategy_type),
            'suggested_time': self._get_best_time_of_day(strategy_type),
            'confidence': entry_score / 100.0
        }
    
    def _score_by_dte(self, strategy_type: str, dte: int) -> Tuple[int, str]:
        """Score based on Days to Expiry."""
        dte_rules = {
            'long_call': {'optimal': (21, 45), 'good': (14, 21), 'avoid': (0, 7)},
            'long_put': {'optimal': (21, 45), 'good': (14, 21), 'avoid': (0, 7)},
            'short_call': {'optimal': (7, 14), 'good': (3, 7), 'avoid': (30, 365)},
            'short_put': {'optimal': (7, 14), 'good': (3, 7), 'avoid': (30, 365)},
            'call_spread': {'optimal': (30, 60), 'good': (14, 30), 'avoid': (0, 7)},
            'put_spread': {'optimal': (30, 60), 'good': (14, 30), 'avoid': (0, 7)},
            'straddle': {'optimal': (30, 45), 'good': (14, 30), 'avoid': (0, 3)},
            'strangle': {'optimal': (30, 45), 'good': (14, 30), 'avoid': (0, 3)},
            'iron_condor': {'optimal': (45, 60), 'good': (30, 45), 'avoid': (0, 14)}
        }
        
        rules = dte_rules.get(strategy_type, dte_rules['long_call'])
        
        if rules['optimal'][0] <= dte <= rules['optimal'][1]:
            return 80, f"Optimal DTE ({dte}) for {strategy_type}"
        elif rules['good'][0] <= dte <= rules['good'][1]:
            return 60, f"Good DTE ({dte}) for {strategy_type}"
        elif rules['avoid'][0] <= dte <= rules['avoid'][1]:
            return 20, f"Poor DTE ({dte}) for {strategy_type}"
        else:
            return 40, f"Acceptable DTE ({dte}) for {strategy_type}"
    
    def _score_by_iv(self, strategy_type: str, iv_percentile: float) -> Tuple[int, str]:
        """Score based on Implied Volatility percentile."""
        if 'long' in strategy_type:  # Long options (buy calls/puts)
            if iv_percentile < 30:
                return 70, f"Low IV ({iv_percentile}%) - good for buying options"
            elif iv_percentile > 70:
                return 30, f"High IV ({iv_percentile}%) - expensive for buying"
            else:
                return 50, f"Medium IV ({iv_percentile}%) - neutral for buying"
        else:  # Short options (sell calls/puts, spreads)
            if iv_percentile > 70:
                return 70, f"High IV ({iv_percentile}%) - good for selling premium"
            elif iv_percentile < 30:
                return 30, f"Low IV ({iv_percentile}%) - poor premium for selling"
            else:
                return 50, f"Medium IV ({iv_percentile}%) - neutral for selling"
    
    def _score_by_day(self, day: str, strategy_type: str) -> Tuple[int, str]:
        """Score based on day of week."""
        day_weights = {
            'Monday': {'weight': 10, 'reason': 'Fresh week, range expansion possible'},
            'Tuesday': {'weight': 20, 'reason': 'Finnifty expiry day volatility'},
            'Wednesday': {'weight': 40, 'reason': 'Banknifty expiry day - high volatility'},
            'Thursday': {'weight': 30, 'reason': 'Nifty expiry day - systematic moves'},
            'Friday': {'weight': 20, 'reason': 'Weekend positioning, option decay'},
            'Saturday': {'weight': 0, 'reason': 'Market closed'},
            'Sunday': {'weight': 0, 'reason': 'Market closed'}
        }
        
        day_info = day_weights.get(day, {'weight': 10, 'reason': 'Normal trading day'})
        
        # Special adjustments for strategies
        if strategy_type in ['straddle', 'strangle'] and day == 'Wednesday':
            extra_weight = 10
            day_info['reason'] += ' - Good for volatility plays'
        elif 'spread' in strategy_type and day in ['Monday', 'Tuesday']:
            extra_weight = 5
            day_info['reason'] += ' - Good for time decay plays'
        else:
            extra_weight = 0
        
        return day_info['weight'] + extra_weight, day_info['reason']
    
    def _score_by_regime(self, regime: str, strategy_type: str) -> Tuple[int, str]:
        """Score based on market regime."""
        regime_scores = {
            'BULL_TREND': {
                'long_call': 20, 'long_put': -20,
                'short_call': -10, 'short_put': 10,
                'call_spread': 15, 'put_spread': -15
            },
            'BEAR_TREND': {
                'long_call': -20, 'long_put': 20,
                'short_call': 10, 'short_put': -10,
                'call_spread': -15, 'put_spread': 15
            },
            'SIDEWAYS': {
                'straddle': -10, 'strangle': -10,
                'iron_condor': 20, 'credit_spread': 15
            },
            'HIGH_VOLATILITY': {
                'long_call': -15, 'long_put': -15,
                'short_call': 20, 'short_put': 20,
                'straddle': -20, 'strangle': -20
            },
            'LOW_VOLATILITY': {
                'long_call': 10, 'long_put': 10,
                'short_call': -15, 'short_put': -15,
                'straddle': 15, 'strangle': 15
            }
        }
        
        score = regime_scores.get(regime, {}).get(strategy_type, 0)
        
        if score > 0:
            reason = f"Favorable in {regime} market"
        elif score < 0:
            reason = f"Unfavorable in {regime} market"
        else:
            reason = f"Neutral in {regime} market"
        
        return score, reason
    
    def _get_optimal_dte_range(self, strategy_type: str) -> str:
        """Get optimal DTE range for strategy."""
        ranges = {
            'long_call': '21-45 DTE',
            'long_put': '21-45 DTE',
            'short_call': '7-14 DTE',
            'short_put': '7-14 DTE',
            'call_spread': '30-60 DTE',
            'put_spread': '30-60 DTE',
            'straddle': '30-45 DTE',
            'strangle': '30-45 DTE',
            'iron_condor': '45-60 DTE'
        }
        return ranges.get(strategy_type, '21-45 DTE')
    
    def _get_best_day_for_strategy(self, strategy_type: str) -> str:
        """Get best day of week for strategy."""
        best_days = {
            'long_call': 'Tuesday/Wednesday',
            'long_put': 'Tuesday/Wednesday',
            'short_call': 'Wednesday/Thursday',
            'short_put': 'Wednesday/Thursday',
            'straddle': 'Monday/Tuesday',
            'strangle': 'Monday/Tuesday',
            'call_spread': 'Monday/Tuesday',
            'put_spread': 'Monday/Tuesday',
            'iron_condor': 'Monday'
        }
        return best_days.get(strategy_type, 'Wednesday')
    
    def _get_best_time_of_day(self, strategy_type: str) -> str:
        """Get best time of day for strategy."""
        best_times = {
            'long_call': '10:00-11:00 AM',
            'long_put': '10:00-11:00 AM',
            'short_call': '2:00-3:00 PM',
            'short_put': '2:00-3:00 PM',
            'straddle': '9:30-10:30 AM',
            'strangle': '9:30-10:30 AM',
            'spread': '11:00 AM-12:00 PM'
        }
        return best_times.get(strategy_type, '10:00-11:00 AM')
    
    def generate_expiry_day_strategy(
        self,
        symbol: str,
        current_price: float,
        max_pain: float,
        iv_percentile: float,
        pcr: float = 1.0
    ) -> Dict:
        """
        Generate detailed expiry day trading strategy.
        """
        # Get symbol schedule
        schedule = getattr(ExpirySchedule, symbol, ExpirySchedule.NIFTY_50)
        expiry_day = schedule.get('weekly_expiry', 'Thursday')
        
        # Base strategies
        base_strategies = {
            'NIFTY': {
                'morning_9_30_11_30': {
                    'name': 'Gamma Scalping',
                    'action': 'Trade ATM options for gamma changes',
                    'position_size': '30% of daily capital',
                    'stop_loss': '10 points NIFTY',
                    'profit_target': '15-20 points',
                    'risk_level': 'MEDIUM',
                    'suitable_for': 'Experienced traders',
                    'greeks_focus': 'Gamma, Theta'
                },
                'afternoon_1_00_3_00': {
                    'name': 'Max Pain Play',
                    'action': 'Trade towards max pain level',
                    'position_size': '20% of daily capital',
                    'stop_loss': '15 points',
                    'profit_target': '25-30 points',
                    'risk_level': 'HIGH',
                    'suitable_for': 'Advanced traders',
                    'notes': 'Monitor OI changes closely'
                },
                'final_hour_2_30_3_30': {
                    'name': 'Theta Burn Harvest',
                    'action': 'Sell OTM options in last hour',
                    'position_size': '10% of daily capital',
                    'stop_loss': '5 points',
                    'profit_target': '5-10 points in 60 mins',
                    'risk_level': 'VERY_HIGH',
                    'suitable_for': 'Professional traders only',
                    'warning': 'Extreme gamma risk in last 15 minutes'
                }
            },
            'BANKNIFTY': {
                'special_note': 'Higher volatility than NIFTY',
                'recommended_strategy': 'Straddle/Strangle selling after RBI policy',
                'avoid': 'Naked buying in last 2 hours',
                'risk_multiplier': 1.5
            },
            'FINNIFTY': {
                'characteristics': 'Lower liquidity, wider spreads',
                'strategy': 'Focus on calendar spreads',
                'best_time': 'First 2 hours',
                'avoid': 'Last hour due to liquidity issues'
            }
        }
        
        symbol_key = symbol.split('_')[0] if '_' in symbol else symbol
        strategies = base_strategies.get(symbol_key, base_strategies['NIFTY'])
        
        # Adjust based on IV
        if iv_percentile > 70:
            strategies['iv_adjustment'] = 'Reduce position size by 50% - high IV'
            strategies['risk_level'] = 'VERY_HIGH'
        elif iv_percentile < 30:
            strategies['iv_adjustment'] = 'Increase position size by 25% - low IV'
            strategies['risk_level'] = 'MEDIUM'
        
        # Adjust based on PCR
        if pcr > 1.5:
            strategies['pcr_signal'] = 'Bearish sentiment - consider put selling'
        elif pcr < 0.7:
            strategies['pcr_signal'] = 'Bullish sentiment - consider call selling'
        
        # Max pain adjustment
        distance_to_max_pain = abs(current_price - max_pain) / current_price
        if distance_to_max_pain < 0.01:  # Within 1%
            strategies['max_pain_alert'] = 'Price likely to pin near max pain'
            strategies['pinning_probability'] = 'HIGH'
        elif distance_to_max_pain < 0.02:  # Within 2%
            strategies['max_pain_alert'] = 'Moderate pinning probability'
            strategies['pinning_probability'] = 'MEDIUM'
        
        # Time-based adjustments
        current_time = datetime.now()
        current_hour = current_time.hour
        
        if current_hour < 10:
            strategies['current_phase'] = 'Pre-opening'
            strategies['recommended_action'] = 'Plan trades, set alerts'
        elif current_hour < 12:
            strategies['current_phase'] = 'Morning session'
            strategies['recommended_action'] = 'Execute planned trades'
        elif current_hour < 14:
            strategies['current_phase'] = 'Afternoon session'
            strategies['recommended_action'] = 'Adjust positions, trail stops'
        elif current_hour < 15:
            strategies['current_phase'] = 'Final hour'
            strategies['recommended_action'] = 'Reduce exposure, prepare to close'
        else:
            strategies['current_phase'] = 'Post-market'
            strategies['recommended_action'] = 'Review, plan for next day'
        
        return strategies
    
    def get_rollover_recommendation(
        self,
        current_position: Dict,
        current_dte: int,
        current_pnl_percent: float,
        iv_percentile: float,
        market_regime: str
    ) -> Dict:
        """
        Generate rollover recommendation for options position.
        """
        roll_required = False
        reasons = []
        actions = []
        
        # Rule 1: DTE-based roll
        if current_dte <= 7:
            roll_required = True
            reasons.append(f"Only {current_dte} DTE remaining - high theta decay")
            actions.append({
                'action': 'ROLL_OUT',
                'suggested_new_dte': 21,
                'reason': 'Roll to 21 DTE for better theta decay profile'
            })
        
        # Rule 2: Profit-based roll
        if current_pnl_percent >= 50:
            roll_required = True
            reasons.append(f"Profit target achieved ({current_pnl_percent}%)")
            actions.append({
                'action': 'TAKE_PROFIT_AND_ROLL',
                'suggested_action': 'Book profits and put on new trade',
                'reason': 'Profit target reached'
            })
        
        # Rule 3: Loss-based roll
        if current_pnl_percent <= -30:
            roll_required = True
            reasons.append(f"Loss threshold breached ({current_pnl_percent}%)")
            actions.append({
                'action': 'ROLL_TO_REDUCE_RISK',
                'suggested_action': 'Roll down and out for credit if possible',
                'reason': 'Limit further losses'
            })
        
        # Rule 4: IV-based roll
        if 'short' in current_position.get('strategy_type', '') and iv_percentile < 30:
            roll_required = True
            reasons.append(f"Low IV ({iv_percentile}%) - poor premium for short positions")
            actions.append({
                'action': 'ROLL_FOR_BETTER_CREDIT',
                'suggested_action': 'Wait for IV expansion or roll to different strike',
                'reason': 'Low IV environment'
            })
        
        # Rule 5: Regime-based roll
        if market_regime == 'HIGH_VOLATILITY' and current_dte <= 14:
            roll_required = True
            reasons.append(f"High volatility regime - reduce gamma risk")
            actions.append({
                'action': 'ROLL_TO_LOWER_GAMMA',
                'suggested_action': 'Roll to further expiry or different strikes',
                'reason': 'Reduce gamma exposure in high vol'
            })
        
        if roll_required:
            return {
                'roll_required': True,
                'reasons': reasons,
                'actions': actions,
                'urgency': 'HIGH' if current_dte <= 3 else 'MEDIUM',
                'optimal_timing': self._get_rollover_timing(current_dte),
                'suggested_strikes': self._calculate_rollover_strikes(current_position)
            }
        else:
            return {
                'roll_required': False,
                'reason': 'Position healthy, no roll needed',
                'suggested_monitoring': f"Monitor at {current_dte - 7} DTE if still holding"
            }
    
    def _get_rollover_timing(self, current_dte: int) -> str:
        """Get optimal timing for rollover."""
        if current_dte <= 3:
            return 'IMMEDIATE - within today'
        elif current_dte <= 7:
            return 'WITHIN 2 DAYS'
        elif current_dte <= 14:
            return 'THIS WEEK'
        else:
            return 'NEXT WEEK'
    
    def _calculate_rollover_strikes(self, position: Dict) -> List[Dict]:
        """Calculate suggested rollover strikes."""
        current_strike = position.get('strike', 0)
        current_type = position.get('option_type', 'call')
        current_expiry = position.get('expiry')
        
        suggestions = []
        
        # Roll to same strike, later expiry
        suggestions.append({
            'type': 'SAME_STRIKE_LATER_EXPIRY',
            'strike': current_strike,
            'expiry_offset': '+7 days',
            'reason': 'Maintain same strike, extend time',
            'expected_credit_debit': 'Small debit usually'
        })
        
        # Roll to further OTM strike for credit
        if current_type == 'call':
            new_strike = current_strike * 1.02  # 2% higher
            suggestions.append({
                'type': 'ROLL_UP_AND_OUT',
                'strike': round(new_strike / 50) * 50,  # Round to nearest 50
                'expiry_offset': '+14 days',
                'reason': 'Collect credit, reduce delta risk',
                'expected_credit_debit': 'Credit if IV not too low'
            })
        elif current_type == 'put':
            new_strike = current_strike * 0.98  # 2% lower
            suggestions.append({
                'type': 'ROLL_DOWN_AND_OUT',
                'strike': round(new_strike / 50) * 50,
                'expiry_offset': '+14 days',
                'reason': 'Collect credit, reduce assignment risk',
                'expected_credit_debit': 'Credit if IV not too low'
            })
        
        return suggestions
    
    def get_time_based_alerts(self, symbol: str) -> List[Dict]:
        """
        Generate time-based alerts for options trading.
        """
        current_time = datetime.now()
        alerts = []
        
        # Get next expiry
        next_expiry = None
        if symbol in self.expiry_dates and self.expiry_dates[symbol]:
            next_expiry = min([d for d in self.expiry_dates[symbol] if d >= current_time.date()])
        
        if next_expiry:
            days_to_expiry = (next_expiry - current_time.date()).days
            
            # Expiry alerts
            if days_to_expiry == 7:
                alerts.append({
                    'type': 'EXPIRY',
                    'message': f'{symbol} expiry in 7 days - theta acceleration begins',
                    'priority': 'MEDIUM',
                    'action': 'Review positions, consider adjustments'
                })
            elif days_to_expiry == 3:
                alerts.append({
                    'type': 'EXPIRY',
                    'message': f'{symbol} expiry in 3 days - super theta acceleration',
                    'priority': 'HIGH',
                    'action': 'Reduce gamma exposure, consider rolling'
                })
            elif days_to_expiry == 1:
                alerts.append({
                    'type': 'EXPIRY',
                    'message': f'{symbol} expiry tomorrow - maximum theta decay',
                    'priority': 'HIGH',
                    'action': 'Close or hedge positions, avoid new entries'
                })
            elif days_to_expiry == 0:
                alerts.append({
                    'type': 'EXPIRY',
                    'message': f'{symbol} EXPIRY TODAY - extreme moves possible',
                    'priority': 'CRITICAL',
                    'action': 'Monitor closely, close positions before 3:00 PM'
                })
        
        # Holiday alerts
        holiday_info = self.get_days_to_next_holiday()
        if holiday_info['days_to_holiday'] <= 3:
            alerts.append({
                'type': 'HOLIDAY',
                'message': f"Holiday ({holiday_info['holiday_name']}) in {holiday_info['days_to_holiday']} days",
                'priority': 'MEDIUM',
                'action': 'Expect IV expansion, adjust positions'
            })
        
        # Time of day alerts
        current_hour = current_time.hour
        current_minute = current_time.minute
        
        if current_hour == 9 and current_minute >= 15 and current_minute <= 30:
            alerts.append({
                'type': 'MARKET_OPEN',
                'message': 'Market just opened - high volatility expected',
                'priority': 'MEDIUM',
                'action': 'Wait for opening range to establish'
            })
        elif current_hour == 14 and current_minute >= 30:
            alerts.append({
                'type': 'FINAL_HOUR',
                'message': 'Final trading hour started',
                'priority': 'HIGH',
                'action': 'Prepare to close positions, avoid new entries'
            })
        elif current_hour == 15 and current_minute >= 15:
            alerts.append({
                'type': 'LAST_15_MINUTES',
                'message': 'Last 15 minutes - extreme gamma risk',
                'priority': 'CRITICAL',
                'action': 'Close all positions, market orders only'
            })
        
        return alerts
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
