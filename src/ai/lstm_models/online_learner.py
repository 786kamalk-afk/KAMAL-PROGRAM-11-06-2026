import torch
import torch.nn as nn
import torch.optim as optim
import numpy as np
import pandas as pd
from datetime import datetime
import math
import random

# -*- coding: utf-8 -*-
# 📁 src/ai/lstm_models/online_learner.py

class OnlineLSTMLearner:
    """
    Real-time learning from live trades.
    """
    
    def __init__(self, lstm_model, learning_rate=0.001):
        self.model = lstm_model
        self.learning_rate = learning_rate
        self.trade_buffer = []
        self.max_buffer_size = 1000
        self.optimizer = optim.Adam(lstm_model.parameters(), lr=learning_rate)
        
        # Performance tracking
        self.win_rate = 0.5
        self.avg_win = 0.0
        self.avg_loss = 0.0
        
    def add_trade_result(self, trade_data):
        """
        Add trade result for online learning.
        
        trade_data = {
            'features': input_features,
            'prediction': model_prediction,
            'actual_outcome': actual_price_move,
            'profit_loss': pnl,
            'entry_time': datetime,
            'exit_time': datetime,
            'regime': market_regime
        }
        """
        self.trade_buffer.append(trade_data)
        
        # Maintain buffer size
        if len(self.trade_buffer) > self.max_buffer_size:
            self.trade_buffer.pop(0)
        
        # Update performance metrics
        if trade_data['profit_loss'] > 0:
            self.win_rate = (self.win_rate * 0.9) + (1 * 0.1)
            self.avg_win = (self.avg_win * 0.9) + (trade_data['profit_loss'] * 0.1)
        else:
            self.win_rate = (self.win_rate * 0.9) + (0 * 0.1)
            self.avg_loss = (self.avg_loss * 0.9) + (abs(trade_data['profit_loss']) * 0.1)
    
    def learn_from_mistakes(self):
        """
        Learn specifically from losing trades.
        """
        losing_trades = [t for t in self.trade_buffer if t['profit_loss'] < 0]
        
        if len(losing_trades) < 10:
            return
        
        # Prepare batch from losing trades
        features = torch.stack([t['features'] for t in losing_trades[:50]])
        actuals = torch.tensor([t['actual_outcome'] for t in losing_trades[:50]])
        
        # Forward pass
        predictions = self.model(features)
        
        # Calculate loss (focus on mistakes)
        loss = nn.MSELoss()(predictions, actuals)
        
        # Backward pass
        self.optimizer.zero_grad()
        loss.backward()
        
        # Apply gradient only to specific layers
        for name, param in self.model.named_parameters():
            if 'lstm' in name or 'fc' in name:  # Only update core layers
                if param.grad is not None:
                    param.grad = param.grad * 2.0  # Double learning from mistakes
        
        self.optimizer.step()
        
        return loss.item()
    
    def regime_specific_learning(self):
        """
        Learn differently based on market regime.
        """
        # Group trades by regime
        trades_by_regime = {}
        for trade in self.trade_buffer:
            regime = trade.get('regime', 'NEUTRAL')
            if regime not in trades_by_regime:
                trades_by_regime[regime] = []
            trades_by_regime[regime].append(trade)
        
        # Regime-specific learning rates
        regime_learning_rates = {
            'BULL_TREND': self.learning_rate * 1.2,
            'BEAR_TREND': self.learning_rate * 1.2,
            'HIGH_VOLATILITY': self.learning_rate * 0.8,  # Learn slower in high vol
            'SIDEWAYS': self.learning_rate * 1.0,
            'LOW_VOLATILITY': self.learning_rate * 1.1
        }
        
        for regime, trades in trades_by_regime.items():
            if len(trades) >= 5:
                # Adjust learning rate for this regime
                lr = regime_learning_rates.get(regime, self.learning_rate)
                
                for param_group in self.optimizer.param_groups:
                    param_group['lr'] = lr
                
                # Learn from these trades
                self._learn_from_regime_trades(trades, regime)
    
    def get_learning_insights(self):
        """
        Get insights about what model is learning.
        """
        insights = {
            'win_rate': self.win_rate,
            'profit_factor': abs(self.avg_win / self.avg_loss) if self.avg_loss != 0 else 0,
            'total_trades_learned': len(self.trade_buffer),
            'recent_performance': self._calculate_recent_performance(),
            'weak_regimes': self._identify_weak_regimes(),
            'suggested_improvements': self._generate_improvement_suggestions()
        }
        
        return insights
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
