import torch
import torch.nn as nn
import torch.optim as optim
import random

# -*- coding: utf-8 -*-
"""
Specialized adapter for Commodity and F&O trading
"""
import pandas as pd
import numpy as np
from typing import Dict, List, Optional, Any
from datetime import datetime, timedelta
import logging
from enum import Enum

logger = logging.getLogger(__name__)

class InstrumentType(Enum):
    EQUITY = "equity"
    COMMODITY = "commodity"
    FUTURES = "futures"
    OPTIONS = "options"
    CURRENCY = "currency"
    INDEX = "index"

class CommodityFNOAdapter:
    """Adapter for Commodity and F&O specific trading logic"""
    
    def __init__(self):
        self.instrument_config = self._load_instrument_config()
        
    def _load_instrument_config(self) -> Dict[str, Dict]:
        """Load instrument specific configuration"""
        return {
            "COMMODITY": {
                "lot_size": {
                    "GOLD": 100,      # grams
                    "SILVER": 5000,   # grams
                    "CRUDEOIL": 100,  # barrels
                    "NATURALGAS": 1250,  # MMBtu
                    "COPPER": 2500,   # kg
                    "ZINC": 5000,     # kg
                    "LEAD": 5000,     # kg
                    "ALUMINIUM": 5000 # kg
                },
                "margin_requirements": {
                    "GOLD": 0.10,      # 10% margin
                    "SILVER": 0.12,    # 12% margin
                    "CRUDEOIL": 0.15,  # 15% margin
                    "NATURALGAS": 0.20 # 20% margin
                },
                "trading_hours": {
                    "start": "09:00",
                    "end": "23:30",
                    "break_start": "17:00",
                    "break_end": "17:15"
                },
                "volatility_multiplier": 1.5,  # Higher volatility than equities
                "position_size_multiplier": 0.7  # Smaller positions due to higher risk
            },
            "FUTURES": {
                "expiry_cycles": {
                    "NEAR": 1,      # Near month
                    "NEXT": 2,      # Next month
                    "FAR": 3        # Far month
                },
                "rollover_days": 5,  # Days before expiry to rollover
                "basis_risk_adjustment": True,
                "carry_cost_adjustment": True
            },
            "OPTIONS": {
                "greeks_enabled": True,
                "iv_surface_adjustment": True,
                "time_decay_factor": 2.0,  # Theta adjustment
                "volatility_smile": True
            }
        }
    
    def adapt_for_instrument(self,
                           symbol: str,
                           fused_decision: Dict[str, Any],
                           market_data: pd.DataFrame,
                           instrument_type: InstrumentType) -> Dict[str, Any]:
        """
        Adapt trading decision for specific instrument type
        """
        adapted_decision = fused_decision.copy()
        
        if instrument_type == InstrumentType.COMMODITY:
            adapted_decision = self._adapt_for_commodity(
                symbol, adapted_decision, market_data
            )
        
        elif instrument_type == InstrumentType.FUTURES:
            adapted_decision = self._adapt_for_futures(
                symbol, adapted_decision, market_data
            )
        
        elif instrument_type == InstrumentType.OPTIONS:
            adapted_decision = self._adapt_for_options(
                symbol, adapted_decision, market_data
            )
        
        elif instrument_type == InstrumentType.CURRENCY:
            adapted_decision = self._adapt_for_currency(
                symbol, adapted_decision, market_data
            )
        
        # Common adjustments for all derivatives
        if instrument_type in [InstrumentType.FUTURES, InstrumentType.OPTIONS]:
            adapted_decision = self._apply_derivative_adjustments(
                symbol, adapted_decision, market_data, instrument_type
            )
        
        return adapted_decision
    
    def _adapt_for_commodity(self,
                           symbol: str,
                           decision: Dict[str, Any],
                           market_data: pd.DataFrame) -> Dict[str, Any]:
        """Adapt for commodity specific factors"""
        
        # Extract commodity type from symbol
        commodity_type = self._extract_commodity_type(symbol)
        config = self.instrument_config["COMMODITY"]
        
        # Adjust position size for higher volatility
        if decision.get('recommended_position_size'):
            decision['recommended_position_size'] *= config['position_size_multiplier']
        
        # Adjust stop loss for commodity volatility
        if decision.get('stop_loss') and decision.get('entry_price'):
            current_volatility = market_data['close'].pct_change().std() * np.sqrt(252)
            commodity_vol_multiplier = config.get('volatility_multiplier', 1.5)
            
            # Wider stops for commodities
            if decision['signal'] in ['BUY', 'STRONG_BUY']:
                decision['stop_loss'] = decision['entry_price'] * (
                    1 - (0.02 * commodity_vol_multiplier)  # 3% stop instead of 2%
                )
            else:
                decision['stop_loss'] = decision['entry_price'] * (
                    1 + (0.02 * commodity_vol_multiplier)
                )
        
        # Add lot size information
        lot_size = config['lot_size'].get(commodity_type, 100)
        decision['lot_size'] = lot_size
        decision['instrument_type'] = 'COMMODITY'
        decision['commodity_type'] = commodity_type
        
        # Check trading hours
        current_time = datetime.now().time()
        trading_hours = config['trading_hours']
        
        # Convert string times to time objects
        start_time = datetime.strptime(trading_hours['start'], '%H:%M').time()
        end_time = datetime.strptime(trading_hours['end'], '%H:%M').time()
        
        if trading_hours.get('break_start'):
            break_start = datetime.strptime(trading_hours['break_start'], '%H:%M').time()
            break_end = datetime.strptime(trading_hours['break_end'], '%H:%M').time()
            
            if (current_time >= break_start and current_time <= break_end):
                decision['trading_status'] = 'MARKET_BREAK'
                decision['execution_priority'] = 1  # Lowest priority during break
            elif start_time <= current_time <= end_time:
                decision['trading_status'] = 'MARKET_OPEN'
            else:
                decision['trading_status'] = 'MARKET_CLOSED'
                decision['execution_priority'] = 1
        
        return decision
    
    def _adapt_for_futures(self,
                          symbol: str,
                          decision: Dict[str, Any],
                          market_data: pd.DataFrame) -> Dict[str, Any]:
        """Adapt for futures specific factors"""
        
        config = self.instrument_config["FUTURES"]
        
        # Check expiry and rollover
        days_to_expiry = self._get_days_to_expiry(symbol)
        
        if days_to_expiry <= config['rollover_days']:
            decision['expiry_status'] = 'NEAR_EXPIRY'
            decision['rollover_recommended'] = True
            # Reduce position size near expiry
            if decision.get('recommended_position_size'):
                decision['recommended_position_size'] *= 0.5
        
        # Adjust for basis risk (spot-futures difference)
        if config['basis_risk_adjustment']:
            basis_risk = self._calculate_basis_risk(symbol, market_data)
            if abs(basis_risk) > 0.02:  # More than 2% basis
                decision['basis_risk'] = basis_risk
                # Adjust target prices
                if decision.get('price_target'):
                    decision['price_target'] *= (1 + basis_risk)
        
        # Adjust for carry cost
        if config['carry_cost_adjustment']:
            carry_cost = self._estimate_carry_cost(symbol)
            decision['carry_cost_pct'] = carry_cost
        
        decision['instrument_type'] = 'FUTURES'
        decision['days_to_expiry'] = days_to_expiry
        
        return decision
    
    def _adapt_for_options(self,
                          symbol: str,
                          decision: Dict[str, Any],
                          market_data: pd.DataFrame) -> Dict[str, Any]:
        """Adapt for options specific factors"""
        
        config = self.instrument_config["OPTIONS"]
        
        # Extract option details
        option_details = self._parse_option_symbol(symbol)
        if not option_details:
            return decision
        
        strike = option_details['strike']
        option_type = option_details['type']  # CALL or PUT
        expiry = option_details['expiry']
        
        # Calculate Greeks if enabled
        if config['greeks_enabled']:
            greeks = self._calculate_option_greeks(
                symbol, market_data, strike, option_type, expiry
            )
            decision['greeks'] = greeks
            
            # Adjust based on delta
            if 'delta' in greeks:
                # Scale position size by delta for equivalent spot exposure
                delta = abs(greeks['delta'])
                if decision.get('recommended_position_size'):
                    decision['recommended_position_size'] /= delta
        
        # Adjust for time decay (theta)
        if config['time_decay_factor']:
            days_to_expiry = (expiry - datetime.now()).days
            if days_to_expiry < 7:  # Last week
                # Increase urgency for short-dated options
                decision['execution_priority'] = min(10, decision.get('execution_priority', 5) + 2)
        
        # Volatility smile adjustment
        if config['volatility_smile']:
            iv_adjustment = self._calculate_iv_smile_adjustment(symbol, strike)
            if iv_adjustment:
                decision['iv_adjustment'] = iv_adjustment
                if decision.get('confidence'):
                    decision['confidence'] *= (1 - abs(iv_adjustment))
        
        decision['instrument_type'] = 'OPTIONS'
        decision['option_type'] = option_type
        decision['strike_price'] = strike
        decision['expiry_date'] = expiry
        
        return decision
    
    def _adapt_for_currency(self,
                           symbol: str,
                           decision: Dict[str, Any],
                           market_data: pd.DataFrame) -> Dict[str, Any]:
        """Adapt for currency (forex) specific factors"""
        
        # Forex specific adjustments
        # Higher leverage, different risk management
        
        # Adjust position size for forex (higher leverage typically allowed)
        if decision.get('recommended_position_size'):
            decision['recommended_position_size'] *= 2.0  # Double position size
        
        # Tighter stops for forex (due to higher leverage)
        if decision.get('stop_loss') and decision.get('entry_price'):
            if decision['signal'] in ['BUY', 'STRONG_BUY']:
                decision['stop_loss'] = decision['entry_price'] * 0.995  # 0.5% stop
            else:
                decision['stop_loss'] = decision['entry_price'] * 1.005
        
        # Check for major economic events
        economic_events = self._get_upcoming_economic_events(symbol)
        if economic_events:
            decision['economic_events'] = economic_events
            # Reduce position size before major events
            for event in economic_events:
                if event['impact'] == 'HIGH':
                    if decision.get('recommended_position_size'):
                        decision['recommended_position_size'] *= 0.5
        
        decision['instrument_type'] = 'CURRENCY'
        decision['currency_pair'] = symbol
        
        return decision
    
    def _apply_derivative_adjustments(self,
                                    symbol: str,
                                    decision: Dict[str, Any],
                                    market_data: pd.DataFrame,
                                    instrument_type: InstrumentType) -> Dict[str, Any]:
        """Apply common adjustments for all derivatives"""
        
        # Higher margin requirements for derivatives
        decision['margin_required'] = True
        
        # Mark-to-market adjustments
        decision['mtm_adjustment'] = True
        
        # Higher risk for derivatives
        if decision.get('risk_adjustment_factor'):
            decision['risk_adjustment_factor'] *= 1.5
        
        # Lower position limits for derivatives
        if decision.get('recommended_position_size'):
            decision['recommended_position_size'] *= 0.6  # 60% of equity position
        
        # Additional risk metrics for derivatives
        decision['derivative_risk_metrics'] = {
            'gamma_risk': self._calculate_gamma_risk(symbol, market_data),
            'vega_risk': self._calculate_vega_risk(symbol, market_data),
            'liquidity_score': self._calculate_liquidity_score(symbol, market_data)
        }
        
        return decision
    
    def _extract_commodity_type(self, symbol: str) -> str:
        """Extract commodity type from symbol"""
        # Example symbols: GOLD_DEC24, SILVER_JAN25, CRUDEOIL_NOV24
        import re
        
        # Match commodity prefix
        patterns = {
            'GOLD': r'^GOLD',
            'SILVER': r'^SILVER',
            'CRUDEOIL': r'^CRUDEOIL|^CRUDE',
            'NATURALGAS': r'^NATURALGAS|^NATGAS',
            'COPPER': r'^COPPER',
            'ZINC': r'^ZINC',
            'LEAD': r'^LEAD',
            'ALUMINIUM': r'^ALUMINIUM|^ALUM'
        }
        
        for commodity, pattern in patterns.items():
            if re.match(pattern, symbol, re.IGNORECASE):
                return commodity.upper()
        
        return 'UNKNOWN'
    
    def _get_days_to_expiry(self, symbol: str) -> int:
        """Calculate days to expiry for futures/options"""
        # This would parse expiry from symbol like NIFTY25JANFUT
        # For now, return placeholder
        try:
            # Try to extract expiry from symbol
            import re
            match = re.search(r'(\d{2})(JAN|FEB|MAR|APR|MAY|JUN|JUL|AUG|SEP|OCT|NOV|DEC)', 
                            symbol.upper())
            if match:
                day = int(match.group(1))
                month_str = match.group(2)
                
                month_map = {
                    'JAN': 1, 'FEB': 2, 'MAR': 3, 'APR': 4,
                    'MAY': 5, 'JUN': 6, 'JUL': 7, 'AUG': 8,
                    'SEP': 9, 'OCT': 10, 'NOV': 11, 'DEC': 12
                }
                
                month = month_map.get(month_str, 1)
                current_year = datetime.now().year
                
                # Handle year rollover
                expiry_date = datetime(current_year, month, day)
                if expiry_date < datetime.now():
                    expiry_date = datetime(current_year + 1, month, day)
                
                return (expiry_date - datetime.now()).days
            
        except Exception as e:
            logger.debug(f"Could not parse expiry from {symbol}: {e}")
        
        return 30  # Default
    
    def _parse_option_symbol(self, symbol: str) -> Optional[Dict]:
        """Parse option symbol to extract details"""
        # Example: NIFTY18500CE, BANKNIFTY45000PE
        try:
            import re
            
            # Pattern for Indian option symbols
            pattern = r'^([A-Z]+)(\d+)(CE|PE|CA|PA)$'
            match = re.match(pattern, symbol.upper())
            
            if match:
                underlying = match.group(1)
                strike = int(match.group(2))
                option_type = 'CALL' if match.group(3) in ['CE', 'CA'] else 'PUT'
                
                # Get expiry (simplified)
                expiry = self._get_next_thursday()
                
                return {
                    'underlying': underlying,
                    'strike': strike,
                    'type': option_type,
                    'expiry': expiry
                }
        
        except Exception as e:
            logger.error(f"Error parsing option symbol {symbol}: {e}")
        
        return None
    
    def _get_next_thursday(self) -> datetime:
        """Get next Thursday (typical expiry for Indian options)"""
        today = datetime.now()
        days_ahead = 3 - today.weekday()  # Thursday is 3
        if days_ahead <= 0:  # Target day already happened this week
            days_ahead += 7
        return today + timedelta(days=days_ahead)
    
    def _calculate_basis_risk(self, symbol: str, market_data: pd.DataFrame) -> float:
        """Calculate basis risk (spot-futures difference)"""
        # In production, you'd get spot price from different source
        # For now, simulate
        spot_price = market_data['close'].iloc[-1] * 0.99  # Assume 1% basis
        futures_price = market_data['close'].iloc[-1]
        
        return (futures_price - spot_price) / spot_price
    
    def _estimate_carry_cost(self, symbol: str) -> float:
        """Estimate carry cost for futures"""
        # Simplified: risk-free rate + storage cost - convenience yield
        risk_free_rate = 0.05  # 5% annual
        days_to_expiry = self._get_days_to_expiry(symbol)
        
        return risk_free_rate * (days_to_expiry / 365)
    
    def _calculate_option_greeks(self, symbol: str, market_data: pd.DataFrame,
                               strike: float, option_type: str, expiry: datetime) -> Dict[str, float]:
        """Calculate option Greeks"""
        # Simplified Black-Scholes calculation
        try:
            from scipy.stats import norm
            import math
            
            S = market_data['close'].iloc[-1]  # Spot price
            K = strike  # Strike price
            T = (expiry - datetime.now()).days / 365  # Time to expiry in years
            r = 0.05  # Risk-free rate
            sigma = market_data['close'].pct_change().std() * np.sqrt(252)  # Volatility
            
            if T <= 0:
                return {}
            
            d1 = (math.log(S / K) + (r + 0.5 * sigma ** 2) * T) / (sigma * math.sqrt(T))
            d2 = d1 - sigma * math.sqrt(T)
            
            if option_type == 'CALL':
                delta = norm.cdf(d1)
                gamma = norm.pdf(d1) / (S * sigma * math.sqrt(T))
                theta = (-S * norm.pdf(d1) * sigma / (2 * math.sqrt(T)) - 
                        r * K * math.exp(-r * T) * norm.cdf(d2)) / 365
                vega = S * norm.pdf(d1) * math.sqrt(T) / 100
                rho = K * T * math.exp(-r * T) * norm.cdf(d2) / 100
            else:  # PUT
                delta = norm.cdf(d1) - 1
                gamma = norm.pdf(d1) / (S * sigma * math.sqrt(T))
                theta = (-S * norm.pdf(d1) * sigma / (2 * math.sqrt(T)) + 
                        r * K * math.exp(-r * T) * norm.cdf(-d2)) / 365
                vega = S * norm.pdf(d1) * math.sqrt(T) / 100
                rho = -K * T * math.exp(-r * T) * norm.cdf(-d2) / 100
            
            return {
                'delta': delta,
                'gamma': gamma,
                'theta': theta,
                'vega': vega,
                'rho': rho,
                'iv': sigma
            }
        
        except Exception as e:
            logger.error(f"Error calculating Greeks for {symbol}: {e}")
            return {}
    
    def _calculate_iv_smile_adjustment(self, symbol: str, strike: float) -> float:
        """Calculate IV smile adjustment"""
        # Simplified: Higher IV for OTM options
        current_price = 100  # Placeholder
        moneyness = strike / current_price
        
        if moneyness < 0.9:  # Deep OTM put
            return 0.1  # 10% higher IV
        elif moneyness > 1.1:  # Deep OTM call
            return 0.1
        else:  # ATM
            return 0.0
    
    def _get_upcoming_economic_events(self, currency_pair: str) -> List[Dict]:
        """Get upcoming economic events for currency pair"""
        # This would connect to economic calendar
        # For now, return sample data
        events = []
        
        # Extract base currency (first 3 chars)
        base_currency = currency_pair[:3]
        
        # Sample events based on currency
        if base_currency in ['USD', 'EUR', 'GBP', 'JPY']:
            events.append({
                'event': 'Central Bank Meeting',
                'date': (datetime.now() + timedelta(days=2)).date(),
                'impact': 'HIGH',
                'currency': base_currency
            })
        
        return events
    
    def _calculate_gamma_risk(self, symbol: str, market_data: pd.DataFrame) -> float:
        """Calculate gamma risk for options"""
        # Simplified gamma risk calculation
        volatility = market_data['close'].pct_change().std() * np.sqrt(252)
        return volatility * 2  # Higher gamma risk for higher volatility
    
    def _calculate_vega_risk(self, symbol: str, market_data: pd.DataFrame) -> float:
        """Calculate vega risk for options"""
        # Vega risk increases with time to expiry
        days_to_expiry = self._get_days_to_expiry(symbol)
        return min(days_to_expiry / 30, 1.0)  # Normalized to 0-1
    
    def _calculate_liquidity_score(self, symbol: str, market_data: pd.DataFrame) -> float:
        """Calculate liquidity score for derivative"""
        # Based on volume and bid-ask spread
        avg_volume = market_data['volume'].mean()
        avg_price = market_data['close'].mean()
        
        # Normalize volume score (0-1)
        volume_score = min(avg_volume / 1000000, 1.0)  # Cap at 1M volume
        
        # Estimate bid-ask spread (simplified)
        spread_pct = 0.001  # 0.1% typical for liquid derivatives
        
        # Combine scores
        liquidity_score = volume_score * (1 - spread_pct * 10)
        
        return max(0, min(liquidity_score, 1))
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
