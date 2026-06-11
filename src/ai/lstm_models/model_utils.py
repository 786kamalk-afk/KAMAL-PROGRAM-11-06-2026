import torch.nn as nn
import torch.optim as optim
from datetime import datetime
import math
import random

# -*- coding: utf-8 -*-
"""
Utility functions for LSTM models.
Including metrics, visualization, and helper functions.
"""

import numpy as np
import pandas as pd
import torch
import matplotlib.pyplot as plt
from typing import Dict, List, Tuple, Optional
from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score
import plotly.graph_objects as go
from plotly.subplots import make_subplots

class LSTMUtils:
    """
    Utility class for LSTM model operations.
    """
    
    @staticmethod
    def calculate_metrics(
        y_true: np.ndarray,
        y_pred: np.ndarray,
        model_name: str = "LSTM"
    ) -> Dict[str, float]:
        """
        Calculate regression metrics.
        """
        metrics = {
            f'{model_name}_MSE': mean_squared_error(y_true, y_pred),
            f'{model_name}_RMSE': np.sqrt(mean_squared_error(y_true, y_pred)),
            f'{model_name}_MAE': mean_absolute_error(y_true, y_pred),
            f'{model_name}_R2': r2_score(y_true, y_pred),
            f'{model_name}_MAPE': np.mean(
                np.abs((y_true - y_pred) / y_true)
            ) * 100 if np.all(y_true != 0) else np.nan
        }
        
        # Direction accuracy
        if len(y_true) > 1:
            true_direction = np.diff(y_true) > 0
            pred_direction = np.diff(y_pred) > 0
            direction_accuracy = np.mean(true_direction == pred_direction)
            metrics[f'{model_name}_Direction_Accuracy'] = direction_accuracy
        
        return metrics
    
    @staticmethod
    def create_sequences(
        data: np.ndarray,
        target: np.ndarray,
        sequence_length: int = 60
    ) -> Tuple[np.ndarray, np.ndarray]:
        """
        Create sequences for LSTM training.
        """
        X, y = [], []
        
        for i in range(len(data) - sequence_length):
            X.append(data[i:i+sequence_length])
            y.append(target[i+sequence_length])
        
        return np.array(X), np.array(y)
    
    @staticmethod
    def plot_predictions(
        y_true: np.ndarray,
        y_pred: np.ndarray,
        title: str = "LSTM Predictions",
        save_path: Optional[str] = None
    ):
        """
        Plot true vs predicted values.
        """
        fig = make_subplots(
            rows=2, cols=1,
            subplot_titles=('Predictions vs Actual', 'Residuals'),
            vertical_spacing=0.15
        )
        
        # Predictions plot
        fig.add_trace(
            go.Scatter(
                y=y_true,
                mode='lines',
                name='Actual',
                line=dict(color='blue')
            ),
            row=1, col=1
        )
        
        fig.add_trace(
            go.Scatter(
                y=y_pred,
                mode='lines',
                name='Predicted',
                line=dict(color='red', dash='dash')
            ),
            row=1, col=1
        )
        
        # Residuals plot
        residuals = y_true - y_pred
        fig.add_trace(
            go.Scatter(
                y=residuals,
                mode='lines',
                name='Residuals',
                line=dict(color='green')
            ),
            row=2, col=1
        )
        
        fig.add_hline(
            y=0,
            line_dash="dash",
            line_color="gray",
            row=2, col=1
        )
        
        fig.update_layout(
            title_text=title,
            height=800,
            showlegend=True
        )
        
        if save_path:
            fig.write_html(save_path)
        
        return fig
    
    @staticmethod
    def calculate_feature_importance(
        model: torch.nn.Module,
        X_sample: np.ndarray,
        feature_names: List[str]
    ) -> Dict[str, float]:
        """
        Calculate approximate feature importance using gradients.
        """
        model.eval()
        X_tensor = torch.FloatTensor(X_sample).requires_grad_(True)
        
        # Forward pass
        output = model(X_tensor)
        
        # Backward pass for gradients
        output.backward(torch.ones_like(output))
        
        # Calculate absolute gradient mean per feature
        gradients = X_tensor.grad.abs().mean(dim=0).mean(dim=0).cpu().numpy()
        
        # Normalize
        gradients = gradients / gradients.sum()
        
        importance = {
            feature_names[i]: float(gradients[i])
            for i in range(len(feature_names))
        }
        
        return dict(sorted(importance.items(), key=lambda x: x[1], reverse=True))
    
    @staticmethod
    def ensemble_predictions(
        predictions_list: List[np.ndarray],
        weights: Optional[List[float]] = None
    ) -> np.ndarray:
        """
        Ensemble multiple predictions.
        """
        if weights is None:
            weights = [1.0 / len(predictions_list)] * len(predictions_list)
        
        # Weighted average
        weighted_sum = np.zeros_like(predictions_list[0])
        
        for pred, weight in zip(predictions_list, weights):
            weighted_sum += pred * weight
        
        return weighted_sum
    
    @staticmethod
    def calculate_confidence_interval(
        predictions: np.ndarray,
        confidence: float = 0.95
    ) -> Tuple[np.ndarray, np.ndarray]:
        """
        Calculate confidence interval for predictions.
        """
        mean_pred = np.mean(predictions, axis=0)
        std_pred = np.std(predictions, axis=0)
        
        # Z-score for confidence level
        z_score = {
            0.90: 1.645,
            0.95: 1.96,
            0.99: 2.576
        }.get(confidence, 1.96)
        
        lower_bound = mean_pred - z_score * std_pred
        upper_bound = mean_pred + z_score * std_pred
        
        return lower_bound, upper_bound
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
