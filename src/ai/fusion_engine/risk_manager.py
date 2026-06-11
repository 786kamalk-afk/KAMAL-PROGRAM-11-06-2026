import torch
import torch.nn as nn
import torch.optim as optim
import math
import random

# -*- coding: utf-8 -*-
"""
Risk management: position sizing, drawdown control, etc.
"""
import numpy as np
import pandas as pd
from typing import Any, Dict, List, Optional, Tuple
from datetime import datetime, timedelta
import logging

logger = logging.getLogger(__name__)

class RiskManager:
    """Manage trading risk and position sizing"""
    
    def __init__(self, 
                 max_drawdown_pct: float = 20.0,
                 max_position_pct: float = 10.0,
                 max_portfolio_risk_pct: float = 2.0):
        
        self.max_drawdown_pct = max_drawdown_pct
        self.max_position_pct = max_position_pct
        self.max_portfolio_risk_pct = max_portfolio_risk_pct
        
        self.risk_metrics = {
            'current_drawdown': 0.0,
            'peak_capital': 0.0,
            'daily_pnl': [],
            'var_95': 0.0,
            'exposure_limit': 0.0
        }
    
    def calculate_position_size(self,
                              entry_price: float,
                              stop_loss: float,
                              account_size: float,
                              risk_per_trade_pct: float = 2.0) -> Tuple[float, float]:
        """
        Calculate optimal position size based on risk
        
        Returns:
            Tuple of (quantity, position_value)
        """
        
        # Risk per share
        risk_per_share = abs(entry_price - stop_loss)
        
        if risk_per_share == 0:
            return 0.0, 0.0
        
        # Total risk amount
        total_risk = account_size * (risk_per_trade_pct / 100)
        
        # Number of shares
        num_shares = total_risk / risk_per_share
        
        # Position value
        position_value = num_shares * entry_price
        
        # Apply position size limits
        max_position_value = account_size * (self.max_position_pct / 100)
        
        if position_value > max_position_value:
            num_shares = max_position_value / entry_price
            position_value = max_position_value
        
        # Ensure we don't exceed available capital
        if position_value > account_size * 0.5:  # Max 50% of account
            num_shares = (account_size * 0.5) / entry_price
            position_value = account_size * 0.5
        
        return round(num_shares, 2), round(position_value, 2)
    
    def calculate_stop_loss(self,
                          entry_price: float,
                          position_type: str,
                          volatility: float,
                          atr: float,
                          support_level: Optional[float] = None,
                          resistance_level: Optional[float] = None) -> float:
        """
        Calculate optimal stop loss
        
        Args:
            entry_price: Entry price
            position_type: 'LONG' or 'SHORT'
            volatility: Current volatility
            atr: Average True Range
            support_level: Nearest support (for LONG)
            resistance_level: Nearest resistance (for SHORT)
        """
        
        if position_type == 'LONG':
            # Method 1: ATR based
            atr_stop = entry_price - (atr * 1.5)
            
            # Method 2: Percentage based
            pct_stop = entry_price * (1 - 0.02)  # 2% stop
            
            # Method 3: Support level based
            support_stop = None
            if support_level:
                support_stop = support_level * 0.99  # 1% below support
            
            # Choose the most conservative (highest) stop
            possible_stops = [atr_stop, pct_stop]
            if support_stop:
                possible_stops.append(support_stop)
            
            stop_loss = max(possible_stops)
        
        else:  # SHORT
            # Method 1: ATR based
            atr_stop = entry_price + (atr * 1.5)
            
            # Method 2: Percentage based
            pct_stop = entry_price * (1 + 0.02)  # 2% stop
            
            # Method 3: Resistance level based
            resistance_stop = None
            if resistance_level:
                resistance_stop = resistance_level * 1.01  # 1% above resistance
            
            # Choose the most conservative (lowest) stop
            possible_stops = [atr_stop, pct_stop]
            if resistance_stop:
                possible_stops.append(resistance_stop)
            
            stop_loss = min(possible_stops)
        
        return round(stop_loss, 2)
    
    def calculate_take_profit(self,
                            entry_price: float,
                            stop_loss: float,
                            risk_reward_ratio: float = 2.0,
                            resistance_level: Optional[float] = None,
                            support_level: Optional[float] = None) -> float:
        """
        Calculate take profit level
        
        Args:
            entry_price: Entry price
            stop_loss: Stop loss price
            risk_reward_ratio: Desired R:R ratio
            resistance_level: Nearest resistance (for LONG)
            support_level: Nearest support (for SHORT)
        """
        
        # Risk amount
        risk = abs(entry_price - stop_loss)
        
        # Base target from risk:reward
        if entry_price > stop_loss:  # LONG
            base_target = entry_price + (risk * risk_reward_ratio)
            
            # Use resistance if available and reasonable
            if resistance_level and resistance_level > entry_price:
                take_profit = min(base_target, resistance_level)
            else:
                take_profit = base_target
        
        else:  # SHORT
            base_target = entry_price - (risk * risk_reward_ratio)
            
            # Use support if available and reasonable
            if support_level and support_level < entry_price:
                take_profit = max(base_target, support_level)
            else:
                take_profit = base_target
        
        return round(take_profit, 2)
    
    def check_drawdown_limits(self, current_capital: float, 
                            peak_capital: float) -> bool:
        """Check if drawdown exceeds limits"""
        
        if peak_capital == 0:
            return True
        
        drawdown_pct = ((peak_capital - current_capital) / peak_capital) * 100
        
        self.risk_metrics['current_drawdown'] = drawdown_pct
        self.risk_metrics['peak_capital'] = max(peak_capital, current_capital)
        
        if drawdown_pct > self.max_drawdown_pct:
            logger.warning(f"Drawdown {drawdown_pct:.1f}% exceeds limit {self.max_drawdown_pct}%")
            return False
        
        return True
    
    def calculate_var(self, returns: List[float], confidence: float = 0.95) -> float:
        """Calculate Value at Risk"""
        
        if not returns:
            return 0.0
        
        returns_array = np.array(returns)
        var = np.percentile(returns_array, (1 - confidence) * 100)
        
        self.risk_metrics['var_95'] = var
        
        return var
    
    def calculate_max_position_exposure(self, 
                                      account_size: float,
                                      volatility: float,
                                      correlation_matrix: Optional[pd.DataFrame] = None) -> float:
        """Calculate maximum position exposure based on portfolio risk"""
        
        # Base exposure limit
        base_exposure = account_size * (self.max_portfolio_risk_pct / 100)
        
        # Adjust for volatility
        if volatility > 0.02:  # High volatility
            exposure = base_exposure * 0.7
        elif volatility < 0.01:  # Low volatility
            exposure = base_exposure * 1.3
        else:
            exposure = base_exposure
        
        self.risk_metrics['exposure_limit'] = exposure
        
        return exposure
    
    def should_reduce_exposure(self,
                             current_exposure: float,
                             account_size: float,
                             recent_losses: int,
                             market_regime: str) -> bool:
        """Determine if exposure should be reduced"""
        
        # Check exposure limit
        exposure_pct = (current_exposure / account_size) * 100
        if exposure_pct > self.max_position_pct:
            return True
        
        # Check consecutive losses
        if recent_losses >= 3:
            return True
        
        # Check market regime
        if market_regime in ['BEAR', 'CRASH', 'VOLATILE']:
            return True
        
        # Check drawdown
        if self.risk_metrics['current_drawdown'] > (self.max_drawdown_pct * 0.7):
            return True
        
        return False
    
    def generate_risk_report(self) -> Dict[str, Any]:
        """Generate comprehensive risk report"""
        
        return {
            'risk_metrics': self.risk_metrics,
            'limits': {
                'max_drawdown_pct': self.max_drawdown_pct,
                'max_position_pct': self.max_position_pct,
                'max_portfolio_risk_pct': self.max_portfolio_risk_pct
            },
            'current_status': {
                'within_limits': self.risk_metrics['current_drawdown'] < self.max_drawdown_pct,
                'exposure_ok': True,  # Would need actual exposure data
                'var_acceptable': abs(self.risk_metrics['var_95']) < 0.05  # VAR < 5%
            },
            'timestamp': datetime.now()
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
