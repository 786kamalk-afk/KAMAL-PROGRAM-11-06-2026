import torch
import torch.nn as nn
import torch.optim as optim
import math
import random

# -*- coding: utf-8 -*-
"""
Manage trading positions: entry, exit, tracking
"""
import pandas as pd
import numpy as np
from typing import Dict, List, Optional, Any
from datetime import datetime, timedelta
import logging
from dataclasses import dataclass
from enum import Enum

logger = logging.getLogger(__name__)

class PositionType(Enum):
    LONG = "LONG"
    SHORT = "SHORT"

@dataclass
class Trade:
    """Trade data class"""
    symbol: str
    position_type: PositionType
    entry_time: datetime
    entry_price: float
    quantity: float
    stop_loss: float
    take_profit: float
    entry_reason: str
    current_price: float = 0.0
    exit_time: Optional[datetime] = None
    exit_price: Optional[float] = None
    exit_reason: Optional[str] = None
    pnl: float = 0.0
    pnl_pct: float = 0.0
    
    def update_current_price(self, current_price: float):
        """Update current price and calculate P&L"""
        self.current_price = current_price
        
        if self.position_type == PositionType.LONG:
            self.pnl = (current_price - self.entry_price) * self.quantity
        else:  # SHORT
            self.pnl = (self.entry_price - current_price) * self.quantity
        
        self.pnl_pct = (self.pnl / (self.entry_price * self.quantity)) * 100
    
    def close(self, exit_price: float, exit_reason: str):
        """Close the trade"""
        self.exit_time = datetime.now()
        self.exit_price = exit_price
        self.exit_reason = exit_reason
        self.update_current_price(exit_price)

class PositionManager:
    """Manage all trading positions"""
    
    def __init__(self, initial_capital: float = 10000):
        self.initial_capital = initial_capital
        self.current_capital = initial_capital
        self.positions: Dict[str, Trade] = {}  # symbol -> Trade
        self.trade_history: List[Trade] = []
        self.max_positions = 5
        self.max_position_size_pct = 0.1  # 10% of capital
        self.total_risk_pct = 0.02  # 2% risk per trade
        
    def can_open_position(self, symbol: str, position_value: float) -> bool:
        """Check if we can open a new position"""
        
        # Check if already in position
        if symbol in self.positions:
            logger.warning(f"Already in position for {symbol}")
            return False
        
        # Check max positions limit
        if len(self.positions) >= self.max_positions:
            logger.warning(f"Max positions ({self.max_positions}) reached")
            return False
        
        # Check position size limit
        max_position_value = self.current_capital * self.max_position_size_pct
        if position_value > max_position_value:
            logger.warning(f"Position size {position_value} exceeds max {max_position_value}")
            return False
        
        # Check available capital
        if position_value > self.current_capital * 0.5:  # Use at most 50% of capital
            logger.warning(f"Insufficient capital for position")
            return False
        
        return True
    
    def open_position(self,
                     symbol: str,
                     position_type: PositionType,
                     entry_price: float,
                     quantity: float,
                     stop_loss: float,
                     take_profit: float,
                     entry_reason: str) -> bool:
        """Open a new trading position"""
        
        position_value = entry_price * quantity
        
        if not self.can_open_position(symbol, position_value):
            return False
        
        # Deduct position value from capital
        self.current_capital -= position_value
        
        # Create trade object
        trade = Trade(
            symbol=symbol,
            position_type=position_type,
            entry_time=datetime.now(),
            entry_price=entry_price,
            quantity=quantity,
            stop_loss=stop_loss,
            take_profit=take_profit,
            entry_reason=entry_reason
        )
        
        # Add to active positions
        self.positions[symbol] = trade
        
        logger.info(f"Opened {position_type.value} position for {symbol}: "
                   f"Entry=${entry_price:.2f}, Qty={quantity:.2f}, "
                   f"SL=${stop_loss:.2f}, TP=${take_profit:.2f}")
        
        return True
    
    def close_position(self,
                      symbol: str,
                      exit_price: float,
                      exit_reason: str) -> bool:
        """Close an existing position"""
        
        if symbol not in self.positions:
            logger.warning(f"No position found for {symbol}")
            return False
        
        trade = self.positions[symbol]
        
        # Close the trade
        trade.close(exit_price, exit_reason)
        
        # Add back capital with P&L
        position_value = trade.entry_price * trade.quantity
        self.current_capital += position_value + trade.pnl
        
        # Move to history
        self.trade_history.append(trade)
        del self.positions[symbol]
        
        logger.info(f"Closed position for {symbol}: "
                   f"Exit=${exit_price:.2f}, P&L=${trade.pnl:.2f} ({trade.pnl_pct:.2f}%), "
                   f"Reason: {exit_reason}")
        
        return True
    
    def update_positions(self, market_data: Dict[str, pd.DataFrame]):
        """Update all positions with current market data"""
        
        for symbol, trade in self.positions.items():
            if symbol in market_data:
                current_price = market_data[symbol]['close'].iloc[-1]
                trade.update_current_price(current_price)
    
    def check_stops_and_targets(self) -> List[Dict[str, Any]]:
        """Check if any positions hit stop loss or take profit"""
        
        exits = []
        
        for symbol, trade in self.positions.items():
            current_price = trade.current_price
            
            if trade.position_type == PositionType.LONG:
                # Check stop loss
                if current_price <= trade.stop_loss:
                    exits.append({
                        'symbol': symbol,
                        'action': 'CLOSE',
                        'price': trade.stop_loss,
                        'reason': 'STOP_LOSS_HIT',
                        'trade': trade
                    })
                # Check take profit
                elif current_price >= trade.take_profit:
                    exits.append({
                        'symbol': symbol,
                        'action': 'CLOSE',
                        'price': trade.take_profit,
                        'reason': 'TAKE_PROFIT_HIT',
                        'trade': trade
                    })
            
            else:  # SHORT
                # Check stop loss
                if current_price >= trade.stop_loss:
                    exits.append({
                        'symbol': symbol,
                        'action': 'CLOSE',
                        'price': trade.stop_loss,
                        'reason': 'STOP_LOSS_HIT',
                        'trade': trade
                    })
                # Check take profit
                elif current_price <= trade.take_profit:
                    exits.append({
                        'symbol': symbol,
                        'action': 'CLOSE',
                        'price': trade.take_profit,
                        'reason': 'TAKE_PROFIT_HIT',
                        'trade': trade
                    })
        
        return exits
    
    def get_position_summary(self) -> Dict[str, Any]:
        """Get summary of all positions"""
        
        total_pnl = sum(trade.pnl for trade in self.positions.values())
        total_pnl_pct = (total_pnl / self.initial_capital) * 100
        
        active_positions = len(self.positions)
        total_trades = len(self.trade_history)
        
        # Calculate win rate from history
        if self.trade_history:
            winning_trades = sum(1 for t in self.trade_history if t.pnl > 0)
            win_rate = (winning_trades / total_trades) * 100
        else:
            win_rate = 0
        
        return {
            'initial_capital': self.initial_capital,
            'current_capital': self.current_capital,
            'total_pnl': total_pnl,
            'total_pnl_pct': total_pnl_pct,
            'active_positions': active_positions,
            'total_trades': total_trades,
            'win_rate': win_rate,
            'positions': [
                {
                    'symbol': trade.symbol,
                    'type': trade.position_type.value,
                    'entry_price': trade.entry_price,
                    'current_price': trade.current_price,
                    'quantity': trade.quantity,
                    'pnl': trade.pnl,
                    'pnl_pct': trade.pnl_pct,
                    'stop_loss': trade.stop_loss,
                    'take_profit': trade.take_profit,
                    'days_held': (datetime.now() - trade.entry_time).days
                }
                for trade in self.positions.values()
            ]
        }
    
    def get_portfolio_metrics(self) -> Dict[str, Any]:
        """Calculate portfolio performance metrics"""
        
        if not self.trade_history:
            return {}
        
        # Extract trade returns
        returns = [trade.pnl_pct / 100 for trade in self.trade_history]  # Convert to decimal
        
        if len(returns) < 2:
            return {}
        
        returns_series = pd.Series(returns)
        
        # Calculate metrics
        total_return = (self.current_capital - self.initial_capital) / self.initial_capital * 100
        avg_return = returns_series.mean() * 100
        std_return = returns_series.std() * 100
        
        # Sharpe ratio (assuming 0% risk-free rate)
        sharpe_ratio = returns_series.mean() / returns_series.std() if returns_series.std() > 0 else 0
        
        # Max drawdown
        cumulative = (1 + returns_series).cumprod()
        running_max = cumulative.expanding().max()
        drawdown = (cumulative - running_max) / running_max
        max_drawdown = drawdown.min() * 100
        
        # Win rate
        winning_trades = sum(1 for r in returns if r > 0)
        win_rate = (winning_trades / len(returns)) * 100
        
        # Profit factor
        total_profit = sum(r for r in returns if r > 0)
        total_loss = abs(sum(r for r in returns if r < 0))
        profit_factor = total_profit / total_loss if total_loss > 0 else float('inf')
        
        # Average win/loss
        avg_win = np.mean([r for r in returns if r > 0]) * 100 if any(r > 0 for r in returns) else 0
        avg_loss = np.mean([r for r in returns if r < 0]) * 100 if any(r < 0 for r in returns) else 0
        
        return {
            'total_return_pct': total_return,
            'average_return_pct': avg_return,
            'volatility_pct': std_return,
            'sharpe_ratio': sharpe_ratio,
            'max_drawdown_pct': max_drawdown,
            'win_rate_pct': win_rate,
            'profit_factor': profit_factor,
            'average_win_pct': avg_win,
            'average_loss_pct': avg_loss,
            'total_trades': len(self.trade_history),
            'winning_trades': winning_trades,
            'losing_trades': len(returns) - winning_trades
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
