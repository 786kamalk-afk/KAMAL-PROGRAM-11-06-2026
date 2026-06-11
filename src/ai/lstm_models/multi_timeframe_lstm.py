import torch
import torch.nn as nn
import torch.optim as optim
import numpy as np
import pandas as pd
from datetime import datetime
import math
import random

# -*- coding: utf-8 -*-
# 📁 src/ai/lstm_models/multi_timeframe_lstm.py

class MultiTimeframeLSTM(nn.Module):
    """
    LSTM that fuses multiple timeframe predictions.
    """
    
    TIMEFRAMES = {
        '1min': {'sequence_length': 390, 'weight': 0.1},  # 1 trading day
        '5min': {'sequence_length': 78, 'weight': 0.15},  # 1 trading day
        '15min': {'sequence_length': 26, 'weight': 0.2},  # 1.5 days
        '1hour': {'sequence_length': 65, 'weight': 0.25},  # ~3 days
        '4hour': {'sequence_length': 20, 'weight': 0.3},  # ~1 month
        'daily': {'sequence_length': 60, 'weight': 0.5}   # 3 months
    }
    
    def __init__(self, base_lstm_factory):
        super().__init__()
        
        # Create LSTM for each timeframe
        self.timeframe_lstms = nn.ModuleDict()
        for tf_name, tf_config in self.TIMEFRAMES.items():
            self.timeframe_lstms[tf_name] = base_lstm_factory(
                sequence_length=tf_config['sequence_length']
            )
        
        # Timeframe attention
        self.timeframe_attention = nn.MultiheadAttention(
            embed_dim=128,
            num_heads=4,
            dropout=0.1
        )
        
        # Adaptive weights (learn which timeframe matters when)
        self.adaptive_weights = nn.Sequential(
            nn.Linear(len(self.TIMEFRAMES) * 128, 64),
            nn.ReLU(),
            nn.Linear(64, len(self.TIMEFRAMES)),
            nn.Softmax(dim=-1)
        )
        
        # Alignment network (aligns different timeframe predictions)
        self.alignment_network = nn.ModuleDict({
            tf_name: nn.Linear(128, 128)
            for tf_name in self.TIMEFRAMES.keys()
        })
    
    def forward(self, multi_tf_data):
        """
        multi_tf_data = {
            '1min': 1min_features,
            '5min': 5min_features,
            '15min': 15min_features,
            '1hour': 1hour_features,
            '4hour': 4hour_features,
            'daily': daily_features
        }
        """
        # Get predictions from each timeframe
        tf_predictions = {}
        tf_embeddings = []
        
        for tf_name, tf_data in multi_tf_data.items():
            if tf_name in self.timeframe_lstms:
                # Get prediction for this timeframe
                pred = self.timeframe_lstms[tf_name](tf_data)
                tf_predictions[tf_name] = pred
                
                # Align to common space
                aligned = self.alignment_network[tf_name](pred)
                tf_embeddings.append(aligned)
        
        # Stack all timeframe embeddings
        if tf_embeddings:
            all_embeddings = torch.stack(tf_embeddings, dim=0)
            
            # Apply timeframe attention
            # Query: current prediction, Key/Value: all timeframe predictions
            attended, attention_weights = self.timeframe_attention(
                all_embeddings, all_embeddings, all_embeddings
            )
            
            # Calculate adaptive weights
            flattened = attended.flatten(start_dim=1)
            adaptive_weights = self.adaptive_weights(flattened)
            
            # Weighted combination
            weighted_predictions = []
            for i, (tf_name, pred) in enumerate(tf_predictions.items()):
                weight = adaptive_weights[:, i:i+1]
                weighted_pred = pred * weight
                weighted_predictions.append(weighted_pred)
            
            # Final prediction
            final_prediction = torch.stack(weighted_predictions).mean(dim=0)
            
            # Determine which timeframe is dominant
            dominant_tf_idx = adaptive_weights.argmax(dim=-1)
            tf_names = list(tf_predictions.keys())
            dominant_timeframe = tf_names[dominant_tf_idx.item()]
            
            return {
                'final_prediction': final_prediction,
                'timeframe_predictions': tf_predictions,
                'dominant_timeframe': dominant_timeframe,
                'adaptive_weights': adaptive_weights.detach().numpy(),
                'attention_weights': attention_weights.detach().numpy(),
                'alignment_scores': self._calculate_alignment_scores(tf_predictions)
            }
        
        return None
    
    def _calculate_alignment_scores(self, tf_predictions):
        """
        Calculate how well different timeframes align.
        """
        scores = {}
        tf_names = list(tf_predictions.keys())
        
        for i, tf1 in enumerate(tf_names):
            for j, tf2 in enumerate(tf_names):
                if i < j:
                    pred1 = tf_predictions[tf1]
                    pred2 = tf_predictions[tf2]
                    
                    # Correlation between predictions
                    correlation = torch.corrcoef(torch.stack([pred1.flatten(), pred2.flatten()]))[0, 1]
                    
                    scores[f"{tf1}_{tf2}_alignment"] = correlation.item()
        
        # Overall alignment score
        if scores:
            avg_alignment = np.mean(list(scores.values()))
            scores['overall_alignment'] = avg_alignment
            scores['alignment_quality'] = 'HIGH' if avg_alignment > 0.7 else 'MEDIUM' if avg_alignment > 0.5 else 'LOW'
        
        return scores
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
