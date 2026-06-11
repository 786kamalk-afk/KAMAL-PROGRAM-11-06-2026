import torch
import torch.nn as nn
import torch.optim as optim
import math
import random

# -*- coding: utf-8 -*-
"""
Generate precise entry and exit signals
"""
import numpy as np
import pandas as pd
from typing import Dict, List, Tuple, Optional, Any
from datetime import datetime, timedelta
import logging
from enum import Enum

logger = logging.getLogger(__name__)

class SignalType(Enum):
    """Trading signal types"""
    STRONG_BUY = "STRONG_BUY"
    BUY = "BUY"
    NEUTRAL = "NEUTRAL"
    SELL = "SELL"
    STRONG_SELL = "STRONG_SELL"

class EntryExitSignalGenerator:
    """Generate precise entry and exit signals"""
    
    def __init__(self, risk_reward_ratio: float = 2.0):
        self.risk_reward_ratio = risk_reward_ratio
        self.technical_levels = TechnicalLevelsCalculator()
        
    def generate_entry_signal(self, 
                            df: pd.DataFrame,
                            symbol: str,
                            prediction: Dict,
                            market_regime: str) -> Dict[str, Any]:
        """
        Generate precise entry signal with levels
        
        Args:
            df: Market data
            symbol: Stock symbol
            prediction: Model prediction
            market_regime: Current market regime
            
        Returns:
            Entry signal with all details
        """
        current_price = df['close'].iloc[-1]
        
        # Get technical levels
        levels = self.technical_levels.identify_key_levels(df, symbol)
        
        # Determine entry price based on signal type
        entry_price = self._calculate_entry_price(
            current_price=current_price,
            prediction=prediction,
            levels=levels,
            market_regime=market_regime
        )
        
        # Calculate stop loss
        stop_loss = self._calculate_stop_loss(
            entry_price=entry_price,
            prediction=prediction,
            levels=levels,
            market_regime=market_regime
        )
        
        # Calculate take profit
        take_profit = self._calculate_take_profit(
            entry_price=entry_price,
            stop_loss=stop_loss,
            prediction=prediction,
            levels=levels,
            market_regime=market_regime
        )
        
        # Calculate position size (simplified)
        position_size = self._calculate_position_size(
            entry_price=entry_price,
            stop_loss=stop_loss,
            risk_per_trade=0.02  # 2% risk per trade
        )
        
        # Generate signal confidence
        signal_confidence = self._calculate_signal_confidence(
            prediction=prediction,
            levels=levels,
            market_regime=market_regime
        )
        
        # Determine signal type
        signal_type = self._determine_signal_type(
            prediction=prediction,
            confidence=signal_confidence
        )
        
        return {
            'symbol': symbol,
            'signal_type': signal_type.value,
            'timestamp': datetime.now(),
            'entry_price': entry_price,
            'current_price': current_price,
            'stop_loss': stop_loss,
            'take_profit': take_profit,
            'risk_reward_ratio': abs(take_profit - entry_price) / abs(entry_price - stop_loss),
            'position_size': position_size,
            'confidence': signal_confidence,
            'technical_levels': levels,
            'prediction_details': prediction,
            'market_regime': market_regime,
            'risk_per_trade_pct': 2.0
        }
    
    def _calculate_entry_price(self, 
                             current_price: float,
                             prediction: Dict,
                             levels: Dict,
                             market_regime: str) -> float:
        """Calculate optimal entry price"""
        
        signal_strength = prediction.get('confidence', 0.5)
        prediction_type = prediction.get('decision', 'NEUTRAL')
        
        if 'BUY' in prediction_type:
            # For buy signals
            
            if market_regime == 'BULL':
                # In bull markets, buy at current price or slight pullback
                if signal_strength > 0.8:
                    # Strong signal - enter now
                    return current_price
                else:
                    # Wait for pullback to support
                    if levels['nearest_support']:
                        return min(current_price * 0.995, levels['nearest_support'])
                    else:
                        return current_price * 0.99
            
            elif market_regime == 'BEAR':
                # In bear markets, be conservative
                if levels['nearest_support']:
                    return levels['nearest_support'] * 0.995  # Below support
                else:
                    return current_price * 0.98
            
            else:  # SIDEWAYS or VOLATILE
                return current_price
        
        elif 'SELL' in prediction_type:
            # For sell signals
            
            if market_regime == 'BEAR':
                # In bear markets, sell at current price
                if signal_strength > 0.8:
                    return current_price
                else:
                    # Wait for bounce to resistance
                    if levels['nearest_resistance']:
                        return max(current_price * 1.005, levels['nearest_resistance'])
                    else:
                        return current_price * 1.01
            
            elif market_regime == 'BULL':
                # In bull markets, be cautious with shorts
                if levels['nearest_resistance']:
                    return levels['nearest_resistance'] * 1.005  # Above resistance
                else:
                    return current_price * 1.02
            
            else:
                return current_price
        
        else:  # NEUTRAL
            return current_price
    
    def _calculate_stop_loss(self,
                           entry_price: float,
                           prediction: Dict,
                           levels: Dict,
                           market_regime: str) -> float:
        """Calculate stop loss price"""
        
        prediction_type = prediction.get('decision', 'NEUTRAL')
        volatility = prediction.get('volatility', 0.02)  # Default 2%
        
        if 'BUY' in prediction_type:
            # For long positions
            
            # Method 1: Below nearest support
            if levels['nearest_support']:
                stop_below_support = levels['nearest_support'] * 0.99
            
            # Method 2: ATR based stop
            atr_stop = entry_price * (1 - volatility * 2)
            
            # Method 3: Percentage stop
            pct_stop = entry_price * (1 - 0.02)  # 2% stop
            
            # Choose the most conservative (highest) stop
            possible_stops = [atr_stop, pct_stop]
            if levels['nearest_support']:
                possible_stops.append(stop_below_support)
            
            stop_loss = min(possible_stops)  # For long, stop is below entry
            
            # Adjust based on market regime
            if market_regime == 'VOLATILE':
                stop_loss = stop_loss * 0.995  # Wider stop
            elif market_regime == 'SIDEWAYS':
                stop_loss = stop_loss * 1.005  # Tighter stop
        
        elif 'SELL' in prediction_type:
            # For short positions
            
            # Method 1: Above nearest resistance
            if levels['nearest_resistance']:
                stop_above_resistance = levels['nearest_resistance'] * 1.01
            
            # Method 2: ATR based stop
            atr_stop = entry_price * (1 + volatility * 2)
            
            # Method 3: Percentage stop
            pct_stop = entry_price * (1 + 0.02)  # 2% stop
            
            # Choose the most conservative (lowest) stop
            possible_stops = [atr_stop, pct_stop]
            if levels['nearest_resistance']:
                possible_stops.append(stop_above_resistance)
            
            stop_loss = max(possible_stops)  # For short, stop is above entry
            
            # Adjust based on market regime
            if market_regime == 'VOLATILE':
                stop_loss = stop_loss * 1.005  # Wider stop
            elif market_regime == 'SIDEWAYS':
                stop_loss = stop_loss * 0.995  # Tighter stop
        
        else:
            stop_loss = entry_price
        
        return round(stop_loss, 2)
    
    def _calculate_take_profit(self,
                             entry_price: float,
                             stop_loss: float,
                             prediction: Dict,
                             levels: Dict,
                             market_regime: str) -> float:
        """Calculate take profit price"""
        
        prediction_type = prediction.get('decision', 'NEUTRAL')
        
        if 'BUY' in prediction_type:
            # Risk amount
            risk_amount = abs(entry_price - stop_loss)
            
            # Method 1: Risk-reward based
            rr_target = entry_price + (risk_amount * self.risk_reward_ratio)
            
            # Method 2: Next resistance level
            resistance_target = None
            if levels['all_resistance_levels']:
                # Find first resistance above entry
                for resistance in levels['all_resistance_levels']:
                    if resistance > entry_price:
                        resistance_target = resistance
                        break
            
            # Method 3: Technical target (Fibonacci extension, etc.)
            if levels.get('swing_high'):
                tech_target = levels['swing_high']
            else:
                tech_target = entry_price * 1.05  # 5% target
            
            # Choose target
            if resistance_target:
                take_profit = min(rr_target, resistance_target, tech_target)
            else:
                take_profit = min(rr_target, tech_target)
            
            # Adjust based on market regime
            if market_regime == 'BULL':
                take_profit = take_profit * 1.02  # More aggressive
            elif market_regime == 'BEAR':
                take_profit = take_profit * 0.98  # Conservative
        
        elif 'SELL' in prediction_type:
            # Risk amount
            risk_amount = abs(stop_loss - entry_price)
            
            # Method 1: Risk-reward based
            rr_target = entry_price - (risk_amount * self.risk_reward_ratio)
            
            # Method 2: Next support level
            support_target = None
            if levels['all_support_levels']:
                # Find first support below entry
                for support in reversed(levels['all_support_levels']):
                    if support < entry_price:
                        support_target = support
                        break
            
            # Method 3: Technical target
            if levels.get('swing_low'):
                tech_target = levels['swing_low']
            else:
                tech_target = entry_price * 0.95  # 5% target
            
            # Choose target
            if support_target:
                take_profit = max(rr_target, support_target, tech_target)
            else:
                take_profit = max(rr_target, tech_target)
            
            # Adjust based on market regime
            if market_regime == 'BEAR':
                take_profit = take_profit * 0.98  # More aggressive
            elif market_regime == 'BULL':
                take_profit = take_profit * 1.02  # Conservative
        
        else:
            take_profit = entry_price
        
        return round(take_profit, 2)
    
    def _calculate_position_size(self,
                               entry_price: float,
                               stop_loss: float,
                               risk_per_trade: float = 0.02,
                               account_size: float = 10000) -> float:
        """Calculate position size based on risk"""
        
        # Risk per share
        risk_per_share = abs(entry_price - stop_loss)
        
        if risk_per_share == 0:
            return 0
        
        # Total risk amount
        total_risk = account_size * risk_per_trade
        
        # Number of shares
        num_shares = total_risk / risk_per_share
        
        # Position value
        position_value = num_shares * entry_price
        
        # Ensure position is not too large
        max_position = account_size * 0.1  # Max 10% of account
        
        if position_value > max_position:
            num_shares = max_position / entry_price
        
        return round(num_shares, 2)
    
    def _calculate_signal_confidence(self,
                                   prediction: Dict,
                                   levels: Dict,
                                   market_regime: str) -> float:
        """Calculate overall signal confidence"""
        
        base_confidence = prediction.get('confidence', 0.5)
        
        # Adjust based on technical levels alignment
        tech_alignment = self._calculate_technical_alignment(prediction, levels)
        
        # Adjust based on market regime
        regime_factor = self._calculate_regime_factor(prediction, market_regime)
        
        # Adjust based on volume confirmation
        volume_factor = prediction.get('volume_confirmation', 0.5)
        
        # Combined confidence
        confidence = (
            base_confidence * 0.4 +
            tech_alignment * 0.3 +
            regime_factor * 0.2 +
            volume_factor * 0.1
        )
        
        return min(max(confidence, 0), 1)
    
    def _calculate_technical_alignment(self, prediction: Dict, levels: Dict) -> float:
        """Calculate how well prediction aligns with technical levels"""
        
        prediction_type = prediction.get('decision', 'NEUTRAL')
        current_price = levels.get('current_price', 0)
        
        if 'BUY' in prediction_type:
            # Check if we're near support for buy signals
            if levels['nearest_support']:
                distance_pct = abs(current_price - levels['nearest_support']) / current_price
                if distance_pct < 0.02:  # Within 2%
                    return 0.8
                elif distance_pct < 0.05:  # Within 5%
                    return 0.6
            return 0.4
        
        elif 'SELL' in prediction_type:
            # Check if we're near resistance for sell signals
            if levels['nearest_resistance']:
                distance_pct = abs(levels['nearest_resistance'] - current_price) / current_price
                if distance_pct < 0.02:
                    return 0.8
                elif distance_pct < 0.05:
                    return 0.6
            return 0.4
        
        else:
            return 0.5
    
    def _calculate_regime_factor(self, prediction: Dict, market_regime: str) -> float:
        """Calculate regime alignment factor"""
        
        prediction_type = prediction.get('decision', 'NEUTRAL')
        
        regime_alignment = {
            ('BUY', 'BULL'): 0.9,
            ('BUY', 'BEAR'): 0.3,
            ('BUY', 'SIDEWAYS'): 0.6,
            ('BUY', 'VOLATILE'): 0.4,
            ('SELL', 'BULL'): 0.3,
            ('SELL', 'BEAR'): 0.9,
            ('SELL', 'SIDEWAYS'): 0.6,
            ('SELL', 'VOLATILE'): 0.4,
            ('NEUTRAL', 'SIDEWAYS'): 0.8,
            ('NEUTRAL', 'VOLATILE'): 0.7
        }
        
        return regime_alignment.get((prediction_type, market_regime), 0.5)
    
    def _determine_signal_type(self, prediction: Dict, confidence: float) -> SignalType:
        """Determine final signal type"""
        
        prediction_type = prediction.get('decision', 'NEUTRAL')
        
        if 'STRONG_BUY' in prediction_type and confidence > 0.8:
            return SignalType.STRONG_BUY
        elif 'BUY' in prediction_type and confidence > 0.6:
            return SignalType.BUY
        elif 'STRONG_SELL' in prediction_type and confidence > 0.8:
            return SignalType.STRONG_SELL
        elif 'SELL' in prediction_type and confidence > 0.6:
            return SignalType.SELL
        else:
            return SignalType.NEUTRAL
    
    def generate_exit_signal(self,
                           position: Dict,
                           current_market_data: pd.DataFrame,
                           symbol: str) -> Dict[str, Any]:
        """
        Generate exit signal for existing position
        
        Args:
            position: Current position details
            current_market_data: Latest market data
            symbol: Stock symbol
            
        Returns:
            Exit signal with details
        """
        
        entry_price = position['entry_price']
        current_price = current_market_data['close'].iloc[-1]
        position_type = position['position_type']  # LONG or SHORT
        
        # Get current technical levels
        levels = self.technical_levels.identify_key_levels(current_market_data, symbol)
        
        # Calculate P&L
        if position_type == 'LONG':
            pnl_pct = ((current_price - entry_price) / entry_price) * 100
        else:  # SHORT
            pnl_pct = ((entry_price - current_price) / entry_price) * 100
        
        # Check stop loss hit
        stop_loss = position['stop_loss']
        stop_hit = False
        
        if position_type == 'LONG' and current_price <= stop_loss:
            stop_hit = True
            exit_reason = 'STOP_LOSS'
        elif position_type == 'SHORT' and current_price >= stop_loss:
            stop_hit = True
            exit_reason = 'STOP_LOSS'
        
        # Check take profit hit
        take_profit = position['take_profit']
        target_hit = False
        
        if position_type == 'LONG' and current_price >= take_profit:
            target_hit = True
            exit_reason = 'TAKE_PROFIT'
        elif position_type == 'SHORT' and current_price <= take_profit:
            target_hit = True
            exit_reason = 'TAKE_PROFIT'
        
        # Check technical exit signals
        technical_exit = self._check_technical_exit(
            position=position,
            current_data=current_market_data,
            levels=levels
        )
        
        # Check time-based exit (if position held too long)
        time_exit = self._check_time_exit(position)
        
        # Determine if we should exit
        should_exit = stop_hit or target_hit or technical_exit or time_exit
        
        if should_exit:
            if not exit_reason:
                exit_reason = 'TECHNICAL_EXIT' if technical_exit else 'TIME_EXIT'
            
            return {
                'symbol': symbol,
                'action': 'EXIT',
                'exit_reason': exit_reason,
                'exit_price': current_price,
                'entry_price': entry_price,
                'pnl_pct': pnl_pct,
                'timestamp': datetime.now(),
                'stop_hit': stop_hit,
                'target_hit': target_hit,
                'technical_exit': technical_exit,
                'time_exit': time_exit,
                'current_levels': levels
            }
        else:
            return {
                'symbol': symbol,
                'action': 'HOLD',
                'current_price': current_price,
                'pnl_pct': pnl_pct,
                'timestamp': datetime.now(),
                'distance_to_stop_pct': abs(current_price - stop_loss) / current_price * 100,
                'distance_to_target_pct': abs(take_profit - current_price) / current_price * 100
            }
    
    def _check_technical_exit(self,
                            position: Dict,
                            current_data: pd.DataFrame,
                            levels: Dict) -> bool:
        """Check for technical exit signals"""
        
        position_type = position['position_type']
        entry_price = position['entry_price']
        current_price = current_data['close'].iloc[-1]
        
        # Check trend reversal
        if len(current_data) >= 20:
            sma_20 = current_data['close'].rolling(20).mean().iloc[-1]
            sma_50 = current_data['close'].rolling(50).mean().iloc[-1]
            
            if position_type == 'LONG':
                # Exit if price crosses below SMA20
                if current_price < sma_20:
                    return True
                # Exit if SMA20 crosses below SMA50 (death cross)
                if sma_20 < sma_50:
                    return True
            else:  # SHORT
                # Exit if price crosses above SMA20
                if current_price > sma_20:
                    return True
                # Exit if SMA20 crosses above SMA50 (golden cross)
                if sma_20 > sma_50:
                    return True
        
        # Check key level break
        if position_type == 'LONG':
            if levels['nearest_support'] and current_price < levels['nearest_support']:
                return True
        else:
            if levels['nearest_resistance'] and current_price > levels['nearest_resistance']:
                return True
        
        return False
    
    def _check_time_exit(self, position: Dict) -> bool:
        """Check if position should be exited due to time"""
        
        entry_time = position.get('entry_time', datetime.now())
        current_time = datetime.now()
        
        # Exit if position held for more than 5 days
        if (current_time - entry_time).days >= 5:
            return True
        
        return False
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
