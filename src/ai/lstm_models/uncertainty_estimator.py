import torch
import torch.nn as nn
import torch.optim as optim
import numpy as np
import pandas as pd
from datetime import datetime
import math
import random

# -*- coding: utf-8 -*-
# 📁 src/ai/lstm_models/uncertainty_estimator.py

class BayesianLSTM(nn.Module):
    """
    LSTM with Bayesian uncertainty estimation.
    """
    
    def __init__(self, base_lstm, num_mc_samples=50):
        super().__init__()
        self.base_lstm = base_lstm
        self.num_mc_samples = num_mc_samples
        
        # Bayesian layers with dropout
        self.dropout = nn.Dropout(0.5)
        
        # Uncertainty estimation heads
        self.mean_head = nn.Linear(base_lstm.hidden_size * 2, 1)
        self.variance_head = nn.Linear(base_lstm.hidden_size * 2, 1)
        
    def forward(self, x, mc_dropout=True):
        """
        Forward pass with Monte Carlo dropout for uncertainty.
        """
        if mc_dropout and self.training:
            # Multiple forward passes for uncertainty
            predictions = []
            for _ in range(self.num_mc_samples):
                # Apply dropout
                x_dropped = self.dropout(x)
                
                # Base LSTM with dropout
                lstm_out = self.base_lstm(x_dropped)
                lstm_out = self.dropout(lstm_out)
                
                # Get prediction
                pred = self.mean_head(lstm_out)
                predictions.append(pred)
            
            predictions = torch.stack(predictions, dim=0)
            
            # Calculate mean and variance
            mean_pred = predictions.mean(dim=0)
            variance_pred = predictions.var(dim=0)
            
            # Confidence intervals (95%)
            lower_bound = mean_pred - 1.96 * torch.sqrt(variance_pred)
            upper_bound = mean_pred + 1.96 * torch.sqrt(variance_pred)
            
            return {
                'mean': mean_pred,
                'variance': variance_pred,
                'lower_bound': lower_bound,
                'upper_bound': upper_bound,
                'confidence_interval_width': upper_bound - lower_bound,
                'all_predictions': predictions
            }
        else:
            # Single forward pass (inference)
            lstm_out = self.base_lstm(x)
            mean_pred = self.mean_head(lstm_out)
            
            return {'mean': mean_pred, 'variance': torch.zeros_like(mean_pred)}
    
    def calculate_prediction_confidence(self, prediction_output):
        """
        Calculate confidence score from uncertainty.
        """
        mean = prediction_output['mean']
        variance = prediction_output['variance']
        
        # Normalize variance to 0-1 confidence
        max_variance = variance.max()
        if max_variance > 0:
            normalized_variance = variance / max_variance
            confidence = 1.0 - normalized_variance
        else:
            confidence = torch.ones_like(variance)
        
        # Additional confidence factors
        ci_width = prediction_output.get('confidence_interval_width', 0)
        if ci_width > 0:
            # Narrower CI = higher confidence
            width_confidence = 1.0 / (1.0 + ci_width)
            confidence = confidence * 0.7 + width_confidence * 0.3
        
        return {
            'confidence_score': confidence.mean().item(),
            'uncertainty_level': 'LOW' if confidence.mean() > 0.7 else 
                                'MEDIUM' if confidence.mean() > 0.5 else 'HIGH',
            'recommended_position_size': confidence.mean(),  # Use as position size multiplier
            'should_trade': confidence.mean() > 0.6  # Minimum confidence threshold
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
